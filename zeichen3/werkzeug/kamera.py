# Kameratempo je Bild für den Ton (zeichen3/fahrt.json) und eine Übersicht zu Tempo, Beschleunigung und Drehung: python zeichen3/werkzeug/kamera.py <kam.json aus kamera.mjs>, im Hauptordner starten
import json,sys,numpy as np
o=np.array(json.load(open(sys.argv[1]))); P=240; y=o[:,1].copy(); y=np.unwrap(y*2*np.pi/P)*P/(2*np.pi); o[:,1]=y; v=np.gradient(o,1/50,axis=0); sp=np.linalg.norm(v[:,:3],axis=1); a=np.gradient(v,1/50,axis=0); ac=np.linalg.norm(a[:,:3],axis=1); dr=np.hypot(v[:,3],v[:,4]); da=np.hypot(a[:,3],a[:,4])
json.dump({'dt':.02,'v':[round(float(x),3) for x in sp]},open('zeichen3/fahrt.json','w'))
for t in np.arange(0,56.7,.5): 
    i=int(t*50); j=slice(i,i+25); print(f'{t:5.1f} y {o[i,1]:6.1f} x {o[i,0]:5.2f} z {o[i,2]:4.2f} | v {sp[j].mean():5.1f} (max {sp[j].max():5.1f}) a {ac[j].max():6.1f} | Drehung {dr[j].max():5.1f}°/s ({da[j].max():6.0f})')
