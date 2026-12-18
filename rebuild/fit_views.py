"""Calibrate perspective views and optimize one shared solid against traced masks."""
import argparse
import ctypes
import json
import math
from pathlib import Path
import subprocess

import numpy as np

from geometry import DEFAULT_SHAPE, build

ROOT = Path(__file__).resolve().parent
VIEWS = {
    "top": ((1085,1080), ("top-machine-mask.png","top-full-mask.png"), [180,83.1,4.25,355,10,539,536]),
    "oblique": ((720,416), ("oblique-machine.png","oblique-outline.png"), [19,24,0,138,6.44,360,211]),
    "front": ((1833,1146), ("front_mask.png",), [19,11,0,76,26,1326,735]),
}
CAM_KEYS = ("az","elev","roll","distance","scale","cx","cy")
FIT = ROOT / "fit.json"


def ffmpeg():
    local = ROOT.parent / "ff"
    return str(local) if local.exists() else "ffmpeg"


def pixels(path, width, height, channels="gray"):
    raw = subprocess.check_output([ffmpeg(),"-loglevel","error","-nostdin","-i",str(path),
          "-vf",f"scale={width}:{height}:flags=area","-frames:v","1",
          "-pix_fmt",channels,"-f","rawvideo","-"])
    rgb = () if channels == "gray" else (3,)
    return np.frombuffer(raw, np.uint8).reshape((height,width)+rgb)


def render_png(path, image):
    height,width = image.shape[:2]
    mode = "gray" if image.ndim == 2 else "rgb24"
    subprocess.run([ffmpeg(),"-loglevel","error","-y","-f","rawvideo","-pixel_format",mode,
          "-video_size",f"{width}x{height}","-i","-","-frames:v","1",str(path)],
          input=np.ascontiguousarray(image, dtype=np.uint8).tobytes(),check=True)


def raster_library():
    source = ROOT / "raster.cpp"
    binary = ROOT / ".raster.dylib"
    if not binary.exists() or source.stat().st_mtime > binary.stat().st_mtime:
        subprocess.run(["clang++","-O3","-dynamiclib",str(source),"-o",str(binary)],check=True)
    raster = ctypes.CDLL(str(binary)).raster
    raster.argtypes = [ctypes.c_void_p,ctypes.c_void_p,ctypes.c_int,
                       ctypes.c_void_p,ctypes.c_int,ctypes.c_int]
    raster.restype = None
    return raster


RASTER = raster_library()


def project(vertices, camera, ratio=(1,1)):
    az,elev,roll = np.deg2rad(camera[:3])
    dist,scale,cx,cy = camera[3:]
    ca,sa,ce,se = np.cos(az),np.sin(az),np.cos(elev),np.sin(elev)
    direct = np.array([ce*ca,ce*sa,se])
    right = np.array([-sa,ca,0])
    up = np.array([-se*ca,-se*sa,ce])
    sr,cr = np.sin(roll),np.cos(roll)
    raw = vertices @ np.array([right*cr+up*sr, up*cr-right*sr, direct]).T
    z = dist-raw[:,2]
    k = scale*dist/np.maximum(.02,z)
    return np.column_stack([(cx+k*raw[:,0])*ratio[0],(cy-k*raw[:,1])*ratio[1],z])


def render_mask(mesh, camera, width, height, ratio):
    points = project(mesh[0],camera,ratio)
    indices = mesh[1]
    image = np.zeros((height,width), np.uint8)
    RASTER(points.ctypes.data,indices.ctypes.data,len(indices),image.ctypes.data,width,height)
    return image.astype(bool)


def iou(a,b):
    return np.count_nonzero(a&b)/np.count_nonzero(a|b)


def group_meshes(shape, details=True):
    model = build(shape,details=details)
    return [model.triangles(groups) for groups in
            ({"engine","rim","detail"},{"engine","rim","plinth","detail"},{"engine","detail"})]


