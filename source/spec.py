"""Rest position in armature metres. Global +X is the courier's left."""
from math import sin,cos,pi
SIGNS={'L':1,'R':-1}
def chain(kind,side):
    k=SIGNS[side]
    if kind=='Arm':
        return ((.337*k,0.,1.176),(.432*k,.116,.917),(.456*k,-.114,.716),(.550568*k,.673484,.809514))
    return ((.142*k,.004,.796),(.173*k,-.125,.487),(.176*k,-.017,.157),(.242375*k,-.700392,.509601))
FOCUS=(0.,-2.15,1.615)
PIVOT=(0.,-.089,1.663)
PICK=(-.432,-.441,.895)
ADDRESS=(-.432,-.559,.585)
def commands():
    out={'CTRL-Root':(0.,0.,0.),'CTRL-COG':(0.,0.,.864),'CTRL-Look':FOCUS}
    for side in SIGNS:
        for k,end,bend in [('Arm','Hand','Elbow'),('Leg','Foot','Knee')]:
            p=chain(k,side)
            out['CTRL-'+end+'.'+side]=p[2]
            out['CTRL-'+bend+'.'+side]=p[3]
    return out
HOME=commands()
TAKE={'CTRL-COG':(0.,0.,.824),'CTRL-Hand.R':PICK,'CTRL-Look':ADDRESS}
GRIPS={'L':.21,'R':.21}
CLAMP={'L':.21,'R':.65}
def pose(obj,points=None,grip=None,offset=(0,0,0)):
    import bpy
    from mathutils import Vector
    assert obj.type=='ARMATURE'
    controls=obj.pose.bones
    for name,origin in HOME.items():
        b=controls[name];b.rotation_mode='XYZ';b.rotation_euler=(0,0,0);b.scale=(1,1,1)
        b.location=(Vector(offset) if name=='CTRL-Root' else Vector((points or {}).get(name,origin))-Vector(origin))
    for side,value in (grip or GRIPS).items():
        controls['CTRL-Hand.'+side]['Grip']=float(value)
    obj.update_tag();bpy.context.view_layer.update()

