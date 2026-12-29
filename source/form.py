"""Shared in-house primitives, materials and scene defaults for Sprout. Blender 4.5.18 LTS."""
import bpy as b,bmesh,sys
from math import pi,sin,cos,sqrt,atan2,radians
from mathutils import Vector
from pathlib import Path
from random import Random
ROOT=Path(__file__).resolve().parents[1]
b.ops.wm.read_factory_settings(use_empty=True)
CTX=b.context
DB=b.data
S=CTX.scene
S.name='Sprout'
S.unit_settings.system='METRIC'
CTX.preferences.filepaths.save_version=0
for screen in DB.screens:
    for area in screen.areas:
        for space in area.spaces:
            if space.type=='FILE_BROWSER' and space.params:
                space.params.directory=b'./'*500
                space.params.directory=b'//'
S.render.fps=24
S.render.engine='CYCLES'
S.render.use_persistent_data=True
S.render.resolution_x=1680;S.render.resolution_y=1120;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB'
S.render.filepath='//views/preview.png'
S.render.use_stamp_filename=False;S.render.use_stamp_hostname=False;S.render.use_stamp_date=False
S.cycles.max_bounces=9;S.cycles.diffuse_bounces=3;S.cycles.transmission_bounces=7;S.cycles.glossy_bounces=2;S.cycles.transparent_max_bounces=18
S.cycles.samples=48;S.cycles.use_denoising=True
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
rng=Random(2039)
def lin(col):
    def ch(k):
        a=int(col[k:k+2],16)/255.
        return a/12.92 if a<.04045 else ((a+.055)/1.055)**2.4
    return tuple(ch(k) for k in (0,2,4))+(1.,)
def material(name,rgb,rough=.54,metal=0.,pattern=None,glow=0):
    m=DB.materials.new(name);m.use_nodes=True;m.diffuse_color=lin(rgb)
    nodes=m.node_tree.nodes;link=m.node_tree.links.new
    bs=nodes.get('Principled BSDF');bs.location=(230,10)
    bs.inputs['Base Color'].default_value=lin(rgb)
    bs.inputs['Metallic'].default_value=metal
    bs.inputs['Roughness'].default_value=rough
    nodes.get('Material Output').location=(580,10)
    if glow:
        bs.inputs['Emission Color'].default_value=lin(rgb)
        bs.inputs['Emission Strength'].default_value=glow
    if pattern:
        kind,other,amount=pattern
        coordinate=nodes.new('ShaderNodeTexCoord');coordinate.location=(-960,95)
        scale=nodes.new('ShaderNodeVectorMath');scale.operation='MULTIPLY';scale.location=(-720,95)
        scale.inputs[1].default_value={'coating':(70,70,70),'weave':(55,62,72),'slate':(1,.9,7),'linen':(55,62,72),'lime':(3,3,3),'stone':(9,9,9)}[kind]
        link(coordinate.outputs['Object'],scale.inputs[0])
        n=nodes.new('ShaderNodeTexNoise');n.location=(-480,95)
        n.inputs['Scale'].default_value=3.1
        n.inputs['Detail'].default_value=3.5;n.inputs['Roughness'].default_value=.51
        n.inputs['Distortion'].default_value=.66 if kind in ('weave',) else .12
        link(scale.outputs[0],n.inputs['Vector'])
        ramp=nodes.new('ShaderNodeValToRGB');ramp.location=(-212,168)
        lo,hi=ramp.color_ramp.elements
        lo.position=.29;hi.position=.69;lo.color=lin(rgb);hi.color=lin(other)
        link(n.outputs['Fac'],ramp.inputs[0]);link(ramp.outputs[0],bs.inputs['Base Color'])
        bump=nodes.new('ShaderNodeBump');bump.location=(-102,-131)
        bump.inputs['Strength'].default_value=amount;bump.inputs['Distance'].default_value=.002
        link(n.outputs['Fac'],bump.inputs['Height']);link(bump.outputs[0],bs.inputs['Normal'])
    return m
def group(key):
    col=DB.collections.new(key);S.collection.children.link(col);return col
def make(key,data,where,at=(0,0,0),mat=None,par=None,rot=(0,0,0)):
    o=DB.objects.new(key,data);where.objects.link(o)
    if par:o.parent=par
    o.location=at;o.rotation_euler=rot
    if mat:o.data.materials.append(mat)
    return o
def empty(key,col,at=(0,0,0),par=None,yaw=0):
    q=make(key,None,col,at,None,par,(0,0,yaw));q.empty_display_size=.032;q.empty_display_type='PLAIN_AXES'
    return q
def geo(key,v,f):
    m=DB.meshes.new(key+' | geometry')
    m.from_pydata(v,[],f);m.update()
    return m
def bevel(q,width,n=3):
    if width:
        e=q.modifiers.new('Soft edge','BEVEL');e.width=width;e.segments=n;e.harden_normals=True
        a=q.modifiers.new('Surface normals','WEIGHTED_NORMAL');a.keep_sharp=True
    return q
def block(key,col,at,w,mat,rounding=0,par=None,rot=(0,0,0)):
    v=[(x*w[0],y*w[1],z*w[2]) for z in (-.5,.5) for y in (-.5,.5) for x in (-.5,.5)]
    f=[(1,0,2,3),(4,5,7,6),(4,0,1,5),(1,3,7,5),(3,2,6,7),(2,0,4,6)]
    return bevel(make(key,geo(key,v,f),col,at,mat,par,rot),rounding)
