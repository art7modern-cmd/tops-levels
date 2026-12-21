import json,struct,numpy as np
def load(p):
    b=open(p,'rb').read();L=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+L]);bin0=20+L+8
    def bv(i):v=j['bufferViews'][i];o=bin0+v.get('byteOffset',0);return b[o:o+v['byteLength']]
    def acc(i):
        a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];o=bin0+v.get('byteOffset',0)+a.get('byteOffset',0)
        ct={5126:np.float32,5125:np.uint32,5123:np.uint16}[a['componentType']];n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
        return np.frombuffer(b,dtype=ct,count=a['count']*n,offset=o).reshape(-1,n).copy()
    pr=j['meshes'][0]['primitives'][0];A=pr['attributes']
    d={k:acc(v) for k,v in A.items()};d['IDX']=acc(pr['indices']).reshape(-1,3)
    imgs=[bv(im['bufferView']) for im in j['images']]
    return j,d,imgs
