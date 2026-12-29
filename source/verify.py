"""Independent rig checks. Inspect evaluated pose, geometry, ownership and weight data."""
from pathlib import Path
from math import sin,cos,pi,atan2,degrees,isfinite
import bpy,sys
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from spec import HOME,GRIPS,TAKE,CLAMP,pose
O=bpy.data.objects;view=bpy.context.view_layer
A=O['Sprout A'];B=O['Sprout B']
tags=('L','R')
chains=[('Upper','Fore','Hand','Elbow'),('Thigh','Shin','Foot','Knee')]
maxima={}
def check(ok,why):
    if not ok:raise ValueError(why)
def below(k,e,t):
    check(isfinite(e) and e<t,k+' error '+str(e))
    maxima[k]=max(e,maxima.get(k,0.))
def dist(k,a,b,t=.002):below(k,(Vector(a)-Vector(b)).length,t)
def graph():return bpy.context.evaluated_depsgraph_get()
def ev(o):return o.evaluated_get(graph())
def bones(r):return ev(r).pose.bones
def vertices(o):
    q=ev(o)
    return [q.matrix_world @ v.co for v in q.data.vertices]
def pos(o):return ev(o).matrix_world.translation
def gap(o):
    return {axis:[min(v[axis] for v in o),max(v[axis] for v in o)] for axis in range(3)}
def owned(r,n):return O[r.name[-1]+' / '+n]
def intersection(o):
    q=ev(o)
    return BVHTree.FromPolygons([q.matrix_world@v.co for v in q.data.vertices],[p.vertices[:] for p in q.data.polygons])
def head_clear(r):
    # Helmet meets its own mounting ball. Test visor and face against neck and upper body instead.
    face=[o for o in O if o.type=='MESH' and o.parent==r and o.parent_bone=='DEF-Head' and ('Visor |' in o.name or 'Display |' in o.name)]
    base=[o for o in O if o.type=='MESH' and o.parent==r and o.parent_bone=='DEF-Hull']
    check(len(face)>=6 and len(base)>=10,'incomplete shell')
    trees={o.name:intersection(o) for o in face+base}
    for a in face:
        for b in base:check(not trees[a.name].overlap(trees[b.name]),a.name+' intersects '+b.name)
def structure(r):
    pb=r.pose.bones
    check(len(pb)==42 and all(n in pb and pb[n].custom_shape for n in HOME),'missing controls')
    count=0
    for q in pb:
        for c in q.constraints:
            check(c.target==r and c.subtarget in pb,'cross-rig target')
            if c.type=='IK':
                check(c.chain_count==2 and c.pole_target==r and c.pole_subtarget in pb and not c.use_stretch,'pole or chain')
                check(not c.mute and c.influence==1.,'IK disabled')
                count+=1
    check(count==4,'IK count')
    drivers=r.animation_data.drivers
    check(len(drivers)==4,'driver count')
    for f in drivers:
        d=f.driver
        check(d.is_valid and d.is_simple_expression and not f.mute and d.variables[0].targets[0].id==r,'driver destination')
    total=0
    for side in tags:
        for k,an,bn in [('Arm','Upper','Fore'),('Leg','Thigh','Shin')]:
            o=owned(r,'Bellows '+k+'.'+side)
            check(o.parent==r and o.modifiers[0].type=='ARMATURE' and o.modifiers[0].object==r and o.modifiers[0].show_viewport,'sleeve binding')
            check(set(o.vertex_groups.keys())=={'DEF-'+an+'.'+side,'DEF-'+bn+'.'+side},'sleeve group names')
            check(len(o.data.vertices)==408,'sleeve resolution')
            both=0
            for v in o.data.vertices:
                ok=all(.0<=a.weight<=1. for a in v.groups) and abs(sum(a.weight for a in v.groups)-1)<.00001
                check(ok,'skin weight sum')
                if len(v.groups)==2:both+=1
                total+=1
            check(both==360,'blended count')
    return total