class Target:
    def __init__(self,name,fit_width=0):
        self.name=name
        (w,h),paths,_=VIEWS[name]
        self.width=fit_width or w
        self.height=round(h*self.width/w)
        self.ratio = (self.width/w,self.height/h)
        self.masks=[pixels(ROOT/path,self.width,self.height)>127 for path in paths]

    def compare(self,meshes,camera):
        groups = (2,) if self.name=="front" else (0,1)
        return [render_mask(meshes[g],camera,self.width,self.height,self.ratio) for g in groups]

    def score(self,meshes,camera):
        return np.array([iou(x,y) for x,y in zip(self.masks,self.compare(meshes,camera))])


def maximize(x, steps, score, n=180):
    """A small bounded-budget Nelder–Mead search at the chosen mask resolution."""
    size=len(x)
    xs=[x.copy()]+[x+np.eye(size)[j]*steps[j] for j in range(size)]
    ys=[score(y) for y in xs]
    for _ in range(n):
        order=np.argsort(ys)[::-1]
        xs=[xs[j] for j in order]
        ys=[ys[j] for j in order]
        c=np.mean(xs[:-1],axis=0)
        reflected=c+(c-xs[-1])
        f=score(reflected)
        if f>ys[0]:
            expanded=c+2*(reflected-c)
            h=score(expanded)
            xs[-1],ys[-1]=(expanded,h) if h>f else (reflected,f)
        elif f>ys[-2]:
            xs[-1],ys[-1]=reflected,f
        else:
            outer = f>ys[-1]
            contracted=c+.5*((reflected if outer else xs[-1])-c)
            g=score(contracted)
            if g>max(ys[-1],f if outer else -np.inf):
                xs[-1],ys[-1]=contracted,g
            else:
                xs[1:]=[xs[0]+.5*(v-xs[0]) for v in xs[1:]]
                ys[1:]=[score(y) for y in xs[1:]]
        if np.max(np.abs(np.array(xs)-xs[0])/steps)<.008:
            break
    p=int(np.argmax(ys))
    return xs[p],ys[p]


def quality(v):
    return float(v[0]*.95+v[-1]*.05)


def fit_cameras(meshes,cameras,targets,steps=1.0,n=260):
    for name,target in targets.items():
        cam=np.asarray(cameras[name],float)
        w,h = VIEWS[name][0]
        def score(p):
            az,e,r,d,s,cx,cy=p
            if not (1<e<89.95 and (49 if name=="front" else 72)<d<2400 and s>0 and abs(r)<24):
                return 0.
            return quality(target.score(meshes,p))
        base = np.array([3.,2.5,1.,.14*cam[3],.062*cam[4],w*.02,h*.04])
        cameras[name],_=maximize(cam,base*steps,score,n)
        print(name, np.round(target.score(meshes,cameras[name]),5),np.round(cameras[name],3),flush=True)
    return cameras

SHAPE_STEPS = dict(arm_tip=.65,arm_width=.35,waist=1.36,crown_r=.65,crown_top=1.25,
                   deck_z=1.05,tip_z=.59,inner_r=.6,thickness=.65,curvature=.12,
                   rim_inner=.75,rim_top=.72,rim_bottom=.75,root_gap=.68,
                   rim_foot=1.13,rim_chamfer=.7,crown_taper=.04,waist_shoulder=.7,
                   arch_rise=.7,tip_thickness=.17,arch_width=.035)
BOUNDS = dict(arm_tip=(45,50.2),arm_width=(3.4,7.3),waist=(17,27),crown_r=(9,15.5),
              crown_top=(16,31),deck_z=(7.5,17),tip_z=(1.2,6.2),inner_r=(11,17.5),
              thickness=(1.7,6.9),curvature=(-.3,1.3),rim_inner=(43.9,48.6),
              rim_top=(.3,4.5),rim_bottom=(-8,-1),root_gap=(-2.6,4),
              rim_foot=(44,50),rim_chamfer=(47.2,50.35),crown_taper=(.85,1.07),
              waist_shoulder=(-1,7.5),arch_rise=(-2,3.5),tip_thickness=(.55,1.45),arch_width=(.56,.72))


