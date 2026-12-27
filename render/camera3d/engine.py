"""A tiny 3D camera for flat images and video frames.

Build the drawing part first:  gcc -O3 -march=native -ffast-math -shared -fPIC ras.c -o ras.so -lm
Then place cards in space, move the camera with spl(), and render frame by frame. See demo.py.
"""
import os
import numpy as np,cv2,ctypes as C
from scipy.interpolate import PchipInterpolator
cv2.setNumThreads(1)
L=C.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)),'ras.so'))
class Q(C.Structure):
    _fields_=[('A',C.c_float*9),('gain',C.c_float*3),('alpha',C.c_float),('fog',C.c_float*3),('fogd',C.c_float),('fog0',C.c_float),('add',C.c_int),('np',C.c_int),('poly',C.c_float*24),('hx',C.c_float),('hy',C.c_float),('hr',C.c_float),('hasp',C.c_float),('x0',C.c_int),('y0',C.c_int),('x1',C.c_int),('y1',C.c_int),('edge',C.c_float),('lodb',C.c_float)]
U8=C.POINTER(C.c_uint8)
class Tex:
    def __init__(s,im):
        """im: BGR or BGRA (straight alpha)"""
        if im.shape[2]==3: im=cv2.cvtColor(im,cv2.COLOR_BGR2BGRA)
        else:
            a=im[...,3:].astype(np.uint16); im=im.copy(); im[...,:3]=(im[...,:3]*a//255).astype(np.uint8)
        s.m=[np.ascontiguousarray(im)]
        while min(s.m[-1].shape[:2])>4 and len(s.m)<9:
            h,w=s.m[-1].shape[:2]; s.m.append(np.ascontiguousarray(cv2.resize(s.m[-1],(max(1,w//2),max(1,h//2)),interpolation=cv2.INTER_AREA)))
        n=len(s.m); s.n=n; s.p=(U8*n)(*[m.ctypes.data_as(U8) for m in s.m]); s.w=(C.c_int*n)(*[m.shape[1] for m in s.m]); s.h=(C.c_int*n)(*[m.shape[0] for m in s.m])
        s.asp=im.shape[1]/im.shape[0]
def V(*a): return np.array(a,float)
def rot(yaw=0,pitch=0,roll=0):
    y,p,r=np.radians([yaw,pitch,roll]);cy,sy,cp,sp,cr,sr=np.cos(y),np.sin(y),np.cos(p),np.sin(p),np.cos(r),np.sin(r)
    return np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cp,-sp],[0,sp,cp]])@np.array([[cr,-sr,0],[sr,cr,0],[0,0,1]])
class Scene:
    def __init__(s,W=1080,H=1920):
        s.W,s.H=W,H; s.fb=np.zeros((H,W,3),np.uint8); s.zb=np.zeros((H,W),np.float32)
    def cam(s,pos,look,roll=0,fov=65):
        s.C=np.array(pos,float);F=np.array(look,float)-s.C;F/=np.linalg.norm(F);R=np.cross(V(0,1,0),F);R/=np.linalg.norm(R);Up=np.cross(F,R)
        r=np.radians(roll);R,Up=R*np.cos(r)+Up*np.sin(r),Up*np.cos(r)-R*np.sin(r)
        s.F,s.R,s.Up=F,R,Up;s.f=s.H/2/np.tan(np.radians(fov)/2);s.L=[]
    def quad(s,tex,O,U,Vv,gain=1,alpha=1,add=0,poly=None,hole=None,fog=None,edge=1,bias=0,lodb=0):
        if alpha<=.003:return
        s.L.append((tex,np.asarray(O,float),np.asarray(U,float),np.asarray(Vv,float),gain,alpha,add,poly,hole,fog,edge,bias,lodb))
    def card(s,tex,c,w,h=None,R=None,**k):
        """centered card facing -z (to camera moving +z)"""
        if h is None:h=w/tex.asp
        R=np.eye(3) if R is None else R
        U=R@V(w,0,0);Vv=R@V(0,-h,0);s.quad(tex,np.asarray(c,float)-U/2-Vv/2,U,Vv,**k)
    def proj(s,P):
        d=np.asarray(P,float)-s.C;z=d@s.F
        return s.W/2+s.f*(d@s.R)/z,s.H/2-s.f*(d@s.Up)/z,z
    def render(s):
        W,H=s.W,s.H;L.clearfb(s.fb.ctypes.data_as(C.c_void_p),s.zb.ctypes.data_as(C.c_void_p),W*H)
        J=np.stack([s.R/s.f,-s.Up/s.f,s.F-s.R*(W/2-.5)/s.f+s.Up*(H/2-.5)/s.f],1)
        it=[]
        for q in s.L:
            tex,O,U,Vv=q[:4];cs=np.stack([O,O+U,O+Vv,O+U+Vv])-s.C;z=cs@s.F
            if z.max()<.05:continue
            if z.min()>.05:
                x=W/2+s.f*(cs@s.R)/z;y=H/2-s.f*(cs@s.Up)/z;b=[int(max(0,np.floor(x.min())-1)),int(max(0,np.floor(y.min())-1)),int(min(W,np.ceil(x.max())+2)),int(min(H,np.ceil(y.max())+2))]
                if b[0]>=b[2] or b[1]>=b[3]:continue
            else:b=[0,0,W,H]
            it.append((np.linalg.norm(cs.mean(0))-q[11],b,q))
        it.sort(key=lambda a:-a[0])
        for _,b,q in it:
            tex,O,U,Vv,gain,alpha,add,poly,hole,fog,edge,bias,lodb=q
            M=np.stack([U,Vv,O-s.C],1)
            if abs(np.linalg.det(M))<1e-9:continue
            A=np.linalg.inv(M)@J;c=Q();c.A[:]=A.ravel().tolist();g=[gain]*3 if np.isscalar(gain) else list(gain);c.gain[:]=g;c.alpha=alpha;c.add=add;c.edge=edge;c.lodb=lodb
            if fog:c.fog[:]=fog[0];c.fogd=fog[1];c.fog0=fog[2]
            if poly is not None:c.np=len(poly);c.poly[:len(poly)*3]=[float(v) for e in poly for v in e]
            if hole:c.hx,c.hy,c.hr,c.hasp=hole
            c.x0,c.y0,c.x1,c.y1=b
            L.quad(s.fb.ctypes.data_as(C.c_void_p),s.zb.ctypes.data_as(C.c_void_p),W,C.byref(c),tex.p,tex.w,tex.h,tex.n)
        return s.fb
def shards(seed,n=16):
    """voronoi cells of unit square as half-plane polys + centroid"""
    r=np.random.RandomState(seed);P=r.rand(n,2);out=[]
    g=np.stack(np.meshgrid(np.linspace(0,1,60),np.linspace(0,1,60)),-1).reshape(-1,2);own=((g[:,None]-P[None])**2).sum(-1).argmin(1)
    for i in range(n):
        c=g[own==i]
        if len(c)==0:continue
        e=[]
        for j in np.argsort(((P-P[i])**2).sum(1))[1:9]:
            d=P[i]-P[j];m=(P[i]+P[j])/2;ln=np.hypot(*d);e.append((d[0]/ln,d[1]/ln,-(d@m)/ln))
        out.append((e,c.mean(0),r.randn(3),r.rand()))
    return out
def ease(t,a,b):
    x=np.clip((t-a)/(b-a),0,1);return x*x*(3-2*x)
def back(t,a,d=.35,s=1.9):
    x=np.clip((t-a)/d,0,1)-1;return 0 if t<a else x*x*((s+1)*x+s)+1
def spl(K):
    """smooth path through rows of [time, value, value, ...]"""
    K=np.array(K,float);f=PchipInterpolator(K[:,0],K[:,1:]);return lambda t:f(np.clip(t,K[0,0],K[-1,0]))
