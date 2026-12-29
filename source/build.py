"""Rebuild both rig instances and the original stage. Run in an empty background session."""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from stage import *
A=group('01 | Sprout A')
B=group('02 | Sprout B')
W=group('03 | Control outlines')
P=group('04 | Mail fixture')
F=group('05 | Deck')
U=group('06 | Second deck')
L=group('07 | Light and lens')
G=group('08 | Neutral diagram')
primary=skeleton(A,W);other=duplicate(primary,B,SHIFT)
skin(primary,A);skin(other,B,True)
pose(primary);pose(other,{},dict(L=.74,R=.34))
podium(F,0.,teal);podium(U,SHIFT,plum)
parcel(P);studio(L);controls(G,primary)
for q in (G,B,U):
    q.hide_render=True
    CTX.view_layer.layer_collection.children[q.name].hide_viewport=True
for screen in DB.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            s=area.spaces.active;s.clip_start=.01
            s.shading.color_type='MATERIAL';s.shading.show_cavity=True
            s.region_3d.view_perspective='CAMERA';s.region_3d.view_camera_zoom=11
            s.overlay.show_relationship_lines=False;s.overlay.show_floor=False
            s.overlay.show_axis_x=False;s.overlay.show_axis_y=False;s.overlay.show_extras=False
            s.overlay.show_cursor=False
for q in CTX.selected_objects:q.select_set(False)
CTX.view_layer.objects.active=primary;primary.select_set(True)
b.ops.object.mode_set(mode='POSE')
primary.data.bones.active=primary.data.bones['CTRL-Hand.R']
primary.data.bones.active.select=True
CTX.view_layer.update()
for r in (primary,other):
    assert len(r.animation_data.drivers)==4
    for f in r.animation_data.drivers:
        assert f.driver.is_valid and f.driver.is_simple_expression
        assert f.driver.variables[0].targets[0].id==r
print('Sprout',len(DB.objects),'objects',len(primary.data.bones),'bones',len(DB.materials),'materials')
b.ops.wm.save_as_mainfile(filepath=str(ROOT/'Sprout.blend'),compress=True)

