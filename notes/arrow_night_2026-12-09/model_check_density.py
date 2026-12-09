# Home check (no device), 6-qubit chain, density matrix: D = P_F(all 0) - P_B(all 0) for the declared symmetric TFIM
# step (J = h = 0.25), with (a) relaxation alone, (b) a fixed Z turn alone, (c) both, (d) an sx drive-axis error alone.
import numpy as np
n=6; N=2**n; idx=np.arange(N); bits=((idx[:,None]>>np.arange(n))&1); z=1-2*bits
zz=sum(z[:,q]*z[:,q+1] for q in range(n-1))
X=np.array([[0,1],[1,0]],complex); Y=np.array([[0,-1j],[1j,0]]); I2=np.eye(2)
def kron_on(op,q):
    m=np.array([[1]],complex)
    for k in reversed(range(n)): m=np.kron(m, op if k==q else I2)
    return m
def rot(axis,t): return np.cos(t/2)*I2-1j*np.sin(t/2)*axis
def step_u(sg,phi):
    ax=np.cos(phi)*X+np.sin(phi)*Y
    R=np.eye(N,dtype=complex)
    for q in range(n): R=kron_on(rot(ax,sg*0.25),q)@R
    Z=np.diag(np.exp(-1j*sg*0.5/2*zz))
    return R@Z@R
def amp_damp(rho,g):
    if g==0: return rho
    K0=np.array([[1,0],[0,np.sqrt(1-g)]],complex); K1=np.array([[0,np.sqrt(g)],[0,0]],complex)
    for q in range(n):
        A=kron_on(K0,q); B=kron_on(K1,q); rho=A@rho@A.conj().T+B@rho@B.conj().T
    return rho
def run(first,s,g,eps,phi):
    rho=np.zeros((N,N),complex); rho[0,0]=1
    E=np.diag(np.exp(-1j*eps/2*z.sum(1)))
    for sg in (first,-first):
        U=E@step_u(sg,phi)
        for _ in range(s): rho=amp_damp(U@rho@U.conj().T,g)
    return rho[0,0].real
for name,g,eps,phi in (("relaxation only",0.02,0,0),("Z turn only",0,0.1,0),("relaxation + Z turn",0.02,0.1,0),("relaxation + Z turn, other sign",0.02,-0.1,0),("sx axis error only",0,0,0.05)):
    print(f"{name:32s}", " ".join(f"s{s} D={run(1,s,g,eps,phi)-run(-1,s,g,eps,phi):+.4f}" for s in (1,2,4)))