def audit(r,inputs,grips,origin=(0,0,0),yaw=0.,ground=True):
    pb=bones(r);base=r.matrix_world;root=Matrix.Translation(origin)@Matrix.Rotation(yaw,4,'Z')
    for k,home in HOME.items():
        goal=root@Vector(inputs.get(k,home))
        dist('control',pb[k].head,goal,.0001)
    for side in tags:
        suf='.'+side
        for n1,n2,end,pole in chains:
            pin=pb['CTRL-'+end+suf]
            high=pb['DEF-'+n1+suf];low=pb['DEF-'+n2+suf]
            joint=high.tail;body=high.head;t=pin.head
            dist('endpoint',base@low.tail,base@t)
            dist('endpoint',base@pb['DEF-'+end+suf].head,base@t)
            dist('joint',joint,low.head,.0001)
            ax=(t-body).normalized();u=joint-body;v=pb['CTRL-'+pole+suf].head-body
            q=(u-u.dot(ax)*ax).normalized().dot((v-v.dot(ax)*ax).normalized())
            check(q>.998,'pole side '+end+suf+' '+str(q))
            d=(pb['DEF-'+end+suf].matrix.to_quaternion().rotation_difference(pin.matrix.to_quaternion())).angle
            below('rotation',min(abs(d),abs(d-2*pi)),.001)
        palm=pb['DEF-Hand'+suf].matrix
        hand=base@palm
        dist('palm',pos(owned(r,'Palm'+suf)),hand@Vector((0,0,-.047)))
        a,b=[owned(r,'Pad'+letter+suf) for letter in 'AB']
        inv=hand.inverted()
        edges=[(inv@pos(o)).x for o in (a,b)]
        width=min((inv@v).x for v in vertices(b))-max((inv@v).x for v in vertices(a))
        below('finger offset',abs(sum(edges)),.0002)
        below('grip',abs(width-(.145-.100*grips[side])),.0002)
        if ground:
            bottom=min(p.z for p in vertices(owned(r,'Sole'+suf)))
            below('sole',abs(bottom),.0005)
            dist('ankle',base@pb['DEF-Foot'+suf].head,base@root@Vector(HOME['CTRL-Foot'+suf]))
    head=pb['DEF-Head'];aim=(pb['CTRL-Look'].head-head.head).normalized()
    forward=head.vector.normalized()
    angle=degrees(atan2(forward.cross(aim).length,forward.dot(aim)))
    below('eye',angle,1.)
    # The visor centre axis is the local negative Y of its actual rigid object.
    surface=(ev(owned(r,'Visor | glass')).matrix_world.to_3x3()@Vector((0,-1,0))).normalized()
    look=(base.to_3x3()@aim).normalized()
    below('visor',degrees(atan2(surface.cross(look).length,surface.dot(look))),1.)
def contact():
    pa,pb=[gap(vertices(owned(A,'Pad'+k+'.R'))) for k in 'AB']
    handle=gap(vertices(O['Parcel | clamp']))
    for edge,expect in [(pa[0][1],handle[0][0]),(pb[0][0],handle[0][1])]:
        below('contact',abs(edge-expect),.0003)
    for finger in (pa,pb):
        for axis in (1,2):
            common=min(finger[axis][1],handle[axis][1])-max(finger[axis][0],handle[axis][0])
            check(common>.035,'insufficient overlap')
    return round((pb[0][0]-pa[0][1])*1000,3)
def fault_test():
    ik=A.pose.bones['MCH-Fore.R'].constraints[0]
    group=owned(A,'Bellows Arm.R').vertex_groups[0]
    for obj,prop,wrong,msg in [(ik,'target',B,'cross-rig target'),(ik,'mute',True,'IK disabled'),(group,'name','Detached','sleeve group names')]:
        correct=getattr(obj,prop)
        try:
            setattr(obj,prop,wrong);view.update()
            try:structure(A)
            except ValueError as e:check(msg in str(e),str(e))
            else:raise AssertionError('undetected '+msg)
        finally:
            setattr(obj,prop,correct);view.update()
        structure(A)
    print('PASS 3 detected faults, restored targets, IK and weights')
