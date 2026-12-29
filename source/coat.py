"""Original rigid shell, limbs and two-group accordion sleeves, authored in bind space."""
from mechanism import *
from mathutils import Matrix
ivory=material('Porcelain / first light','f8e6bf',.29,.11,('coating','fcecc9',.056))
teal=material('Casing / juniper','19746a',.29,.3,('coating','1b7d72',.061))
emerald=material('Leaf / deep','4c9961',.37,.18)
lime=material('Leaf / young','b0d958',.34,.1)
bronze=material('Trim / apricot','f08733',.305,.25)
tangerine=material('Bag / tangerine','ec5e26',.42,.105,('weave','f56c2a',.097))
wine=material('Bag / brick','9b3626',.41,.14)
graphite=material('Joint / boot','173538',.41,.36)
rubber=material('Rubber / ink','12242b',.56,.055)
silver=material('Screw / nickel','b3cbc3',.26,.84)
screen=material('Visor / onyx','10272d',.25,.38)
mint=material('LED / cool','a5ffdd',.31,.1,glow=2.5)
hot=material('LED / hot','ffab61',.34,.24,glow=1.3)
ice=material('Badge / white','fff9e9',.35,.13)
blue=material('Swap / deep lake','234a75',.32,.29)
lilac=material('Swap / cloud','c5c8f2',.31,.185)
plum=material('Swap / ink','543770',.29,.32)
rose=material('Swap / fruit','ff6950',.34,.16)
jade=material('Joint / sleeve','468886',.37,.15,('weave','407975',.118))
def rigid(obj,r,key):
    # Local vertices were authored in the rig bind frame. Cancel bone-tail bind matrix.
    bone=r.data.bones[key]
    obj.parent=r;obj.parent_type='BONE';obj.parent_bone=key
    obj.matrix_parent_inverse=(bone.matrix_local@Matrix.Translation((0,bone.length,0))).inverted()
    obj.name=r.name[-1]+' / '+obj.name
    return obj
def sleeve(name,col,r,h,j,t,an,bn,radius):
    v=[];f=[];weights=[]
    a=(Vector(j)-Vector(h)).normalized();d=(Vector(t)-Vector(j)).normalized()
    normal=a.cross(d).normalized()
    # Rest rings on either side of the hinge, smoothstep blend between the two bones.
    n=24;steps=17
    for i in range(steps):
        u=i/(steps-1);w=u*u*(3-2*u)
        tangent=a.lerp(d,w).normalized();side=tangent.cross(normal).normalized()
        rr=radius*(1.045 if i%2==0 else .962)
        centre=Vector(j)+(a if i<8 else d)*((u-.5)*.206)
        for k in range(n):
            angle=2*pi*k/n
            v.append(centre+rr*(normal*cos(angle)+side*sin(angle)))
            weights.append(w)
            if i:
                z=(i-1)*n;f.append((z+k,z+(k+1)%n,z+n+(k+1)%n,z+n+k))
    ob=make(r.name[-1]+' / '+name,geo(name,v,f),col,mat=jade if r.name.endswith('A') else plum)
    ob.parent=r
    for p in ob.data.polygons:p.use_smooth=True
    ga,gb=ob.vertex_groups.new(name=an),ob.vertex_groups.new(name=bn)
    for k,w in enumerate(weights):
        if w<1:ga.add([k],1-w,'REPLACE')
        if w>0:gb.add([k],w,'REPLACE')
    m=ob.modifiers.new('Joint | deformation','ARMATURE');m.object=r;m.use_deform_preserve_volume=True
    s=ob.modifiers.new('Sleeve | thickness','SOLIDIFY');s.thickness=.0035;s.offset=-1.
    s=ob.modifiers.new('Sleeve | edge','BEVEL');s.width=.00132;s.segments=2
    return ob
