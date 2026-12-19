"""Shared solid geometry for camera fitting and the editable Blender mesh."""
import math
from dataclasses import dataclass

import numpy as np

TAU = math.tau
SPOKES = 7
DEFAULT_SHAPE = dict(arm_tip=48.4, arm_width=4.9, waist=22.9, crown_r=11.9,
                     crown_top=21.6, deck_z=10.5, tip_z=3.6, inner_r=14.3,
                     thickness=3.3, curvature=.56, rim_inner=47.0,
                     rim_top=2.1, rim_bottom=-3.55, root_gap=.0,
                     rim_foot=49.2, rim_chamfer=49.25, crown_taper=.93,
                     waist_shoulder=2.3, arch_rise=1.05, tip_thickness=1.0,
                     arch_width=.65, rim_inner_z=.05, rim_lower_radius=49.85,
                     rim_lower_z=-1.4, tip_width=1., mid_width=1., rear_pad=1.,
                     crown_neck=1., crown_open=1., crown_wall=1.,
                     **{f"arm_width_{j}":1. for j in range(7)},
                     **{f"arm_phase_{j}":0. for j in range(7)},
                     **{f"arm_bow_{j}":0. for j in range(7)},
                     **{f"arm_w{i}_{j}":1. for j in range(7) for i in range(8)},
                     **{f"bay_radius_{j}":0. for j in range(7)})


@dataclass
class Part:
    name: str
    vertices: list
    faces: list
    material: str
    group: str
    smooth: bool = False


class Builder:
    def __init__(self):
        self.parts = []
        self.group = "engine"

    def mesh(self, name, vertices, faces, material="steel", smooth=False):
        self.parts.append(Part(name, list(vertices), list(faces), material, self.group, smooth))

    def loft(self, name, loops, material="steel", cap=True):
        width = len(loops[0])
        faces = []
        if cap:
            faces.extend([tuple(reversed(range(width))), tuple(range((len(loops)-1)*width,len(loops)*width))])
        for section in range(len(loops)-1):
            for col in range(width):
                i = section*width+col
                j = section*width+(col+1)%width
                faces.append((i,j,j+width,i+width))
        self.mesh(name, [p for loop in loops for p in loop], faces, material)

    def lathe(self, name, profile, material="steel", segments=96):
        loops = [[(r*math.cos(TAU*i/segments),r*math.sin(TAU*i/segments),z)
                  for i in range(segments)] for r,z in profile]
        self.loft(name, loops+[loops[0]], material, cap=False)

    def box(self, name, center, size, angle=0, material="steel"):
        c, s = math.cos(angle), math.sin(angle)
        x0,y0,z0 = center
        x,y,z = (a/2 for a in size)
        self.loft(name, [[(x0+c*i-s*j,y0+s*i+c*j,z0+k)
                          for i,j in [(-x,-y),(x,-y),(x,y),(-x,y)]] for k in (-z,z)], material)

    def beam(self, name, p, q, width, material="steel", normal=None, depth=None):
        p,q = np.asarray(p),np.asarray(q)
        axis = (q-p)/np.linalg.norm(q-p)
        if normal is None:
            normal = np.array([0.,0.,1.]) if abs(axis[2])<.8 else np.array([0.,1.,0.])
        else:
            normal = np.asarray(normal,float)
            normal = normal/np.linalg.norm(normal)
        base_x = np.cross(axis,normal)
        base_x /= np.linalg.norm(base_x)
        base_y = np.cross(axis,base_x)
        x = base_x*width/2
        y = base_y*(width if depth is None else depth)/2
        self.loft(name, [[tuple(v+i*x+j*y) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))] for v in (p,q)], material)

    def cylinder(self, name, p, q, radius, material="alloy", segments=12):
        """A capped round member, used for real hinge pins and actuators."""
        p,q = np.asarray(p,float),np.asarray(q,float)
        axis = q-p
        axis = axis/np.linalg.norm(axis)
        normal = np.array([0.,0.,1.]) if abs(axis[2]) < .9 else np.array([0.,1.,0.])
        u = np.cross(axis,normal)
        u = u/np.linalg.norm(u)
        v = np.cross(axis,u)
        loops = []
        for origin in (p,q):
            loops.append([tuple(origin+radius*(math.cos(TAU*i/segments)*u+math.sin(TAU*i/segments)*v))
                          for i in range(segments)])
        self.loft(name, loops, material)

    def triangles(self, groups):
        vertices, triangles = [], []
        for part in self.parts:
            if part.group not in groups:
                continue
            start = len(vertices)
            vertices.extend(part.vertices)
            for face in part.faces:
                triangles.extend((start+face[0],start+a,start+b) for a,b in zip(face[1:],face[2:]))
        return np.asarray(vertices,dtype=np.float64), np.asarray(triangles,dtype=np.int32)


