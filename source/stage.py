"""Cyclorama, parcel fixture and a geometric front projection of the actual custom shapes."""
from coat import *
from mathutils import Matrix
SHIFT=1.92
cloth=material('Studio / cove','b7d2c4',.74,.02)
plinth=material('Studio / sand','f5ead2',.53,.09)
deep=material('Studio / spruce','144440',.45,.32)
carton=material('Parcel / amber','d7883a',.46,.04)
paper=material('Parcel / stock','ffe3a0',.56)
graph=material('Board / deep cyan','113134',.68,.04)
chalk=material('Board / caption','f3fff3',.53,glow=.83)
gold=material('Board / right','ffac50',.37,glow=1.5)
cyan=material('Board / left','73fff0',.42,glow=1.08)
def parcel(col):
    x,y,z=PICK
    cyl('Stand | foot',col,(x,y,.032),.203,.064,deep,edge=.015)
    cyl('Stand | column',col,(x,y,.222),.098,.368,teal,edge=.006)
    for zz in (.075,.353):cyl('Stand | hinge',col,(x,y,zz),.116,.041,bronze,edge=.008)
    block('Stand | shelf',col,(x,y,.402),(.442,.352,.048),graphite,.021)
    block('Parcel | box',col,(x,y,.55),(.363,.268,.248),carton,.011)
    block('Parcel | lid',col,(x,y,.652),(.374,.279,.055),paper,.006)
    for s in (-1,1):
        block('Parcel | band',col,(x+s*.115,y,.555),(.024,.283,.256),tangerine,.003)
    block('Parcel | pad',col,(x,y,.685),(.138,.116,.016),graphite,.005)
    block('Parcel | riser',col,(x,y,.711),(.049,.035,.042),graphite,.003)
    block('Parcel | clamp',col,(x,y,z-.135),(.080,.041,.064),bronze,.005)
    panel('Parcel | address',col,(x,y-.137,.557),.151,.01,.098,.012,ice,edge=.003)
    letters('Parcel | tag',col,(x,y-.143,.573),'POST  07',.024,graphite)
    for i,w in enumerate([1,1,3,1,2,2,1,1,2,1,3,1,1,1]):
        block('Parcel | stripe',col,(x-.052+.008*i,y-.143,.538),(.0017*w,.002,.022),graphite)
def controls(col,rig):
    # A front view diagram is a guide for the default stance, never a second control rig.
    block('Chart | field',col,(0,1.22,1.125),(5.8,.035,3.34),graph,.009)
    for i in range(-18,19):
        block('Chart | grid X',col,(i*.13,1.199,1.1),(.001,.001,3.04),deep)
    for i in range(-11,12):
        block('Chart | grid Z',col,(0,1.199,1.1+i*.13),(5.49,.001,.001),deep)
    for key in HOME:
        p=rig.pose.bones[key]
        tone=cyan if key.endswith('.L') else gold if key.endswith('.R') else chalk
        shape=p.custom_shape.data
        def coord(i):
            q=p.matrix @ shape.vertices[i].co
            return (q.x,-.616,q.z+.026+.16*(q.y-p.head.y) if key!='CTRL-Look' else q.z+.028)
        for edge in shape.edges:
            u,v=[coord(i) for i in edge.vertices]
            if (Vector(u)-Vector(v)).length>.0002:
                curve=line('Chart | '+key,col,[u,v],.0045,tone)
                curve.visible_shadow=False
    for side in SIGNS:
        k=SIGNS[side];tone=cyan if side=='L' else gold
        for role,zz in [('Hand',.687),('Elbow',.939),('Knee',.399),('Foot',.156)]:
            q=rig.pose.bones['CTRL-'+role+'.'+side]
            x,y,z=q.head
            if role=='Hand':z-=.067
            if role=='Foot':z-=.142
            line('Chart | leader',col,[(x,-.681,z+.026),(k*.783,-.681,zz),(k*.917,-.681,zz)],.003,tone)
            letters('Chart | label',col,(k*.966,-.681,zz),role.upper()+'  .'+side,.089,tone,align='LEFT' if side=='L' else 'RIGHT')
        letters('Chart | side',col,(k*1.24,-.679,1.249),'L E F T' if side=='L' else 'R I G H T',.076,tone)
    for txt,sz,x,z in [('S P R O U T',.126,-1.215,2.026),('CONTROL MAP',.064,-1.21,1.907),('11   /   CTRL',.083,1.216,2.02),('4    /   IK',.074,1.215,1.906)]:
        letters('Chart | key',col,(x,-.686,z),txt,sz,chalk)
    for key,orig,dest in [('LOOK',(-.166,1.64),(-.802,1.58)),('COG',(.341,.89),(.925,1.048)),('ROOT',(-.694,.026),(-.91,-.086))]:
        line('Chart | note',col,[(orig[0],-.687,orig[1]),(dest[0],-.687,dest[1])],.003,chalk)
        letters('Chart | note',col,(dest[0]+(.038 if dest[0]>0 else -.038),-.687,dest[1]),key,.078,chalk,align='LEFT' if dest[0]>0 else 'RIGHT')
