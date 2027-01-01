from kopf import *
def gesicht(V,F,yf,z0,z1,x1,soft,base=.02):
    # Maske: vorne, zwischen Stirn und Kinn
    m=ss2(yf+.25,yf-.1,V[:,1])*ss2(z0-.12,z0+.12,V[:,2])*ss2(z1+.15,z1-.15,V[:,2])*ss2(x1+.12,x1-.12,np.abs(V[:,0]))
    c=np.exp(np.log(base)*(1-m)+np.log(soft)*m); return fair(V,F,c)
def ss2(a,b,x): k=np.clip((x-a)/(b-a),0,1); return k*k*(3-2*k)
if __name__=='__main__':
    s=setup(300,16); s.render.resolution_x=1200; world(color='#ffe6ea',strength=.55); backdrop('#ffc2d0','#ff8fae',y=9,size=40,rad=.8)
    W=porz('w','#f4ece2',rough=.45,coat=.25)
    for k,(nm,soft) in enumerate((('m',3e-3),('m',1e-4),('f',3e-3),('f',1e-4))):
        d=np.load(f'kopf_{nm}.npz'); V=d['V']; F=[list(dict.fromkeys(f)) for f in d['F'].tolist()]
        V=gesicht(V,F,-.35,-.95,.45,.62,soft)
        me=bpy.data.meshes.new('h'); me.from_pydata(V.tolist(),[],F); me.materials.append(W); q=link(bpy.data.objects.new('h',me)); q.location=((k-1.5)*2.9,0,-.4)
        q.rotation_euler=(0,0,-.35)
        for p in me.polygons: p.use_smooth=True
        m=q.modifiers.new('ss','SUBSURF'); m.render_levels=2
    cam=camera(85); look(cam,(0,-14,.5),(0,0,-.5)); cam.data.type='ORTHO'; cam.data.ortho_scale=3.4
    cam.data.sensor_fit='VERTICAL'
    area('key',(-9,-8,6),(0,0,0),3,2200,(1,.96,.9)); area('rim',(8,3.4,2.5),(0,0,0),2,1200,(1,.9,.9))
    print(render('/tmp/claude-0/s/292135342584/scratchpad/emblem/r/d/q.png'))
