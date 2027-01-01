import sys, math, os
sys.path.insert(0,'/tmp/claude-0/s/292135342584/scratchpad/kz/')
from kzlib import *
import bmesh
def setup(px,spp,bounces=14,exp=0.):
    s=reset(px,px,spp,25); s.render.threads_mode='FIXED'; s.render.threads=2
    c=s.cycles; c.max_bounces=bounces; c.transmission_bounces=bounces; c.glossy_bounces=6; c.transparent_max_bounces=12
    c.sample_clamp_indirect=8; c.sample_clamp_direct=0
    s.view_settings.view_transform='Khronos PBR Neutral'; s.view_settings.look='None'; s.view_settings.exposure=exp
    return s
def glass(name,color='#ffffff',dens=0.,rough=0.,ior=1.45,tint='#ffffff',emit=None,es=0,film=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
    o=nt.nodes.new('ShaderNodeOutputMaterial'); g=nt.nodes.new('ShaderNodeBsdfPrincipled')
    g.inputs['Transmission Weight'].default_value=1; g.inputs['Base Color'].default_value=srgb(tint); g.inputs['Roughness'].default_value=rough; g.inputs['IOR'].default_value=ior
    if film: g.inputs['Thin Film Thickness'].default_value=film
    sh=g.outputs[0]
    if emit:
        g.inputs['Emission Color'].default_value=srgb(emit); g.inputs['Emission Strength'].default_value=es
    # Schattenstrahlen durchlassen, sonst werfen Glaskoerper schwarze Schatten
    lp=nt.nodes.new('ShaderNodeLightPath'); tr=nt.nodes.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=srgb(color if dens else tint)
    mx=nt.nodes.new('ShaderNodeMixShader'); nt.links.new(lp.outputs['Is Shadow Ray'],mx.inputs[0]); nt.links.new(sh,mx.inputs[1]); nt.links.new(tr.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],o.inputs['Surface'])
    if dens:
        v=nt.nodes.new('ShaderNodeVolumeAbsorption'); v.inputs['Color'].default_value=srgb(color); v.inputs['Density'].default_value=dens; nt.links.new(v.outputs[0],o.inputs['Volume'])
    return m
def emi(name,color,s):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
    o=nt.nodes.new('ShaderNodeOutputMaterial'); e=nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=srgb(color); e.inputs[1].default_value=s; nt.links.new(e.outputs[0],o.inputs[0]); return m
def card(loc,tgt,w,h,color,s,cam=False,trans=True,gloss=True):
    """Leuchtflaeche, fuer die Kamera unsichtbar, in Spiegelung und Brechung sichtbar"""
    me=bpy.data.meshes.new('card'); me.from_pydata([(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[],[(0,1,2,3)]); me.materials.append(emi('c',color,s))
    o=link(bpy.data.objects.new('card',me)); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('Z','Y').to_euler()
    o.visible_camera=cam; o.visible_transmission=trans; o.visible_glossy=gloss; o.visible_shadow=False; return o
def bg(inner,outer,env='#000000',es=1.,cx=0.5,cy=0.5,rad=.75,trans=None,ts=1.):
    """Kamerahintergrund als weicher Verlauf im Bildfenster, Umgebung fuer Glas getrennt davon"""
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; nt=w.node_tree; nt.nodes.clear()
    N=nt.nodes.new; L=nt.links.new; o=N('ShaderNodeOutputWorld'); tc=N('ShaderNodeTexCoord'); vm=N('ShaderNodeVectorMath'); vm.operation='DISTANCE'; vm.inputs[1].default_value=(cx,cy,0)
    L(tc.outputs['Window'],vm.inputs[0]); r=N('ShaderNodeMapRange'); r.interpolation_type='SMOOTHSTEP'; r.inputs['From Max'].default_value=rad; L(vm.outputs['Value'],r.inputs['Value'])
    m=N('ShaderNodeMix'); m.data_type='RGBA'; m.inputs[6].default_value=srgb(inner); m.inputs[7].default_value=srgb(outer); L(r.outputs[0],m.inputs[0])
    b1=N('ShaderNodeBackground'); L(m.outputs[2],b1.inputs[0]); b2=N('ShaderNodeBackground'); b2.inputs[0].default_value=srgb(env); b2.inputs[1].default_value=es
    # Umgebung: oben hell, unten dunkel
    lp=N('ShaderNodeLightPath'); mx=N('ShaderNodeMixShader'); L(lp.outputs['Is Camera Ray'],mx.inputs[0]); L(b2.outputs[0],mx.inputs[1]); L(b1.outputs[0],mx.inputs[2])
    if trans:
        b3=N('ShaderNodeBackground'); b3.inputs[0].default_value=srgb(trans); b3.inputs[1].default_value=ts
        mt=N('ShaderNodeMixShader'); L(lp.outputs['Is Transmission Ray'],mt.inputs[0]); L(b2.outputs[0],mt.inputs[1]); L(b3.outputs[0],mt.inputs[2]); L(mt.outputs[0],mx.inputs[1])
    L(mx.outputs[0],o.inputs[0])
def mesh(name,v,f,m,bevel=0,seg=3,smooth=False):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in v],[],f); me.materials.append(m); me.update()
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    o=link(bpy.data.objects.new(name,me))
    if smooth:
        for p in me.polygons: p.use_smooth=True
    if bevel:
        b=o.modifiers.new('b','BEVEL'); b.width=bevel; b.segments=seg; b.limit_method='ANGLE'; b.harden_normals=True
        for p in me.polygons: p.use_smooth=True
    return o
def plate(name,tri,inset,thick,m,bevel=.012,side=0):
    """Dreieckige Glasscheibe: um inset nach innen versetzt; side=-1/0/1 verschiebt die Dicke zur Seite"""
    A,B,C=[Vector(p) for p in tri]; n=(B-A).cross(C-A); 
    if n.length<1e-6: return None
    n.normalize(); P=[A,B,C]; Q=[]
    for i in range(3):
        p=P[i]; u=(P[(i+1)%3]-p).normalized(); w=(P[i-1]-p).normalized(); s=u.cross(w).length
        Q.append(p+(u+w)*(inset/s))
    lo=(side-1)/2*thick; hi=(side+1)/2*thick
    v=[q+n*lo for q in Q]+[q+n*hi for q in Q]
    return mesh(name,v,[(0,2,1),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)],m,bevel)
