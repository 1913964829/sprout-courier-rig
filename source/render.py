"""Render pose references, leaving the saved project untouched."""
import bpy,sys
from pathlib import Path
from math import radians
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from spec import *
S=bpy.context.scene
view=bpy.context.view_layer
r=bpy.data.objects['Sprout A'];b=bpy.data.objects['Sprout B']
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
dest=Path(args[0]).resolve() if args else Path(__file__).resolve().parents[1]/'views'
dest.mkdir(exist_ok=True)
w,n=map(int,args[1:3]) if args else (1620,32)
S.render.resolution_x=w;S.render.resolution_y=w*2//3;S.cycles.samples=n
for i in (map(int,args[3:]) if len(args)>3 else range(1,6)):
    for head,show in [('02',i==5),('04',i==3),('05',i!=2),('06',i==5),('08',i==2)]:
        col=next(x for x in S.collection.children if x.name.startswith(head))
        col.hide_render=not show;view.layer_collection.children[col.name].hide_viewport=not show
    bpy.data.objects['Studio | sweep'].hide_render=i==2
    view.update()
    pose(r)
    if i==3:pose(r,TAKE,CLAMP)
    elif i==4:pose(r,{'CTRL-COG':(.01,.019,.778),'CTRL-Hand.R':(-.431,-.232,.742),'CTRL-Hand.L':(.458,-.303,.834),'CTRL-Look':(0,-1.7,1.256)})
    elif i==5:
        pose(r,{'CTRL-Hand.L':(.478,-.305,.951),'CTRL-Look':(.656,-1.68,1.493)},dict(L=.53,R=.12))
        pose(b,{'CTRL-Look':(-.644,-1.89,1.75)},dict(L=.74,R=.34))
        b.pose.bones['CTRL-Root'].rotation_euler.z=radians(126)
        b.update_tag()
    view.update()
    S.camera=next(x for x in S.objects if x.type=='CAMERA' and x.name.startswith('%02d |'%i))
    S.render.filepath=str(dest/('view-%02d.png'%i))
    bpy.ops.render.render(write_still=True)
    print('Rendered Sprout view',i,flush=True)

