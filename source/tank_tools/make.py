import json,struct,numpy as np,cv2,sys
from glb import load
j,d,imgs=load(sys.argv[1])
P=d['POSITION'].copy();N=d['NORMAL'].copy();UV=d['TEXCOORD_0'];I=d['IDX']
# barrel at +z -> game front is -z: rotate 180 about y
P[:,0]*=-1;P[:,2]*=-1;N[:,0]*=-1;N[:,2]*=-1
P[:,1]-=P[:,1].min()
c=P[I].mean(1);deck=-0.02-d['POSITION'][:,1].min()
tur=((c[:,1]>deck+0.008)&(c[:,2]>-0.08)&(c[:,2]<0.44))|((c[:,2]<0.0)&(np.abs(c[:,0])<0.035)&(c[:,1]>deck-0.01))
print('turret tris',tur.sum(),'hull',(~tur).sum())
pv=[0.0,float(deck),0.15]
def img(data,size,q):
    a=cv2.imdecode(np.frombuffer(data,np.uint8),cv2.IMREAD_COLOR);a=cv2.resize(a,(size,size),interpolation=cv2.INTER_AREA)
    return cv2.imencode('.jpg',a,[cv2.IMWRITE_JPEG_QUALITY,q])[1].tobytes()
tex=[img(imgs[0],1024,88),img(imgs[1],512,85),img(imgs[2],1024,90)]
blobs=[];views=[];acc=[]
def add(data,target=None):
    off=sum(len(x) for x in blobs);pad=(-len(data))%4;blobs.append(data+b'\0'*pad)
    v={'buffer':0,'byteOffset':off,'byteLength':len(data)}
    if target:v['target']=target
    views.append(v);return len(views)-1
def addacc(arr,typ,ct,target,mm=False):
    i=add(arr.tobytes(),target);a={'bufferView':i,'componentType':ct,'count':len(arr),'type':typ}
    if mm:a['min']=arr.min(0).tolist();a['max']=arr.max(0).tolist()
    acc.append(a);return len(acc)-1
aP=addacc(P.astype(np.float32),'VEC3',5126,34962,True);aN=addacc(N.astype(np.float32),'VEC3',5126,34962);aU=addacc(UV.astype(np.float32),'VEC2',5126,34962)
aH=addacc(I[~tur].astype(np.uint32).ravel(),'SCALAR',5125,34963);aT=addacc(I[tur].astype(np.uint32).ravel(),'SCALAR',5125,34963)
iv=[add(t) for t in tex]
attr={'POSITION':aP,'NORMAL':aN,'TEXCOORD_0':aU}
J={'asset':{'version':'2.0','generator':'tops'},'scene':0,'scenes':[{'nodes':[0]}],
 'nodes':[{'name':'tank','children':[1,2]},{'name':'hull','mesh':0},{'name':'turret','translation':pv,'children':[3]},{'name':'turret_mesh','mesh':1,'translation':[-x for x in pv]}],
 'meshes':[{'primitives':[{'attributes':attr,'indices':aH,'material':0}]},{'primitives':[{'attributes':attr,'indices':aT,'material':0}]}],
 'materials':[{'pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicRoughnessTexture':{'index':1},'metallicFactor':0.6,'roughnessFactor':1.0},'normalTexture':{'index':2},'occlusionTexture':{'index':1}}],
 'textures':[{'source':i,'sampler':0} for i in range(3)],'samplers':[{'magFilter':9729,'minFilter':9987}],
 'images':[{'bufferView':v,'mimeType':'image/jpeg'} for v in iv],
 'accessors':acc,'bufferViews':views,'buffers':[{'byteLength':sum(len(x) for x in blobs)}]}
js=json.dumps(J,separators=(',',':')).encode();js+=b' '*((-len(js))%4);bn=b''.join(blobs)
out=struct.pack('<III',0x46546C67,2,12+8+len(js)+8+len(bn))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(bn),0x004E4942)+bn
open(sys.argv[2],'wb').write(out);print('MB',round(len(out)/1e6,2),'bbox',P.min(0).round(3),P.max(0).round(3))
