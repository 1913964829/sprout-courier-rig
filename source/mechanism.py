"""Build native controller, mechanism and deformation bone collections."""
from form import *
from spec import *
def widgets(group):
    out={}
    def poly(key,chains):
        v=[];e=[]
        for points in chains:
            n=len(v);v.extend(points);e.extend((i,i+1) for i in range(n,len(v)-1))
        me=DB.meshes.new('Outline '+key);me.from_pydata(v,e,[]);me.update()
        q=make('Handle '+key,me,group);q.hide_render=True;q.hide_set(True)
        out[key]=q
    def ellipse(x,y,z=0.,mode=False):
        return [(x*cos(i*pi/24),z,y*sin(i*pi/24)) if mode else (x*cos(i*pi/24),y*sin(i*pi/24),z) for i in range(49)]
    poly('Root',[ellipse(.712,.521),[(-.11,-.512,0),(0,-.656,0),(.11,-.512,0)]])
    poly('COG',[ellipse(.346,.267),[(-.347,0,0),(-.435,0,0)],[(.347,0,0),(.435,0,0)]])
    poly('Look',[ellipse(.168,.117,mode=True),ellipse(.059,.059,mode=True),[(0,0,-.142),(0,0,.142)]])
    poly('Bend',[[(0,0,-.065),(-.065,0,0),(0,0,.065),(.065,0,0),(0,0,-.065)],[(0,-.065,0),(0,0,.065),(0,.065,0),(0,0,-.065),(0,-.065,0)]])
    poly('Hand',[ellipse(.152,.133,-.067),ellipse(.15,.143,-.012,True)])
    poly('Foot',[[(-.123,-.318,-.142),(.123,-.318,-.142),(.158,-.249,-.142),(.158,.159,-.142),(-.158,.159,-.142),(-.158,-.249,-.142),(-.123,-.318,-.142)]])
    return out
