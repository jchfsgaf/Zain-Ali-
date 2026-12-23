# python3 compose.py raw.mp4 captions.json overlay_dir out.mp4
import cv2,json,sys,subprocess as sp,numpy as np,wave,os
raw,cj,ov,out=sys.argv[1:];C1,C2=176/24,190/24;R=C2-C1;WIPE=14.7-R;D=WIPE+3.5;F=30;W,H=1080,1920
src=lambda t:t if t<C1 else t+R
v=cv2.VideoCapture(raw);fr=[]
while 1:
    ok,f=v.read()
    if not ok:break
    fr.append(f)
h,w=fr[0].shape[:2];caps=json.load(open(cj))
rd=lambda p:cv2.imread(p,cv2.IMREAD_UNCHANGED)
ci=[rd(f'{ov}/cap{i}.png') for i in range(len(caps))]
def over(b,o):
    if o.shape[2]==3:return o
    a=o[...,3:].astype('u2');return ((o[...,:3].astype('u2')*a+b.astype('u2')*(255-a)+127)//255).astype('u1')
def warp(im,s,cx,cy,**k):return cv2.warpAffine(im,np.float32([[s,0,cx*(1-s)],[0,s,cy*(1-s)]]),(W,H),flags=cv2.INTER_LINEAR,**k)
tmp=out+'.wav';SR=48000
a=np.frombuffer(sp.run(['ffmpeg','-loglevel','error','-i',raw,'-vn','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'f4').reshape(-1,2).copy()
i1,i2=int(C1*SR),int(C2*SR);x=int(.02*SR);r=np.linspace(0,1,x)[:,None]
m=np.concatenate([a[:i1],a[i1:i1+x]*(1-r)+a[i2:i2+x]*r,a[i2+x:]])
f=int(.25*SR);m[-f:]*=np.linspace(1,0,f)[:,None]
A=np.zeros((int(D*SR),2));A[:len(m)]=m[:len(A)]
def put(t,y,g):
    i=int(t*SR);y=y[:len(A)-i];A[i:i+len(y)]+=g*y[:,None]
def T(d):return np.arange(int(d*SR))/SR
def pz(n,d=.8):
    t=T(d);q=440*2**((n-69)/12);return sum(np.sin(2*np.pi*q*k*t)*np.exp(-t*(4+3*k))/k**1.3 for k in range(1,7))*np.minimum(1,t*500)
rng=np.random.default_rng(3);n=int(.5*SR);s=np.convolve(rng.standard_normal(n),np.ones(14)/14,'same')*np.sin(np.pi*np.linspace(0,1,n))**2
put(WIPE,s,.35);t=T(.3)
for hh in(WIPE+.48,):
    put(hh,np.sin(2*np.pi*(50*t+8*(1-np.exp(-t*30))))*np.exp(-t*12),.45)
    for k in(48,60,64,67,72):put(hh,pz(k,1.2),.1)
for j,k in enumerate([67,72,76,79,76,72,67,71,74,79]):put(WIPE+.98+j*.125,pz(k,.4),.09)
for k in(48,55,64,72,76,84):put(WIPE+2.25,pz(k,1.2),.11)
A=np.clip(A,-1,1);o=wave.open(tmp,'wb');o.setnchannels(2);o.setsampwidth(2);o.setframerate(SR);o.writeframes((A*32767).astype('<i2').tobytes());o.close()
p=sp.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(F),'-i','-','-i',tmp,'-vf','scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-crf','17','-preset','fast','-af','loudnorm=I=-14:TP=-1.5','-ar','48000','-c:a','aac','-b:a','192k','-movflags','+faststart',out],stdin=sp.PIPE)
S=H/h
for i in range(int(D*F)):
    t=i/F;u=src(t);f=fr[min(int(u*24+1e-6),len(fr)-1)]
    f=cv2.resize(f,(round(w*S),H),interpolation=cv2.INTER_LANCZOS4);q=(f.shape[1]-W)//2;f=f[:,q:q+W]
    if t<.75:f=warp(f,1+.3*(1-t/.75)**2,455,900)            # opening punch-in on the paper
    z=t-C1
    if 0<=z<.35:                                            # flash cut hides the trimmed half second
        k=(1-z/.35)**2;f=warp(f,1+.1*k,380,1150);f=cv2.addWeighted(f,1-.9*k,np.full_like(f,255),.9*k,0)
    for c,im in zip(caps,ci):
        if c['t'][0]<=u<c['t'][1] and t<WIPE+.3:
            e=min(1,(u-c['t'][0])/.14);s=1+.22*(1-e)**2 if c['t'][0]>0 else 1
            f=over(f,im if s==1 else warp(im,s,540,c['y']+90))
    if t>=WIPE:f=over(f,rd(f'{ov}/end{min(104,round((t-WIPE)*30)):03d}.png'))
    p.stdin.write(f.tobytes())
p.stdin.close();p.wait();os.remove(tmp);print('dur',D)