def array(o,count,off):
    a=o.modifiers.new('Repeat at pitch','ARRAY');a.count=count;a.use_relative_offset=False
    a.use_constant_offset=True;a.constant_offset_displace=off
    return o
def profile(key,col,at,rz,mat,par=None,rot=(0,0,0),n=36,cap=True):
    v=[(r*cos(i*2*pi/n),r*sin(i*2*pi/n),z) for r,z in rz for i in range(n)]
    h=len(rz)-1
    f=[(i+j*n,(i+1)%n+j*n,(i+1)%n+(j+1)*n,i+(j+1)*n) for j in range(h) for i in range(n)]
    if cap:f.extend([tuple(reversed(range(n))),tuple(h*n+i for i in range(n))])
    q=make(key,geo(key,v,f),col,at,mat,par,rot)
    for p in q.data.polygons:
        if p.index<h*n:p.use_smooth=True
    return q
def cyl(key,col,at,r,h,mat,par=None,rot=(0,0,0),n=32,edge=0):
    return bevel(profile(key,col,at,[(r,-h*.5),(r,h*.5)],mat,par,rot,n),edge,2)
def ball(key,col,at,r,mat,par=None,rot=(0,0,0),n=18):
    g=bmesh.new();bmesh.ops.create_uvsphere(g,u_segments=n,v_segments=max(8,n//2),radius=1.)
    for v in g.verts:v.co.x*=r[0];v.co.y*=r[1];v.co.z*=r[2]
    me=DB.meshes.new(key+' | volume');g.to_mesh(me);g.free()
    for p in me.polygons:p.use_smooth=True
    return make(key,me,col,at,mat,par,rot)
def rod(name,col,p,q,r,mat,par=None):
    a,d=Vector(p),Vector(q);span=d-a
    return cyl(name,col,(a+d)*.5,r,span.length,mat,par,span.to_track_quat('Z','Y').to_euler(),14)
def line(name,col,pts,r,mat,par=None):
    d=DB.curves.new(name+' | section','CURVE');d.dimensions='3D'
    s=d.splines.new('POLY');s.points.add(len(pts)-1)
    for p,pt in zip(s.points,pts):p.co=(*pt,1)
    d.bevel_depth=r;d.bevel_resolution=3;d.use_fill_caps=True
    return make(name,d,col,mat=mat,par=par)
def letters(name,col,at,txt,size,mat,par=None,rot=(pi/2,0,0),align='CENTER'):
    d=DB.curves.new(name+' | type','FONT')
    d.body=txt;d.align_x=align;d.align_y='CENTER';d.size=size;d.resolution_u=8;d.offset=size*.012;d.extrude=.000062
    return make(name,d,col,at,mat,par,rot)
def point(obj,pt):obj.rotation_euler=(Vector(pt)-obj.location).to_track_quat('-Z','Y').to_euler()

def span(key,col,x0,x1,y0,y1,z0,z1,mat,rounding=0,par=None):
    assert x1>x0 and y1>y0 and z1>z0,key
    return block(key,col,((x0+x1)*.5,(y0+y1)*.5,(z0+z1)*.5),(x1-x0,y1-y0,z1-z0),mat,rounding,par)


# Dimensions are metres. Front is -Y. Local XZ profiles are wound as seen from the front.
S.unit_settings.length_unit='METERS'
S.frame_start=1;S.frame_end=1
X=(pi/2,0,0)
Y=(0,pi/2,0)
def rounded(w,h,r,n=8):
    assert 0<r and 2*r<=min(w,h)
    return [(cx+cos(((j+i/n)*pi/2))*r,cz+sin(((j+i/n)*pi/2))*r)
        for j,(cx,cz) in enumerate(((w/2-r,h/2-r),(-w/2+r,h/2-r),(-w/2+r,-h/2+r),(w/2-r,-h/2+r)))
        for i in range(n+1)]
def shape(name,col,at,points,d,mat,par=None,edge=0,rot=(0,0,0)):
    n=len(points)
    verts=[(x,y,z) for y in (-d/2,d/2) for x,z in points]
    faces=[tuple(range(n)),tuple(reversed(range(n,2*n)))]
    faces.extend([(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)])
    o=make(name,geo(name,verts,faces),col,at,mat,par,rot)
    return bevel(o,edge)
def panel(name,col,at,w,d,h,r,mat,par=None,edge=0,rot=(0,0,0)):
    return shape(name,col,at,rounded(w,h,r),d,mat,par,edge,rot)
def frame(name,col,at,w,d,h,r,iw,ih,ir,mat,par=None,edge=0,offset=(0.,0.),rot=(0,0,0)):
    outer=rounded(w,h,r);inner=rounded(iw,ih,ir)
    assert iw<w and ih<h
    n=len(outer)
    inner=[(x+offset[0],z+offset[1]) for x,z in inner]
    verts=[(x,y,z) for p in (outer,inner) for y in (-d/2,d/2) for x,z in p]
    def k(l,i):return l*n+i%n
    faces=[]
    for j in range(n):
        for left,right in [(0,1),(1,3),(3,2),(2,0)]:
            faces.append((k(left,j),k(right,j),k(right,j+1),k(left,j+1)))
    o=make(name,geo(name,verts,faces),col,at,mat,par,rot)
    return bevel(o,edge)
def torus(name,col,at,r,t,mat,par=None,rot=(0,0,0),n=72):
    o=profile(name,col,at,[(r+cos(i*pi/9)*t,sin(i*pi/9)*t) for i in range(19)],mat,par,rot,n,False)
    return o

