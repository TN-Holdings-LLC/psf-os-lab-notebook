# Home check (no device): forward-first (U then U-dagger) vs backward-first (U-dagger then U) on a 12-qubit TFIM chain,
# J = h = 0.25, symmetric step; P(all 0) with a fixed-sign Z turn eps on every qubit after every step (a frequency offset)
# and with a fixed-sign static ZZ zeta on every bond; and without any error.
import numpy as np
n=12; N=2**n; idx=np.arange(N); bits=((idx[:,None]>>np.arange(n))&1); z=1-2*bits
zz=sum(z[:,q]*z[:,q+1] for q in range(n-1))
def rx_all(psi,t):
    c,s=np.cos(t/2),-1j*np.sin(t/2)
    for q in range(n):
        psi=psi.reshape(-1,2,2**q); a=psi[:,0,:].copy(); b=psi[:,1,:].copy()
        psi=np.stack([c*a+s*b,s*a+c*b],axis=1).reshape(N)
    return psi
def step(psi,sg):
    psi=rx_all(psi,sg*0.25); psi=psi*np.exp(-1j*sg*0.5/2*zz); return rx_all(psi,sg*0.25)
def run(first,s,eps=0.0,zeta=0.0):
    psi=np.zeros(N,complex); psi[0]=1
    err=np.exp(-1j*(eps/2*z.sum(1)+zeta/2*zz))
    for sg in (first,-first):
        for _ in range(s): psi=step(psi,sg)*err
    return abs(psi[0])**2
for eps,zeta in ((0,0),(0.05,0),(-0.05,0),(0,0.05),(0,-0.05)):
    print(f"eps {eps:+.2f} zeta {zeta:+.2f}:", " ".join(f"s{s} D={run(1,s,eps,zeta)-run(-1,s,eps,zeta):+.4f}" for s in (1,2,4)))

# non-uniform fixed errors (one realization each), and a coherent over-rotation in every sx of the compiled rx
rng=np.random.default_rng(7)
def run_vec(first,s,epsv,zetav):
    psi=np.zeros(N,complex); psi[0]=1
    ph=(z*epsv).sum(1)/2+sum(zetav[q]*z[:,q]*z[:,q+1] for q in range(n-1))/2
    err=np.exp(-1j*ph)
    for sg in (first,-first):
        for _ in range(s): psi=step(psi,sg)*err
    return abs(psi[0])**2
for r in range(3):
    epsv=rng.normal(0,0.05,n); zetav=rng.normal(0,0.05,n-1)
    print("random eps/zeta", r, " ".join(f"s{s} D={run_vec(1,s,epsv,zetav)-run_vec(-1,s,epsv,zetav):+.4f}" for s in (1,2,4)))
# rx compiled as rz(pi/2) sx rz(t+pi) sx rz(5pi/2) with sx = exp(-i (pi/4)(1+d) X) (an over-rotation d of fixed sign)
def u1(op,psi,q):
    psi=psi.reshape(-1,2,2**q); a=psi[:,0,:].copy(); b=psi[:,1,:].copy()
    return np.stack([op[0,0]*a+op[0,1]*b,op[1,0]*a+op[1,1]*b],axis=1).reshape(N)
X=np.array([[0,1],[1,0]],complex)
def rz(t): return np.diag([np.exp(-1j*t/2),np.exp(1j*t/2)])
def sxd(d): return np.cos(np.pi/4*(1+d))*np.eye(2)-1j*np.sin(np.pi/4*(1+d))*X
def rx_comp(t,d): return rz(5*np.pi/2)@sxd(d)@rz(t+np.pi)@sxd(d)@rz(np.pi/2)
for t in (0.25,-0.25):
    ideal=np.cos(t/2)*np.eye(2)-1j*np.sin(t/2)*X
    m=rx_comp(t,0); ph=m[0,0]/ideal[0,0] if abs(ideal[0,0])>1e-9 else 1
    print("compiled rx check", t, np.allclose(m/ph,ideal))
def step_c(psi,sg,d):
    for q in range(n): psi=u1(rx_comp(sg*0.25,d),psi,q)
    psi=psi*np.exp(-1j*sg*0.5/2*zz)
    for q in range(n): psi=u1(rx_comp(sg*0.25,d),psi,q)
    return psi
def run_c(first,s,d):
    psi=np.zeros(N,complex); psi[0]=1
    for sg in (first,-first):
        for _ in range(s): psi=step_c(psi,sg,d)
    return abs(psi[0])**2
for d in (0.02,-0.02):
    print(f"sx over-rotation {d:+.2f}:", " ".join(f"s{s} D={run_c(1,s,d)-run_c(-1,s,d):+.4f}" for s in (1,2,4)))