def world(x, y, z, angle):
    c,s = math.cos(angle),math.sin(angle)
    return x*c-y*s,x*s+y*c,z


def deck_height(radius, shape):
    t = np.clip((radius-shape["inner_r"])/(shape["arm_tip"]-shape["inner_r"]),0,1)
    return shape["tip_z"]+(shape["deck_z"]-shape["tip_z"])*((1-t)*(1-shape["curvature"]*t))


def arm_stations(shape, arm):
    tip = shape["arm_tip"] + shape.get(f"tip_offset_{arm}",0.)
    width = shape["arm_width"] * shape[f"arm_width_{arm}"]
    radii = [shape["inner_r"],19.,25.,32.,39.,tip-4.6,tip-1.1,tip]
    middle, end = shape["mid_width"], shape["tip_width"]
    widths = [width*factor*shape[f"arm_w{i}_{arm}"]
              for i,factor in enumerate([1.13,1.08,1.01*middle,.95*middle,.89*middle,.95*end,end,.78*end])]
    return radii, widths


def arm_angle(shape, arm):
    return TAU*arm/SPOKES+math.radians(shape[f"arm_phase_{arm}"])


def arm_angle_at(shape, arm, radius):
    """Arm centreline with an optional smooth bow peaking at mid-span."""
    span = arm_stations(shape, arm)[0]
    t = float(np.clip((radius-span[0])/(span[-1]-span[0]),0.,1.))
    return arm_angle(shape,arm) + math.radians(shape[f"arm_bow_{arm}"])*math.sin(math.pi*t)


def arm_height(radius, shape, arm):
    ratio = (radius-shape["inner_r"])/(shape["arm_tip"]-shape["inner_r"])
    return deck_height(radius,shape)+shape.get(f"arm_lift_{arm}",0.)*max(0.,ratio)


def arm_floor(radius, top, shape):
    t=radius/shape["arm_tip"]
    return max(.02,top-shape["thickness"]*(1+.18*t)*(1-(1-shape["tip_thickness"])*t**3))


