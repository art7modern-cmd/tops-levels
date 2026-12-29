# قصّ أيقونات لعبة التلفزيون من صور الماجنتا (بيشيل اللون وبيخلي التوهج والبخار شفافين)
import numpy as np,sys
from PIL import Image
from scipy import ndimage as nd
O='/home/claude/tops-levels/docs/tv/ch/';U='/mnt/user-data/uploads/'
def cut(f,names,cols,rows,H,skip=''):
    im=Image.open(U+f).convert('RGB');a=np.array(im).astype(float);h,w=a.shape[:2]
    bg=np.median(a[:8].reshape(-1,3),0)
    r,g,b=a[...,0],a[...,1],a[...,2]
    mg=np.clip((np.minimum(r,b)-g)/(min(bg[0],bg[2])-bg[1]),0,1)     # قديش فيه ماجنتا
    far=np.abs(a-bg).max(2)
    solid=mg<.42                                                     # جسم الأيقونة
    dist=nd.distance_transform_edt(~solid)
    al=np.where(solid,1,np.clip((1-mg)*1.15-.06,0,1))
    al=np.where(far<26,0,al)
    # داخل الجسم (بنفسجي مثلا) يضل كامل
    core=nd.binary_erosion(solid,iterations=2);al=np.where(core,1,al)
    # الحافة: لون نظيف من أقرب نقطة جوّا
    idx=nd.distance_transform_edt(~core,return_indices=True)[1]
    near=a[idx[0],idx[1]]
    un=np.clip((a-bg*(1-al[...,None]))/np.maximum(al[...,None],.12),0,255)
    ex=np.maximum(0,np.minimum(un[...,0],un[...,2])-un[...,1])       # بقايا زهر
    c=np.where(core[...,None],a,np.where((dist<3)[...,None],near,un-np.dstack([ex*.9,0*ex,ex*.9])))
    # التوهج والبخار: كل شي زهري موصول بالخلفية بياخد لون نظيف
    pk=(far<26)|((r>150)&(b>105)&(np.minimum(r,b)-g>-34)&(mg>.03)&(r+g+b>395))
    L0,_=nd.label(pk);pk=(L0==L0[2,2]);tr=np.clip(g/235,0,1)
    lab,n=nd.label(al>.05,np.ones((3,3)));cy=nd.center_of_mass(al>.05,lab,range(1,n+1));sz=nd.sum(al>.05,lab,range(1,n+1));mx=nd.maximum(al,lab,range(1,n+1))
    cell={}
    for i,(q,s) in enumerate(zip(cy,sz)):
        if s>25 and mx[i]>.45:cell.setdefault(int(q[0]*rows//h)*cols+int(q[1]*cols//w),[]).append(i+1)
    for i,nm in enumerate(names):
        if not nm:continue
        A=al*np.isin(lab,cell[i])
        C=c.copy()
        G={'r_q':(255,226,96),'c0':(255,196,70),'r_b':(255,206,80),'r_g':(255,255,255),'i_tea':(255,255,255)}.get(nm)
        if G:
            C[pk]=G;A=np.where(pk&(A>0),np.minimum(A,tr*(.75 if nm in('r_q','c0','r_b') else 1.1)),A).clip(0,1)
        if nm=='cup':A[:,:]=np.where(((mg>.3)&(np.arange(h)[:,None]>300)),0,A)   # ظل تحت الكاس
        o=Image.fromarray(np.dstack([C,A*255]).clip(0,255).astype(np.uint8));o=o.crop(o.getchannel('A').point(lambda v:255*(v>12)).getbbox())
        q=min(1,H/max(o.size));o=o.resize((round(o.width*q),round(o.height*q)),Image.LANCZOS);o.save(O+nm+'.webp',quality=90,method=6);print(nm,o.size)
if __name__=='__main__':
    cut('87fc3e47-image.jpg',['r_q','r_g','r_d','r_x'],2,2,400)
    cut('b9649cb2-image.jpg',['cup','crown','party','m1','m2','m3',None,None,None],3,3,300)
    cut('f86014f8-image.jpg',['c0','c1','c2',None,'c4','c5','c3',None,None],3,3,200)
    cut('e04569a2-image.jpg',['i_hand','i_play','i_tea','i_next','i_snd','i_again'],3,2,150)
    cut('c5dec98b-image.jpg',['r_s','r_l','r_t','r_m'],2,2,400)
    cut('88aab5a3-image.jpg',['r_a','r_n','r_b'],3,1,400)
