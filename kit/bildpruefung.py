# Findet einzelne Fehlbilder (Lichtblitz, schwarzes oder doppeltes Bild) und misst die Loop-Naht:  python kit/bildpruefung.py <video.mp4>
# Ausreißer über 1 sind verdächtig (Bild weicht von beiden Nachbarn ab, die Nachbarn gleichen sich); reparieren mit kit/bildfix.py
import subprocess, sys, numpy as np
W,H=270,480
p=subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-vf',f'scale={W}:{H}','-f','rawvideo','-pix_fmt','gray','-'],capture_output=True).stdout
a=np.frombuffer(p,np.uint8).reshape(-1,H,W).astype(np.float32); n=len(a)
d=np.array([np.abs(a[(i+1)%n]-a[i]).mean() for i in range(n)])
d2=np.array([np.abs(a[(i+1)%n]-a[i-1]).mean() for i in range(n)])
print('bilder',n,'naht',d[-1].round(2),'davor',d[-4:-1].round(2),'danach',d[:3].round(2))
print('schwarz',[i for i in range(n) if a[i].mean()<6][:10],'doppelt',int((d<.02).sum()))
# Einzelbild-Ausreisser: Bild weicht von beiden Nachbarn ab, die Nachbarn sind sich aber aehnlich
r=[(min(d[i-1],d[i])/(d2[i]+.4),i) for i in range(n)]; r.sort(reverse=True); print('ausreisser',[(round(float(x),2),i,round(i/50,2)) for x,i in r[:8]])
s=sorted(range(n),key=lambda i:-d[i])[:14]; print('grosse spruenge',[(i,round(i/50,2),round(float(d[i]),1)) for i in s])
