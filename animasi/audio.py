# Muzik latar + kesan bunyi, disintesis sepenuhnya (tiada rakaman luar). python3 audio.py keluar.wav
import numpy as np, sys, wave, json, os
DIR=os.path.dirname(os.path.abspath(__file__))
SR=44100; N=60*SR; L=np.zeros(N+SR*4); Rr=np.zeros(N+SR*4); rng=np.random.default_rng(3)
def add(t,x,v=1,pan=0):
    i=int(t*SR); L[i:i+len(x)]+=x*v*(1-max(0,pan)); Rr[i:i+len(x)]+=x*v*(1+min(0,pan))
def tm(d): return np.arange(int(d*SR))/SR
f=lambda m:440*2**((m-69)/12)
def marimba(m,d=.9):
    t=tm(d);w=2*np.pi*f(m);return (np.sin(w*t)*np.exp(-5*t)+.25*np.sin(4*w*t)*np.exp(-16*t))*np.minimum(1,t/.003)
def uke(m,d=.8):
    t=tm(d);return sum(np.sin(2*np.pi*f(m)*k*t)*np.exp(-(3.5+2.2*k)*t)/k**1.3 for k in range(1,6))*np.minimum(1,t/.004)
def bass(m,d=.7):
    t=tm(d);return np.sin(2*np.pi*f(m)*t)*np.exp(-3*t)*np.minimum(1,t/.01)
def noise(d,lo,hi):
    n=int(d*SR);X=np.fft.rfft(rng.standard_normal(n));q=np.fft.rfftfreq(n,1/SR);X*=np.exp(-(q/hi)**2)*(1-np.exp(-(q/lo)**2));x=np.fft.irfft(X,n);return x/np.abs(x).max()
# --- muzik: 25 bar x 2.4 s = 60 s (100 bpm) ---
C,G,Am,F=(48,[60,64,67]),(43,[59,62,67]),(45,[60,64,69]),(41,[60,65,69])
prog=[C,G,Am,F]*5+[C,G,F,G,C]
mel=[[76,0,79,76,72,0,74,76],[74,0,71,74,79,0,74,0],[72,0,76,72,69,0,72,76],[77,76,74,72,74,0,0,0],
     [79,0,76,79,84,0,79,76],[74,76,79,0,74,0,71,0],[72,74,76,0,81,0,79,76],[77,0,76,74,72,0,74,0]]
b=.6
for k,(ro,ch) in enumerate(prog):
    T0=k*4*b; tense=11<=k<16   # bar menunggu lampu: iringan sahaja
    if k==24:
        for j,m in enumerate([48,60,64,67,72,76]): add(T0+j*.05,uke(m,2.2),.2)
        add(T0+.35,marimba(84,1.6),.2); continue
    add(T0,bass(ro),.28); add(T0+2*b,bass(ro+7 if ro<46 else ro-5),.2)
    for bt in (.5,1,1.5,2.5,3,3.5):
        for j,m in enumerate(ch): add(T0+bt*b+j*.012,uke(m,.5),.055,(-.3,0,.3)[j])
    if k and not tense:
        for j,m in enumerate(mel[k%8]):
            if m: add(T0+j*b/2,marimba(m),.17,.15)
    if k>=16:
        for j in range(8): add(T0+j*b/2,noise(.05,5000,12000)*np.exp(-tm(.05)*70),.05 if j%2 else .025)
music=(L.copy(),Rr.copy()); L[:]=0; Rr[:]=0
# --- kesan bunyi (masa sepadan dengan adegan.js) ---
amb=noise(60,80,420)*np.minimum(1,np.minimum(tm(60),60-tm(60))); add(0,amb,.06)
for sd,p in [(-1,1.2),(1,2.4),(-1,4.3),(1,6.2),(-1,7.4),(1,8.8),(-1,10.6),(1,12.6),(-1,15),(1,17.6),(-1,20),(1,22.6),(-1,25),(1,27.4),(-1,28.9)]:
    t=tm(2.4);e=np.exp(-((t-1.2)/np.where(t<1.2,.42,.3))**2);v=.10 if 14<p<23 else .17
    s=max(0,p-1.2);x=noise(2.4,150,1100)*e;add(s,x[int(max(0,1.2-p)*SR):],v,.35*sd)
for a,d in ((31.4,1.7),(32,1.6)): t=tm(d);add(a,noise(d,300,900)*(1-t/d)**1.5*np.minimum(1,t/.2),.08)
t=tm(.09);click=np.sin(2*np.pi*180*t)*np.exp(-60*t)+.5*noise(.09,1500,5000)*np.exp(-90*t);add(27.5,click,.6)
for j,m in enumerate((79,84)): add(27.65+j*.12,marimba(m),.25)
for j,m in enumerate((72,76,79,84)): add(34+j*.09,marimba(m,1.2),.28)
bt=tm(.07);beep=np.sin(2*np.pi*1050*bt)*np.sin(np.pi*bt/.07)
x=34.6
while x<51.9: add(x,beep,.075 if x<48 else .1); x+=.5 if x<48 else .25
def step(v): t=tm(.08);return (noise(.08,200,1400)*np.exp(-55*t)+.5*np.sin(2*np.pi*95*t)*np.exp(-45*t))*v
for x in np.arange(9.8,13,.34): add(x,step(1),.15,-.3)
for x in np.arange(23.8,25.5,.3): add(x,step(1),.13,-.2)
for j,x in enumerate(np.arange(39.3,50,.44)): add(x,step(1),.16,-.4+.8*(x-39)/11)
for x in np.arange(39.5,50,.64): t=tm(.05);add(x,np.sin(2*np.pi*620*t)*np.exp(-110*t),.12,-.4+.8*(x-39)/11)  # tongkat
for j,m in enumerate((84,88,91,96)): add(51.8+j*.1,marimba(m,1),.12,.2)
for j,m in enumerate((72,76,79,84,88,91)): add(56.7+j*.07,marimba(m,1.2),.16)
# --- suara watak; muzik dan kesan bunyi diperlahankan semasa dialog ---
V=np.zeros(N)
for k,t0 in json.load(open(os.path.join(DIR,'suara/masa.json'))).items():
    with wave.open(os.path.join(DIR,f'suara/{k}.wav')) as r: y=np.frombuffer(r.readframes(-1),'<i2')/32768
    y=y/np.sqrt((y[abs(y)>.05]**2).mean())*.2; i=int(t0*SR); V[i:i+len(y)]+=y[:N-i]
gate=(np.abs(V)>.004).astype(float); w=int(.45*SR); cs=np.cumsum(np.pad(gate,(w,w))); duck=np.clip((cs[2*w:]-cs[:-2*w])/w*2.5,0,1)[:N]
k=int(.12*SR); duck=np.convolve(duck[::10],np.ones(k//10)/(k//10),'same').repeat(10)[:N]
bed=np.stack([music[0]*.95+L,music[1]*.95+Rr],1)[:N]; bed*=.33/np.percentile(np.abs(bed),99.5)
out=bed*(1-.68*duck)[:,None]+V[:,None]*1.25
if len(sys.argv)>2: print('nisbah suara:latar (dB) semasa dialog',round(20*np.log10((V[gate>0]*1.25).std()/(bed*(1-.68*duck)[:,None])[gate>0].std()),1))
T=tm(60);out*=np.minimum(1,np.minimum(T/.3,(60-T)/.9))[:,None]
out=np.tanh(out*1.5)*.88
w=wave.open(sys.argv[1],'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((out*32767).astype('<i2').tobytes())