SHAPE_STEPS.update(rim_inner_z=1.15, rim_lower_radius=.8, rim_lower_z=.515,
                   tip_width=.062, mid_width=.071, crown_neck=.047)
BOUNDS.update(rim_inner_z=(-4.5,2.5), rim_lower_radius=(47,50.3), rim_lower_z=(-4,-.1),
              tip_width=(.71,1.32), mid_width=(.73,1.34), crown_neck=(.91,1.08))
for arm in range(7):
    SHAPE_STEPS.update({f"arm_width_{arm}":.052,f"arm_phase_{arm}":1.,f"bay_radius_{arm}":.95})
    BOUNDS.update({f"arm_width_{arm}":(.83,1.25),f"arm_phase_{arm}":(-4.,4.),f"bay_radius_{arm}":(-3,4.)})


def fit_shape(shape,cameras,targets,steps,n):
    keys=list(SHAPE_STEPS)
    x=np.array([shape[k] for k in keys])
    def score(p):
        values=dict(zip(keys,p))
        if any(not (BOUNDS[k][0]<v<BOUNDS[k][1]) for k,v in values.items()):
            return 0.
        meshes=group_meshes(shape|values)
        v=np.array([quality(t.score(meshes,cameras[name])) for name,t in targets.items()])
        return float(.53*v.mean()+.47*v.min())
    # Coordinate sweeps explore one dimension at a time before joint refinement.
    spans = np.array(list(SHAPE_STEPS.values()))*steps
    value=score(x)
    for sweep in range(3):
        for i in range(len(x)):
            delta=np.eye(len(x))[i]*spans[i]
            candidates=[x+k*delta for k in (-2.,-1.,.65,1.3,2.)]
            vals=[score(p) for p in candidates]
            best=int(np.argmax(vals))
            if vals[best]>value:
                x,value=candidates[best],vals[best]
        spans*=.78
    values,s=maximize(x,spans,score,n)
    print("shape",round(s,5),dict(zip(keys,np.round(values,4))),flush=True)
    return shape | dict(zip(keys,values))


def saving(shape,cameras,stage):
    m=group_meshes(shape)
    stats={}
    cs={}
    for name,cam in cameras.items():
        stats[name]=Target(name).score(m,cam).tolist()
        cs[name]=dict(zip(CAM_KEYS,map(float,cam)))
        cs[name].update(zip(("width","height"), VIEWS[name][0]))
    payload={"shape":shape,"cameras":cs,"fit_scores":stats,"stage":stage}
    FIT.write_text(json.dumps(payload,indent=2)+"\n")
    with (ROOT/"iterations.jsonl").open("a") as fp:
        print(json.dumps(payload),file=fp)


def load():
    bundle=json.loads(FIT.read_text())
    cams={k:np.array([v[field] for field in CAM_KEYS]) for k,v in bundle["cameras"].items()}
    return DEFAULT_SHAPE | bundle["shape"],cams


def run(rounds, resume, start_width):
    shape,cameras=load() if resume else (DEFAULT_SHAPE.copy(),{k:np.array(v[2],float) for k,v in VIEWS.items()})
    targets={k:Target(k,start_width if k!="front" else int(start_width*1.4)) for k in VIEWS}
    if not resume:
        saving(shape,cameras,"initial geometry and cameras")
    for cycle in range(rounds):
        saving(shape,fit_cameras(group_meshes(shape),cameras,targets,1 if cycle==0 else .58,320),"camera fit")
        shape=fit_shape(shape,cameras,targets,.85 if cycle==0 else .53,270)
        saving(shape,cameras,"shared solid fit")
    saving(shape,fit_cameras(group_meshes(shape),cameras,targets,.46,180),"camera refinement")


if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--rounds",type=int,default=3)
    parser.add_argument("--resume",action="store_true")
    parser.add_argument("--width",type=int,default=315)
    args=parser.parse_args()
    run(args.rounds,args.resume,args.width)
