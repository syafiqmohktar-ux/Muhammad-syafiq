# Jana suara watak: python suara.py <folder model facebook/mms-tts-zlm>  -> suara/*.wav + suara.js (gerak bibir)
import torch,numpy as np,subprocess,sys,os,json,wave
from transformers import VitsModel,AutoTokenizer
D=sys.argv[1];m=VitsModel.from_pretrained(D).eval();tk=AutoTokenizer.from_pretrained(D);os.makedirs('suara',exist_ok=True)
# id: (masa mula, watak, teks)
L={'n0':(6.2,'n','aduh, banyaknya kereta.'),'b1':(14.1,'b','nenek nak melintas? mari saya tolong!'),
'n1':(16.95,'n','boleh, cu. terima kasih!'),'b2':(20.1,'b','biar saya bawa bakul ini.'),'b3':(23.9,'b','kita tekan butang dahulu.'),
'b4a':(36.05,'b','pandang kanan.'),'b4b':(37.1,'b','kiri.'),'b4c':(38,'b','dan kanan lagi.'),'n2':(41.2,'n','perlahan-lahan ya, cu.'),'b5':(44.3,'b','baik, nek!'),
'n3':(51.5,'n','terima kasih! baiknya hati kamu.'),'b6':(54.5,'b','sama-sama, nek!'),'b7':(57.1,'b','kecil-kecil pun, boleh membantu!')}
FX={'n':'asetrate=14400,aresample=44100,vibrato=f=5.5:d=0.07,lowpass=f=6500','b':'asetrate=18600,aresample=44100,rubberband=pitch=1.2:formant=preserved:pitchq=quality,highpass=f=140'}
out={'n':[],'b':[]}
for k,(t,w,s) in L.items():
    c=[]
    for seed in range(5):
        torch.manual_seed(seed);m.noise_scale=.6;m.noise_scale_duration=.5;m.speaking_rate=.8 if w=='n' else .7
        with torch.no_grad(): c.append(m(**tk(s,return_tensors='pt')).waveform[0].numpy())
    x=sorted(c,key=len)[2];on=np.where(abs(x)>.02*abs(x).max())[0];x=x[max(0,on[0]-300):on[-1]+900]
    r=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar','16000','-ac','1','-i','-','-af',FX[w],'-f','f32le','-ar','44100','-'],input=x.astype('f4').tobytes(),capture_output=True,check=True)
    y=np.frombuffer(r.stdout,'f4').copy();y*=.9/abs(y).max();n=1470
    with wave.open(f'suara/{k}.wav','wb') as o:o.setnchannels(1);o.setsampwidth(2);o.setframerate(44100);o.writeframes((y*32767).astype('<i2').tobytes())
    e=np.array([np.sqrt((y[i:i+n]**2).mean()) for i in range(0,len(y),n)]);e=np.clip(e/np.percentile(e,92),0,1)
    e=[round(float(v),2) if v>.08 else 0 for v in e];out[w].append([t,e])
    print(k,t,'->',round(t+len(y)/44100,2),''.join('_.-=#'[int(v*4)] for v in e))
json.dump({k:v[0] for k,v in L.items()},open('suara/masa.json','w'))
open('suara.js','w').write('// dijana oleh suara.py: [masa mula, kelantangan setiap 1/30 s]\nconst SUARA='+json.dumps(out,separators=(',',':'))+';\n')
