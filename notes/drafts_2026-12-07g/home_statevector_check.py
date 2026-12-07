# Independent home check of the 12-07g draft numbers (own code, not the drafts' tools).
import numpy as np
n=12; N=2**n
idx=np.arange(N)
bits=((idx[:,None]>>np.arange(n))&1)
def rx_all(psi,t):
    c,s=np.cos(t/2),-1j*np.sin(t/2)
    for q in range(n):
        psi=psi.reshape(-1,2,2**q); a=psi[:,0,:].copy(); b=psi[:,1,:].copy()
        psi=np.stack([c*a+s*b,s*a+c*b],axis=1).reshape(N)
    return psi
def rz_all(psi,t):
    z=1-2*bits; return psi*np.exp(-1j*t/2*z.sum(1))
zz=sum((1-2*bits[:,q])*(1-2*bits[:,q+1]) for q in range(n-1))
def rzz(psi,t): return psi*np.exp(-1j*t/2*zz)
def step(psi,sign=1): return rx_all(rzz(rx_all(psi,sign*.25),sign*.5),sign*.25)
def bad(psi): return rx_all(rz_all(rzz(rx_all(psi,.25),.5),.4),.3)
def badinv(psi): return rx_all(rzz(rz_all(rx_all(psi,-.3),-.4),-.5),-.25)
z0=np.zeros(N,complex); z0[0]=1
for s in (1,2,4):
    f=z0.copy(); b=z0.copy(); f2=z0.copy(); b2=z0.copy()
    for _ in range(s): f=step(f); b=step(b,-1); f2=bad(f2); b2=badinv(b2)
    print('s',s,'sym maxdiff',np.abs(abs(f)**2-abs(b)**2).max(),'bad maxdiff',np.abs(abs(f2)**2-abs(b2)**2).max())
for name,k in (('0101',sum(1<<q for q in range(1,n,2))),('1010',sum(1<<q for q in range(0,n,2))),('0000',0)):
    p=np.zeros(N,complex); p[k]=1; out=[]
    for s in range(1,9):
        p=step(p)
        if s in (1,2,4,6,8): out.append(round(abs(p[k])**2,3))
    print(name,out)
