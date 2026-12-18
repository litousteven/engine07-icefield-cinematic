"""Measure Blender PNG alpha silhouettes against reference masks."""
import argparse,json,subprocess,sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageChops
ROOT=Path(__file__).resolve().parent
VIEWS={"top":("top-machine-mask.png","top-full-mask.png"),"oblique":("oblique-machine.png","oblique-outline.png"),"front":("front_mask.png",)}
def image(path):
 return np.array(Image.open(path).convert("L"))>127
def iou(a,b): return np.count_nonzero(a&b)/max(1,np.count_nonzero(a|b))
def resize(mask,size): return np.array(Image.fromarray(mask.astype("uint8")*255).resize(size,Image.Resampling.NEAREST))>127
def compare(render_dir):
 for key, names in VIEWS.items():
  out=[]
  for name in names:
   ref=image(ROOT/name)
   render=image(render_dir/f"{key}-{name.removesuffix('.png')}.png")
   render=resize(render,ref.shape[::-1]) if render.shape!=ref.shape else render
   out.append(round(iou(ref,render),6))
  print(key,out,flush=True)
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("render_dir",type=Path);compare(p.parse_args().render_dir)
