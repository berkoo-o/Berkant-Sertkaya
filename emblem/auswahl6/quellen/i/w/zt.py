import lib,subprocess,time,resource; from e1 import *
vorb(); L,_=szene(); s='img 300 16 2\n'+'\n'.join(L); r=subprocess.run(['./ptx'],input=s.encode(),capture_output=True); print(r.returncode,len(r.stdout),resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime)
