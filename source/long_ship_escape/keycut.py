import subprocess,numpy as np
from PIL import Image,ImageFilter
from scipy import ndimage as nd
U="/mnt/user-data/uploads/"
def grab(pre,name): subprocess.run(["ffmpeg","-y","-v","error","-i",U+pre+"-image.jpg",f"/home/claude/museum/in/{name}.jpg"],check=True)
def key(p):
    a=np.array(Image.open(f"/home/claude/museum/in/{p}.jpg").convert("RGB")).astype(np.float32);r,g,b=a[...,0],a[...,1],a[...,2];sp=g-np.maximum(r,b)
    core=sp>110; lab,n=nd.label(core); sz=np.bincount(lab.ravel()); core&=sz[lab]>8; near=nd.binary_dilation(core,iterations=4)
    al=np.where(near,1-np.clip((sp-25)/80,0,1),1.);al=np.where(core,0,al);a[...,1]=np.where(near&(sp>0),np.minimum(g,np.maximum(r,b)+2),g);al=nd.minimum_filter(al,3)*.5+al*.5
    im=Image.fromarray((np.where(al<.06,0,al)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.6));return Image.fromarray(np.dstack([a.clip(0,255).astype(np.uint8),np.array(im)]),"RGBA")
def cut(im,box,n):
    c=im.crop(box);c=c.crop(c.getchannel("A").point(lambda v:255 if v>30 else 0).getbbox());c.save(f"/home/claude/museum/cut/{n}.png");print(n,c.size)