def skeleton(collection,widget_collection):
    shapes=widgets(widget_collection)
    a=DB.armatures.new('Sprout A | skeleton')
    rig=make('Sprout A',a,collection)
    rig.show_in_front=True;a.display_type='BBONE'
    ctrl=a.collections.new('01 / Controls')
    mch=a.collections.new('02 / Mechanism')
    deform=a.collections.new('03 / Skin')
    CTX.view_layer.objects.active=rig;rig.select_set(True)
    b.ops.object.mode_set(mode='EDIT')
    def bone(key,head,tail=None,parent=None,connected=False,pole=None):
        ed=a.edit_bones.new(key);ed.head=head;ed.tail=Vector(head)+Vector((0,.084,0)) if tail is None else tail
        if parent:
            ed.parent=a.edit_bones[parent];ed.use_connect=connected;ed.use_inherit_rotation=True
        ed.use_deform=key.startswith('DEF-')
        ed.bbone_x=ed.bbone_z=.017
        if pole is not None:
            z=(Vector(pole)-ed.head).cross(ed.tail-ed.head).normalized()
            ed.align_roll(z)
        return ed
    for key,value in HOME.items():bone(key,value,parent=None if key=='CTRL-Root' else 'CTRL-Root')
    bone('DEF-Hull',HOME['CTRL-COG'],(0,0,1.274),'CTRL-COG')
    front=(0,-.224,PIVOT[2])
    bone('MCH-Gaze',PIVOT,front,'CTRL-COG')
    bone('DEF-Head',PIVOT,front,'CTRL-COG')
    for side in SIGNS:
        for kind,up,lo,end in [('Arm','Upper','Fore','Hand'),('Leg','Thigh','Shin','Foot')]:
            h,j,t,p=chain(kind,side)
            for layer in ('MCH-','DEF-'):
                upper=layer+up+'.'+side;lower=layer+lo+'.'+side
                bone(upper,h,j,'CTRL-COG',pole=p)
                bone(lower,j,t,upper,True,p)
                bone(layer+end+'.'+side,t,parent=lower)
        for letter,k in [('A',-1),('B',1)]:
            bone('DEF-Pad'+letter+'.'+side,Vector(chain('Arm',side)[2])+Vector((k*.0825,0,-.135)),parent='DEF-Hand.'+side)
    b.ops.object.mode_set(mode='OBJECT')
    for q in a.bones:
        for c in tuple(q.collections):c.unassign(q)
        (ctrl if q.name.startswith('CTRL-') else mch if q.name.startswith('MCH-') else deform).assign(q)
        if q.name.startswith('CTRL-'):
            q.color.palette='THEME03' if q.name.endswith('.L') else 'THEME02' if q.name.endswith('.R') else 'THEME04'
    pb=rig.pose.bones
    for name in HOME:
        p=pb[name];p.rotation_mode='XYZ';p.lock_scale=(True,)*3
        p.lock_rotation=(name.startswith(('CTRL-Elbow','CTRL-Knee','CTRL-Look')),)*3
        key=name.split('-')[1].split('.')[0]
        p.custom_shape=shapes.get(key,shapes['Bend']);p.use_custom_shape_bone_size=False
    def constraint(bone,type,ref):
        c=pb[bone].constraints.new(type);c.target=rig;c.subtarget=ref
        return c
    def copy(key):
        c=constraint('DEF-'+key,'COPY_TRANSFORMS','MCH-'+key)
        c.owner_space='POSE';c.target_space='POSE'
    c=constraint('MCH-Gaze','DAMPED_TRACK','CTRL-Look');c.track_axis='TRACK_Y'
    c=constraint('DEF-Head','COPY_TRANSFORMS','MCH-Gaze');c.owner_space='POSE';c.target_space='POSE'
    for side in SIGNS:
        suffix='.'+side
        for up,lo,end,pole in [('Upper','Fore','Hand','Elbow'),('Thigh','Shin','Foot','Knee')]:
            ik=constraint('MCH-'+lo+suffix,'IK','CTRL-'+end+suffix)
            ik.chain_count=2;ik.pole_target=rig;ik.pole_subtarget='CTRL-'+pole+suffix
            ik.pole_angle=0;ik.use_stretch=False;ik.use_tail=True;ik.iterations=240
            pb['MCH-'+up+suffix].ik_stretch=0.;pb['MCH-'+lo+suffix].ik_stretch=0.
            orient=constraint('MCH-'+end+suffix,'COPY_ROTATION','CTRL-'+end+suffix)
            orient.owner_space='POSE';orient.target_space='POSE'
            for n in (up,lo,end):copy(n+suffix)
        hand=pb['CTRL-Hand'+suffix]
        hand['Grip']=GRIPS[side]
        hand.id_properties_ui('Grip').update(min=0.,max=1.,soft_min=0.,soft_max=1.,default=.21,precision=3,description='0 = open, 1 = closed, 0.65 = parcel grip')
        for letter,k in [('A',-1),('B',1)]:
            pad=pb['DEF-Pad'+letter+suffix]
            d=pad.driver_add('location',0).driver;d.type='SCRIPTED'
            v=d.variables.new();v.type='SINGLE_PROP';v.name='g'
            v.targets[0].id=rig;v.targets[0].data_path='pose.bones["CTRL-Hand'+suffix+'"]["Grip"]'
            d.expression=('%+.6f'%(-k*.05))+'*g'
    mch.is_visible=False;deform.is_visible=False;ctrl.is_visible=True
    rig.update_tag();CTX.view_layer.update()
    return rig
def duplicate(rig,collection,dx):
    # Independent armature datablock, object action data, internal constraints and drivers.
    alt=rig.copy();alt.data=rig.data.copy();alt.name='Sprout B';alt.data.name='Sprout B | skeleton'
    collection.objects.link(alt);alt.location.x=dx
    for p in alt.pose.bones:
        for c in p.constraints:
            if hasattr(c,'target'):c.target=alt
            if c.type=='IK':c.pole_target=alt
    for f in alt.animation_data.drivers:
        for v in f.driver.variables:
            for t in v.targets:t.id=alt
    alt.update_tag();CTX.view_layer.update()
    return alt