def skin(r,C,alt=False):
    body=blue if alt else teal
    shell=lilac if alt else ivory
    accent=rose if alt else bronze
    bag=plum if alt else tangerine
    A=lambda q,k:rigid(q,r,k)
    head=lambda q:A(q,'DEF-Head')
    hull=lambda q:A(q,'DEF-Hull')
    def pin(key,at,rad=.012,rot=X):
        return A(cyl('Torx',C,at,rad,.011,silver,rot=rot,n=8,edge=.001),key)
    # A bevelled ceramic helmet, stepped seal and capsule-shaped LED eyes.
    head(block('Helmet',C,(0,.003,1.663),(.742,.542,.547),shell,.155))
    head(panel('Visor | trim',C,(0,-.227,1.652),.68,.154,.408,.172,body,edge=.025))
    head(panel('Visor | glass',C,(0,-.297,1.656),.623,.085,.358,.151,screen,edge=.026))
    for s in (-1,1):
        head(panel('Display | pupil',C,(s*.129,-.341,1.669),.059,.011,.129,.029,mint,edge=.004))
        head(panel('Display | cheek',C,(s*.189,-.341,1.603),.053,.011,.012,.005,hot,edge=.002))
        head(cyl('Audio | rim',C,(s*.373,.017,1.636),.119,.062,graphite,rot=Y,n=48,edge=.009))
        head(cyl('Audio | cover',C,(s*.394,.017,1.636),.104,.048,body,rot=Y,n=48,edge=.012))
        head(cyl('Audio | signal',C,(s*.419,.017,1.636),.064,.014,accent,rot=Y,edge=.004))
        head(cyl('Audio | light',C,(s*.429,.017,1.636),.037,.01,shell,rot=Y,edge=.003))
        for j in (-1,1):pin('DEF-Head',(s*.321,-.242,1.655+j*.052),.008)
    head(line('Display | smile',C,[(.044*i/6,-.344,1.607+.016*(i/6)**2) for i in range(-6,7)],.005,mint))
    head(panel('Helmet | tag',C,(0,-.244,1.871),.15,.038,.063,.021,accent,edge=.007))
    head(letters('Helmet | number',C,(0,-.265,1.872),'S  /  1 3' if alt else 'S  /  0 7',.031,graphite))
    for j in range(6):
        head(panel('Helmet | vent',C,((j-2.5)*.053,.275,1.678),.022,.011,.139,.01,graphite,edge=.003))
    head(cyl('Signal | collar',C,(0,.01,1.936),.084,.045,body,edge=.008))
    head(cyl('Signal | insert',C,(0,.01,1.963),.063,.017,accent,edge=.004))
    for s in (-1,1):
        delta=.061 if s==1 else 0
        tip=Vector((s*.254,.005,2.133+delta))
        a=Vector((s*.008,.01,1.962));end=a.lerp(tip,.29)
        head(rod('Signal | stem',C,a,end,.012,graphite))
        # Veins, curved blade and glowing terminal share the same head bone.
        vec=tip-end
        perp=Vector((-vec.z,0,vec.x)).normalized()
        xx=[];ff=[];vein=[]
        for i in range(15):
            u=i/14;h=sin(pi*u)
            axis=end.lerp(tip,u)+Vector((0,-.023*h,.024*h))
            vein.append(axis+Vector((0,-.012-.006*h,0)))
            for j in range(12):
                w=2*pi*j/12
                xx.append(axis+perp*(.002+.067*h**.68)*cos(w)+Vector((0,(.005+.016*h)*sin(w),0)))
                if i:
                    k=(i-1)*12;ff.append((k+j,k+(j+1)%12,k+12+(j+1)%12,k+12+j))
        ff.extend([tuple(reversed(range(12))),tuple(range(168,180))])
        leaf=make('Signal | blade',geo('Leaf',xx,ff),C,mat=(lime if s==1 else emerald))
        for p in leaf.data.polygons:p.use_smooth=True
        head(leaf);head(line('Signal | vein',C,vein,.0036,ivory))
        head(ball('Signal | terminal',C,tip,(.013,.013,.013),mint))
    # Same shoulder, neck and pelvis sockets in both versions.
    hull(cyl('Neck | swivel',C,(0,.118,1.337),.058,.26,graphite,edge=.013))
    hull(ball('Neck | pivot',C,(0,.14,1.452),(.081,.055,.083),graphite))
    hull(cyl('Neck | ring',C,(0,.118,1.327),.073,.037,silver,edge=.005))
    hull(cyl('Neck | scarf',C,(0,0,1.281),.215,.078,bag,edge=.032))
    hull(torus('Neck | piping',C,(0,0,1.291),.205,.012,accent))
    if alt:
        hull(profile('Hull | pod',C,(0,0,1.036),[(.163,-.207),(.231,-.174),(.254,-.075),(.266,.068),(.235,.172),(.19,.211)],body,n=56))
        hull(torus('Hull | stripe',C,(0,0,1.104),.259,.013,lilac))
        hull(panel('Hull | shield',C,(0,-.244,1.046),.328,.081,.232,.072,shell,edge=.018))
        face_y=-.286
    else:
        hull(block('Hull | case',C,(0,0,1.055),(.535,.405,.403),body,.107))
        hull(panel('Hull | bib',C,(0,-.194,1.034),.408,.063,.252,.067,shell,edge=.021))
        face_y=-.227
    hull(panel('Hull | notice',C,(0,face_y,1.055),.168,.021,.107,.014,bag,edge=.006))
    hull(line('Hull | mail',C,[(-.078,face_y-.014,1.095),(0,face_y-.014,1.043),(.078,face_y-.014,1.095)],.006,ice))
    for k in (-1,0,1):hull(cyl('Hull | cell',C,(k*.033,face_y-.002,.971),.008,.009,body,rot=X,n=12))
    hull(block('Hip | belt',C,(0,0,.836),(.433,.346,.156),graphite,.063))
    hull(block('Hip | buckle',C,(0,-.172,.848),(.164,.042,.082),accent,.016))
    # Independent swap shell. Rear pockets use the torso attachment datum.
    if alt:
        for side in (-1,1):
            hull(cyl('Bag | tube',C,(side*.13,.314,1.093),.109,.398,plum,edge=.013))
            for z in (.913,1.282):hull(cyl('Bag | cap',C,(side*.13,.314,z),.113,.042,rose,edge=.009))
        hull(block('Bag | spine',C,(0,.293,1.076),(.091,.22,.226),silver,.012))
    else:
        hull(block('Bag | courier',C,(0,.275,1.073),(.46,.241,.397),bag,.061))
        hull(block('Bag | flap',C,(0,.345,1.174),(.478,.155,.18),accent,.041))
        for s in (-1,1):
            hull(block('Bag | webbing',C,(s*.149,.418,1.084),(.042,.031,.259),wine,.007))
            hull(block('Bag | clasp',C,(s*.149,.44,1.067),(.058,.023,.053),silver,.009))
    for side,k in SIGNS.items():
        suff='.'+side
        for kind,up,lo,w in [('Arm','Upper','Fore',.057),('Leg','Thigh','Shin',.074)]:
            h,j,t,p=map(Vector,chain(kind,side))
            an='DEF-'+up+suff;bn='DEF-'+lo+suff
            hull(ball('Socket '+kind+suff,C,h,(w*1.275,w*1.275,w*1.275),graphite))
            sleeve('Bellows '+kind+suff,C,r,h,j,t,an,bn,w)
            for u,v,name,shellpart,tone in ((h,j,an,up,shell),(j,t,bn,lo,body)):
                direction=(v-u).normalized()
                core=rod(shellpart+' | piston'+suff,C,u,v,w*.74,silver)
                A(core,name)
                a=u.lerp(v,.215 if u==h else .306)
                c=u.lerp(v,.695 if u==h else .861)
                q=rod(shellpart+' | ceramic'+suff,C,a,c,w*1.248,tone);bevel(q,.016,4)
                A(q,name)
                edge=(a if u==h else c)
                A(rod('Cuff | trim'+suff,C,edge-.012*direction,edge+.012*direction,w*1.206,accent),name)
            A(ball('Hub '+kind+suff,C,j,(w*.847,)*3,graphite),bn)
            A(cyl('Hub | cap'+suff,C,j+Vector((k*w*.957,0,0)),w*.605,.024,graphite,rot=Y,edge=.005),bn)
            pin(bn,j+Vector((k*(w*.957+.016),0,0)),w*.302,Y)
        wrist=Vector(chain('Arm',side)[2]);hand='DEF-Hand'+suff
        A(ball('Wrist'+suff,C,wrist,(.053,)*3,graphite),hand)
        A(block('Palm'+suff,C,wrist+Vector((0,0,-.047)),(.211,.142,.104),shell,.032),hand)
        A(panel('Palm | rail'+suff,C,wrist+Vector((0,-.069,-.056)),.164,.019,.036,.014,body,edge=.003),hand)
        for letter,sg in [('A',-1),('B',1)]:
            finger='DEF-Pad'+letter+suff
            loc=wrist+Vector((sg*.0825,0,-.135))
            A(block('Pad'+letter+suff,C,loc,(.02,.072,.079),rubber,.004),finger)
            A(block('Finger'+letter+suff,C,loc+Vector((sg*.021,0,.01)),(.03,.087,.101),accent,.009),finger)
            pin(finger,loc+Vector((sg*.021,-.045,.035)),.008)
        foot='DEF-Foot'+suff;ankle=Vector(chain('Leg',side)[2])
        A(ball('Ankle'+suff,C,ankle,(.086,)*3,graphite),foot)
        A(block('Sole'+suff,C,ankle+Vector((0,-.066,-.133)),(.269,.407,.048),rubber,.019),foot)
        A(block('Shoe'+suff,C,ankle+Vector((0,-.07,-.056)),(.264,.39,.132),shell,.061),foot)
        A(block('Toe'+suff,C,ankle+Vector((0,-.221,-.072)),(.254,.113,.098),body,.043),foot)
        A(block('Pull loop'+suff,C,ankle+Vector((0,.104,-.008)),(.089,.037,.118),accent,.013),foot)
        for m in range(3):
            A(block('Tread'+suff,C,ankle+Vector((0,-.193+.071*m,-.133)),(.273,.038,.021),graphite,.005),foot)
    CTX.view_layer.update()

