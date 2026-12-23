# Original soundtrack, fully synthesised (no licensed audio). python3 audio.py out.wav
import numpy as np, wave, sys
R=48000;D=19.5;N=int(R*D);mus=np.zeros(N);fx=np.zeros(N);rng=np.random.default_rng(7);B=.53333
def put(b,t,x,g=1):
    i=int(t*R);x=x[:max(0,N-i)];b[i:i+len(x)]+=g*x
def T(d):return np.arange(int(d*R))/R
def f(m):return 440*2**((m-69)/12)
def pluck(m,d=.7):
    t=T(d);return (np.sin(2*np.pi*f(m)*t)+.35*np.sin(4*np.pi*f(m)*t)*np.exp(-t*8)+.12*np.sin(8*np.pi*f(m)*t)*np.exp(-t*25))*np.exp(-t*5.5)*np.minimum(1,t*400)
def bass(m,d=.45):
    t=T(d);return np.tanh(1.6*np.sin(2*np.pi*f(m)*t))*np.exp(-t*4)*np.minimum(1,t*200)
def kick():
    t=T(.3);return np.sin(2*np.pi*(48*t+9*(1-np.exp(-t*28))))*np.exp(-t*13)
def noise(d,lo,hi):
    n=int(d*R);F=np.fft.rfft(rng.standard_normal(n));q=np.fft.rfftfreq(n,1/R);F[(q<lo)|(q>hi)]=0;x=np.fft.irfft(F,n);return x/abs(x).max()
def hat():return noise(.06,7000,15000)*np.exp(-T(.06)*70)
def clap():return noise(.18,900,5000)*np.exp(-T(.18)*24)
def tick(hz):
    t=T(.09);return np.sin(2*np.pi*hz*t)*np.exp(-t*60)+.4*noise(.09,2500,9000)*np.exp(-t*120)
def whoosh(d=.6):
    return noise(d,300,3500)*np.sin(np.pi*np.linspace(0,1,int(d*R)))**2
# countdown: sparse pulse
for i in range(12):
    put(mus,i*B,bass(33 if i<8 else 32),.32 if i%2==0 else .16)
for i in range(3):put(fx,i*2*B,tick(1500),.5);put(fx,(i*2+1)*B,tick(1000),.28)
put(fx,3.2,tick(700),.6)
# groove from the moment the tutor takes over
ch=[(41,[65,69,72,76]),(43,[67,71,74,79]),(40,[64,67,71,76]),(45,[64,69,72,76])]
for b in range(12,34):
    root,c=ch[((b-12)//4)%4];t=b*B
    if b>=30:root,c=36,[64,67,72,76]
    put(mus,t,kick(),.55);put(mus,t,bass(root),.3);put(mus,t+B*.75,bass(root),.16)
    if b%2:put(mus,t,clap(),.16)
    put(mus,t+B/2,hat(),.12);put(mus,t+B/4,hat(),.05)
    for j,k in enumerate([0,2,1,3]):put(mus,t+j*B/4,pluck(c[k]+(12 if j==3 else 0)),.13)
for k in[36,48,60,64,67,72,76]:put(mus,34*B,pluck(k,1.4),.17)
# pen on paper
for a,d in[(3.55,.9),(4.75,.4),(6.7,1.35),(8.3,1.45),(10.,1.35),(11.45,.35)]:
    x=noise(d,1800,7000);t=T(d);x*=(.35+.65*abs(np.sin(2*np.pi*3.7*t)))*np.minimum(1,np.minimum(t,d-t)*30);put(fx,a,x,.13)
t=T(.5);put(fx,5.,(np.sin(2*np.pi*155*t)+np.sign(np.sin(2*np.pi*147*t))*.25)*np.exp(-t*8),.4)
for i,m in enumerate([76,81,88]):put(fx,11.6+i*.08,pluck(m,1.),.35)
for a in(5.95,12.15,15.95):put(fx,a,whoosh(),.24)
for i in range(3):put(fx,13.37+i*.42,pluck(72+4*i,.4),.3)
put(fx,16.5,kick(),.8)
for m in(72,79,84,88):put(fx,16.5,pluck(m,1.6),.2)
x=mus*.8+fx;w=int(.012*R);x=np.tanh(x*1.1);x[-int(.5*R):]*=np.linspace(1,0,int(.5*R));x*=.85/abs(x).max()
l=x;r=x.copy();r[w:]=.93*x[w:]+.07*x[:-w]
o=wave.open(sys.argv[1],'wb');o.setnchannels(2);o.setsampwidth(2);o.setframerate(R);o.writeframes((np.stack([l,r],1)*32767).astype('<i2').tobytes())
