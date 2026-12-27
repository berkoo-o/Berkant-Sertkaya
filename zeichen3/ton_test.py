# Ton für den Bewegungstest: Panzer (echte Aufnahme), Kettenrasseln, Regen, Musik leise. Keine Stimme.
import numpy as np, subprocess, sys
R='C:/Users/sertk/function/'; SR=48000; D=5.2; n=int(D*SR)
def lade(p):
    r=subprocess.run(['ffmpeg','-v','error','-i',R+p,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout
    return np.frombuffer(r,np.float32).reshape(-1,2).astype(np.float64)
rms=lambda x:np.sqrt((x**2).mean())
def ein(x,ab,dauer=D): a=x[int(ab*SR):int((ab+dauer)*SR)]; return a/rms(a)
t=np.arange(n)/SR; vorbei=2.55
v=lade('nato/sfx/pzvorbei1.48k.wav'); e=np.array([rms(v[i:i+SR//2]) for i in range(0,len(v)-SR//2,SR//2)]); s=e.argmax()/2; print('lauteste Stelle der Aufnahme',s,'s')
pz=ein(v,max(0,s-vorbei)); h=np.exp(-((t-vorbei)/1.25)**2)*.85+.15; pan=np.clip((t-vorbei)/1.6,-1,1)
k=ein(lade('nato/sfx/pzkette2.48k.wav'),8)
fz=(pz*10**(-15/20)+k*10**(-21/20))*h[:,None]; fz[:,0]*=1+.25*np.clip(pan+.4,0,1); fz[:,1]*=1-.35*np.clip(pan+.4,0,1)
rg=ein(lade('zeichen/sfx/regen1.48k.wav'),2)*10**(-34/20)
mu=ein(lade('gruene/sfx/music_displaced.48k.wav'),17.45)*10**(-27/20)
m=fz+rg+mu; a=int(.03*SR); m[:a]*=np.linspace(0,1,a)[:,None]; b=int(.35*SR); m[-b:]*=np.linspace(1,0,b)[:,None]
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-15:TP=-1.5:LRA=11','-ar','48000',R+'zeichen3/vorschau/test_ton.wav'],input=m.astype(np.float32).tobytes())