def podium(C,x,tone):
    cyl('Plinth | foot',C,(x,0,-.048),.875,.065,deep,n=112,edge=.014)
    cyl('Plinth | band',C,(x,0,-.024),.878,.013,tone,n=112,edge=.004)
    cyl('Plinth | deck',C,(x,0,-.011),.866,.022,plinth,n=112,edge=.008)
    torus('Plinth | paint',C,(x,0,.001),.796,.0029,tone,n=112)
    for j in range(20):
        a=j*pi/10
        block('Plinth | interval',C,(x+.827*cos(a),.827*sin(a),.0009),(.025,.008,.0017),tone,rot=(0,0,a))
def studio(col):
    # Large neutral floor gives continuous backgrounds in the three-quarter and profile views.
    path=[(.0001,-.08),(7.2,-.08)]
    path.extend((7.2+2.8*sin(pi*i/64),2.72-2.8*cos(pi*i/64)) for i in range(1,33))
    path.append((10.,25.))
    profile('Studio | sweep',col,(0.,0.,0.),list(reversed(path)),cloth,n=120,cap=False)
    def cam(key,at,target,lens,ortho=0):
        d=DB.cameras.new(key);d.lens=lens;d.clip_start=.015;d.clip_end=160
        if ortho:d.type='ORTHO';d.ortho_scale=ortho
        o=make(key,d,col,at);point(o,target);return o
    S.camera=cam('01 | Arrival',(2.82,-5.86,2.21),(0,-.035,1.073),56.)
    cam('02 | Controls',(0.,-5.87,1.068),(0.,0.,1.068),50.,3.924)
    cam('03 | Claim',(-3.116,-4.485,1.163),(-.135,-.118,1.053),46.4)
    cam('04 | Support',(-5.186,-1.033,1.557),(-.04,.015,1.046),45.9)
    cam('05 | Swap',(1.051,-6.77,2.42),(SHIFT*.5,.036,1.035),54.85)
    world=DB.worlds.new('Soft box');S.world=world;world.use_nodes=True
    bg=world.node_tree.nodes['Background'];bg.inputs[0].default_value=lin('b7d2c4');bg.inputs[1].default_value=.836
    def box(at,aim,watts,color,sx,sy):
        name='Studio | softbox'
        d=DB.lights.new(name,'AREA');d.shape='RECTANGLE'
        d.size=sx;d.size_y=sy;d.energy=watts;d.color=lin(color)[:3]
        o=make(name,d,col,at);point(o,aim)
    box((-3.35,-4.35,5.44),(.11,0,1),605,'fff0da',3.95,3.43)
    box((4.22,-2.07,3.17),(.28,0,1),384,'d9ffff',3.214,2.68)
    box((1.8,2.62,4.036),(.39,0,1),728,'fff1cd',2.66,1.08)
    box((-.1,-.39,5.66),(.0,0,0),151,'f9ffff',2.56,2.055)
    S.cycles.max_bounces=6;S.cycles.diffuse_bounces=2;S.cycles.samples=32