def build(shape=None, details=False):
    s = DEFAULT_SHAPE | (shape or {})
    b = Builder()
    b.group = "rim"
    b.lathe("Outer retaining ring",[(50,s["rim_bottom"]),(s["rim_lower_radius"],s["rim_top"]+s["rim_lower_z"]),
            (s["rim_chamfer"],s["rim_top"]),(s["rim_chamfer"]-.73,s["rim_top"]),
            (s["rim_inner"],s["rim_inner_z"]),(s["rim_foot"],s["rim_bottom"])],"alloy",140)
    b.group = "plinth"
    b.lathe("Recessed display foundation",[(.0001,-1.1),(48,-1.1),(48,.02),(.0001,.02)],"foundation",140)
    b.group = "engine"
    top,d = s["crown_top"],s["crown_r"]
    h = s["deck_z"]
    b.lathe("Stepped nozzle and drum",[
        (.001,h-3.8),(d*1.03,h-3.8),(d*1.2,h-1.45),(d*1.26,h+.7),
        (d*1.18,h+1.8),(d*1.02,h+2.2),(d*.98,top-7.5),
        (d*1.11*s["crown_neck"],top-7.15),(d*1.11*s["crown_neck"],top-5.65),(d*1.04*s["crown_neck"],top-5.3),
        (d*1.015*s["crown_taper"],top-2),(d*.965*s["crown_taper"],top-.6),(d*.91*s["crown_taper"],top),
        (d*.785,top),(d*.765,top-.18),(d*.765,top-3.5),
        (d*.73,top-4.2),(.001,top-4.2)],"steel")
    b.lathe("Recessed emitter",[(.002,top-4.2),(d*.75,top-4.2),(d*.75,top-4.05),(.002,top-4.05)],"emitter_core")
    tip,w = s["arm_tip"],s["arm_width"]
    for arm in range(SPOKES):
        title = f"{arm+1:02}"
        # Both widths and heights change along the span. The two chamfered
        # edges remain continuous and arrive on the anchor block at the rim.
        stations,widths=arm_stations(s,arm)
        end=stations[-1]
        deck_sections = []
        sole_sections = []
        spine_sections = []
        # From the reference close view the arm sides are open service bays,
        # not solid graphite walls with cosmetic rods laid over them.  Build
        # the arm as a thin armoured deck shell, a ventral sole and a recessed
        # load spine.  The outer cage in detail_geometry closes the envelope;
        # light now passes through the bays and the spine stays in shadow.
        deck_drop = 0.66
        sole_height = 0.38
        spine_ratio = 0.56
        for x,half in zip(stations,widths):
            z=arm_height(x,s,arm)
            floor=min(z-.94,arm_floor(x,z,s))
            deck = [(-half,z-deck_drop),(-half*.82,z),(half*.82,z),
                    (half,z-deck_drop),(half*.76,z-deck_drop),
                    (-half*.76,z-deck_drop)]
            direction=arm_angle_at(s,arm,x)
            deck_sections.append([world(x,y,zp,direction) for y,zp in deck])
            sole = [(-half*.91,floor),(half*.91,floor),(half,floor+.17),
                    (half,floor+sole_height),(half*.79,floor+sole_height),
                    (-half*.79,floor+sole_height),(-half,floor+sole_height),
                    (-half,floor+.17)]
            sole_sections.append([world(x,y,zp,direction) for y,zp in sole])
            core=half*spine_ratio
            spine = [(-core*.84,floor+.25),(core*.84,floor+.25),
                     (core,floor+.46),(core,z-deck_drop-.16),
                     (core*.82,z-deck_drop+.02),(-core*.82,z-deck_drop+.02),
                     (-core,z-deck_drop-.16),(-core,floor+.46)]
            spine_sections.append([world(x,y,zp,direction) for y,zp in spine])
        b.loft(f"Arm {title} | armoured deck shell",deck_sections,"graphite")
        b.loft(f"Arm {title} | ventral sole",sole_sections,"graphite")
        b.loft(f"Arm {title} | recessed load spine",spine_sections,"steel")
        # The connector occupies only the inner bay, leaving an open U below
        # the arms. The shell spans continuously between neighboring arms.
        bay = TAU*arm/SPOKES + math.pi/SPOKES
        steps = np.linspace(-math.pi/SPOKES,math.pi/SPOKES,17)
        loops=[]
        for a in steps:
            angle = a+bay
            t=abs(a)/(math.pi/SPOKES)
            outer=s["waist"]+s[f"bay_radius_{arm}"]+s["waist_shoulder"]*t*t+(tip*s["arch_width"]-s["waist"])*t**7
            outer=max(s["inner_r"]+1,outer)
            oz=deck_height(outer,s)-.37+(.26*(1-t))
            iz=deck_height(s["inner_r"],s)-.12
            loops.append([world(r,0,z,angle) for r,z in [
                (s["inner_r"]-2,iz-s["thickness"]*.83),
                (outer,min(oz-.68,oz-s["thickness"]*.9+s["root_gap"]+s["arch_rise"]*(1-t*t))),
                (outer,oz-.48),(outer*.981,oz),
                (s["inner_r"]-2,iz)]])
        b.loft(f"Bay {title} | inner horseshoe",loops,"steel")
        for sign in [-1,1]:
            direction=arm_angle_at(s,arm,end-1.95)
            b.box(f"Arm {title} | shoe plate",world(end-1.95,sign*w*.32,arm_height(end-1.95,s,arm)+.26,direction),
                  (2.6,w*.53,.59),direction,"alloy")
    if details:
        from detail_geometry import add_details
        add_details(b,s)
        from icefield_detail import add_icefield_details
        add_icefield_details(b,s)
    return b