def exercise():
    # All four sleeves must deform inside their own armature, apart from rigid object motion.
    start={}
    for rig in (A,B):
        pose(rig)
        for kind in ('Arm','Leg'):
            for side in tags:
                q=owned(rig,'Bellows '+kind+'.'+side);start[q]=vertices(q)[0]
    for i in range(36):
        r=A if i%2==0 else B
        phi=i*2*pi/36
        cfg={'CTRL-COG':(.014*sin(phi),.012*cos(phi),.82+.035*cos(phi)),
             'CTRL-Look':(.61*sin(phi),-1.56+.23*cos(phi),1.45+.37*cos(2*phi))}
        grip={'L':(i%7)/6,'R':(i%5)/4}
        for side,sign in [('L',1),('R',-1)]:
            cfg['CTRL-Hand.'+side]=(sign*(.461+.052*cos(2*phi)), -.204-.157*sin(phi*3+sign),.866+.107*cos(phi+sign))
        pose(r,cfg,grip);audit(r,cfg,grip)
    shifts=[(vertices(o)[0]-initial).length for o,initial in start.items()]
    check(min(shifts)>.002,'sleeve did not move')
    print('PASS 36 planted poses, 144 limb checks, 8 sleeves deform')
    pose(A,TAKE,CLAMP);pose(B)
    audit(A,TAKE,CLAMP);head_clear(A)
    print('PASS right pad gap mm',contact(),'target contacts, clear visor')
    restA=[pos(owned(A,'PadA.'+x)).copy() for x in tags]
    for u in (0.,.25,1.):
        g={'L':u,'R':1-u};pose(B,{},g);audit(B,{},g)
        for j,s in enumerate(tags):dist('isolation',pos(owned(A,'PadA.'+s)),restA[j],.000001)
    posB=pos(owned(B,'PadB.R')).copy()
    for grip in (dict(L=.21,R=.0),dict(L=.21,R=1.),dict(L=1.,R=.21)):
        pose(A,TAKE,grip);audit(A,TAKE,grip)
        dist('isolation',pos(owned(B,'PadB.R')),posB,.000001)
    move=(.24,-.081,.115);pose(A,TAKE,CLAMP,move)
    A.pose.bones['CTRL-Root'].rotation_euler.z=.34;A.update_tag();view.update()
    audit(A,TAKE,CLAMP,move,.34,False)
    print('PASS independent A/B controls, mirrored jaws, root translation and yaw')
def main():
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    view.layer_collection.children['02 | Sprout B'].hide_viewport=False;view.update()
    check(not bpy.data.libraries and not bpy.utils.blend_paths(absolute=True,packed=False),'external dependency')
    check(A.data!=B.data and len(bpy.data.armatures)==2,'independent skeletons')
    check(not bpy.data.actions and not any(t.use_module for t in bpy.data.texts),'embedded code or action')
    check(len([q for q in O if q.type=='CAMERA'])==5,'camera count')
    print('PASS 2 rigs, 42 bones per rig, 8 IK,',structure(A)+structure(B),'weighted vertices')
    answer='--answer' in args
    audit(A,TAKE if answer else {},CLAMP if answer else GRIPS)
    audit(B,{},dict(L=.74,R=.34));head_clear(A)
    if answer:contact()
    print('PASS first evaluated state','answer' if answer else 'neutral')
    exercise()
    fault_test()
    pose(A,TAKE,CLAMP);pose(B,{},dict(L=.74,R=.34))
    audit(A,TAKE,CLAMP);audit(B,{},dict(L=.74,R=.34));contact()
    print('PASS max endpoint mm %.5f, sole mm %.5f, gaze deg %.5f, grip mm %.5f'%(maxima['endpoint']*1000,maxima['sole']*1000,max(maxima['eye'],maxima['visor']),maxima['grip']*1000))
    if '--save' in args:
        dest=Path(args[args.index('--save')+1]).resolve()
        check(dest.suffix=='.blend' and dest.parent.is_dir() and not dest.exists(),'use a new file')
        view.layer_collection.children['02 | Sprout B'].hide_viewport=True;view.update()
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
        print('PASS saved answer')
if __name__=='__main__':main()

