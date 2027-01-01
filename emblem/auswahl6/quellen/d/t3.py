from fig import *
import bmesh
s=setup(360,16); world(color='#ffe6ea',strength=.55); backdrop('#ffc2d0','#ff8fae')
W=porz('w','#f4ece2',rough=.45,coat=.25)
k=0
for nm in ('Male','Female'):
    old=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'/home/user/Berkant-Sertkaya/figuren/quaternius/base/Superhero_{nm}_FullBody.gltf')
    new=[o for o in bpy.data.objects if o not in old]; print([(o.name,o.type,len(o.data.vertices) if o.type=='MESH' else 0,tuple(o.dimensions)) for o in new if o.type=='MESH'])
    dg=bpy.context.evaluated_depsgraph_get()
    for o in new:
        if o.type!='MESH' or len(o.data.vertices)<3000: o.hide_render=True; continue
        V=np.array([o.matrix_world@v.co for v in o.data.vertices]); z=V[:,2].max(); print(z,V[V[:,2]>z-.3].min(0),V[V[:,2]>z-.3].max(0))
        me=o.data; F=[tuple(p.vertices) for p in me.polygons if all(V[i][2]>z-.42 for i in p.vertices)]
        for sm in (0,1):
            n=bpy.data.meshes.new('h'); n.from_pydata([tuple((v-np.array((0,0,z-.13)))*8) for v in V],[],F); n.materials.append(W); q=link(bpy.data.objects.new('h',n)); q.location=((k-1.5)*2.6,0,0); k+=1
            for p in n.polygons: p.use_smooth=True
            bm=bmesh.new(); bm.from_mesh(n); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-3); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); bm.to_mesh(n); print(len(n.vertices))
            if sm: m=q.modifiers.new('s','LAPLACIANSMOOTH'); m.lambda_factor=1; m.iterations=12
            m=q.modifiers.new('ss','SUBSURF'); m.render_levels=2
cam=camera(85); look(cam,(5,-26,.35),(0,0,-.2))
area('key',(-6,-8,6),(0,0,0),3,1800,(1,.96,.9)); area('rim',(4,3.4,2.5),(0,0,0),2,420,(1,.9,.9)); area('fill',(4,-5,0),(0,0,0),4,60,(1,.8,.85))
bpy.context.scene.render.resolution_x=900
print(render('/tmp/claude-0/s/292135342584/scratchpad/emblem/r/d/q.png'))
