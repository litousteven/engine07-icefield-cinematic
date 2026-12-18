"""Refine the shared solid from the current fit, retaining the reference masks."""
import numpy as np

from fit_views import BOUNDS, VIEWS, Target, fit_cameras, group_meshes, load, saving


def main():
    shape,cams=load()
    targets={k:Target(k,720 if k=='oblique' else 490) for k in VIEWS}
    variables={'rim_chamfer':.42,'rim_lower_radius':.23,'rim_inner':.39,'rim_inner_z':.42,
     'rim_lower_z':.58,'rim_foot':.24,'rim_top':.30,'rim_bottom':.31,'root_gap':.32,
     'arch_rise':.32,'arch_width':.018,'waist':.4,'crown_r':.3,'crown_top':.37,
     'crown_neck':.035,'crown_taper':.025,'thickness':.24,'tip_thickness':.09,
     'tip_width':.054,'mid_width':.053,'arm_width':.13,'curvature':.09,'tip_z':.26,
     'clamp_extent':.38,'clamp_z_offset':.38}
    bounds=dict(BOUNDS)|{'clamp_extent':(3.7,7.),'clamp_z_offset':(1.3,4.3)}
    for arm in range(7):
     for name,step,limit,default in [('tip_offset',.48,2.1,0.),('arm_lift',.33,1.65,0.),('arm_width',.037,.16,1.),('arm_phase',.64,3.,0.),('bay_radius',.55,3.,0.)]:
      k=f'{name}_{arm}'
      shape.setdefault(k,default)
      variables[k]=step
      bounds[k]=(default-limit,default+limit)
    shape.setdefault('clamp_extent',5.7)
    shape.setdefault('clamp_z_offset',3.05)
    def calculate(s):
     m=group_meshes(s)
     return np.array([np.min(t.score(m,cams[k])) for k,t in targets.items()])
    def objective(scores):
     return float(scores[1]+.12*(scores[0]+scores[2])-5*np.maximum(.907-scores[[0,2]],0).sum())
    for p in range(4):
     best_scores=calculate(shape)
     for key,step in variables.items():
      current=shape[key]
      winner=best_scores
      value=current
      for direction in (-1.,1.,-2.1,2.1):
       trial=current+direction*step*.75**p
       if bounds[key][0]<trial<bounds[key][1]:
        changed=shape|{key:trial}
        if changed['rim_top']+changed['rim_lower_z']<changed['rim_bottom']+.08: continue
        scores=calculate(changed)
        if objective(scores)>objective(winner):
         value,winner=trial,scores
      shape[key]=value
      best_scores=winner
      if value!=current: print(key,value,best_scores,flush=True)
     fit_cameras(group_meshes(shape),cams,targets,.47,135)
     saving(shape,cams,f'targeted shape and camera refinement {p+1}')
     print('pass',p+1,calculate(shape),flush=True)


if __name__ == "__main__":
    main()
