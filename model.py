"""Run with Blender 4.5 bpy in an empty Python process. All design dimensions in mm.
Silver shell: All About Minolta Camera PDF pp.12,23. Control locations: Lordcolus rear photo.
Film path: TC-1 instructions PDF p.18. Transmission, fasteners, optical radii and flex
routing are illustrative reconstructions, not measured manufacturing data.
"""
import bpy, bmesh
from math import pi, sin, cos, radians, atan2, sqrt
from mathutils import Vector, geometry, Matrix
from pathlib import Path
from collections import defaultdict

out = Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.unit_settings.system='METRIC'
sc.unit_settings.scale_length=.001
sc.unit_settings.length_unit='MILLIMETERS'
bpy.context.preferences.filepaths.save_version=0
M={}
def finish(name,hexcode,metal,rough,alpha=1):
    m=bpy.data.materials.new(name)
    c=tuple((int(hexcode[i:i+2],16)/255)**2.2 for i in (0,2,4))+(alpha,)
    m.diffuse_color=c;m.metallic=metal;m.roughness=rough;m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF')
    for k,v in [('Base Color',c),('Metallic',metal),('Roughness',rough),('Alpha',alpha)]:
        bs.inputs[k].default_value=v
    if name in ('Titanium','Leather','Chrome'):
        noise=m.node_tree.nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value=190 if name=='Leather' else 1300
        noise.inputs['Detail'].default_value=3
        bump=m.node_tree.nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value=.36 if name=='Leather' else .115
        bump.inputs['Distance'].default_value=.066 if name=='Leather' else .009
        m.node_tree.links.new(noise.outputs['Fac'],bump.inputs['Height'])
        m.node_tree.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
    M[name]=m
    return m
ti=finish('Titanium','c2b8b0',.87,.365)
chrome=finish('Chrome','e3ded7',.97,.205)
steel=finish('Steel','777574',.85,.29)
ink=finish('Ink','16161d',.1,.52)
dark=finish('Graphite','303038',.72,.36)
blk=finish('Black','0d0d10',.16,.53)
rubber=finish('Leather','212027',.02,.72)
brass=finish('Brass','c8964a',.92,.26)
copper=finish('Flex','99441b',.51,.36)
foil=finish('Trace','ec9044',.74,.32)
red=finish('Red','dd221a',.25,.27)
jade=finish('Green','0f675a',.26,.31)
ivory=finish('Ivory','dddcd5',.15,.3)
glass=finish('Window','364455',.55,.105,.23)
blue=finish('Coating','282933',.49,.086)
lensmat=finish('LensGlass','333560',.28,.09,.23)
lcd=finish('LCD','939e95',.18,.39)
bulb=finish('Bulb','fafbff',.25,.25)
lamp=finish('Lamp','60180d',.32,.18)
def xyz(v):
    return Vector((v[0],-v[2],v[1]))
centers={None:Vector((0,0,0))}
def node(name,parent=None,p=(0,0,0),ctrl=None,offset=None,title=None):
    ob=bpy.data.objects.new(name,None)
    sc.collection.objects.link(ob);ob.parent=parent
    centers[ob]=xyz(p);ob.location=centers[ob]-centers[parent]
    ob.empty_display_size=.65
    if ctrl:ob['control']=ctrl
    if title:ob['title']=title;ob['explode']=offset
    return ob
root=node('TC1')
def part(name,title,x,y,z):
    o=node(name,root,offset=[float(x),float(y),float(z)],title=title)
    if name in {'SelectorRing','Mask','Lens','Spacer','StopCam','Aperture','Leaf','RearCell','LensMount'} or name.startswith('Element'):
        o['lensStation']=float(z)
    return o
def make(g,m,pts,faces,b=0,name=None):
    me=bpy.data.meshes.new(name or m.name)
    me.from_pydata([xyz(v)-centers[g] for v in pts],[],faces)
    me.materials.append(m)
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    if b:
        # Dissolve coplanar triangle fans so the bevel can reach its intended width.
        bmesh.ops.dissolve_limit(bm,angle_limit=.0001,verts=list(bm.verts),edges=list(bm.edges))
    bm.normal_update()
    for e in bm.edges:
        e.smooth=e.is_manifold and e.calc_face_angle()<.81
    for f in bm.faces:f.smooth=True
    bm.to_mesh(me);bm.free()
    ob=bpy.data.objects.new(name or m.name+' detail',me)
    sc.collection.objects.link(ob);ob.parent=g
    if b:
        bevel=ob.modifiers.new('Machined edge','BEVEL')
        bevel.width=b;bevel.segments=5;bevel.limit_method='ANGLE';bevel.angle_limit=.55
        bevel.harden_normals=True;bevel.use_clamp_overlap=True
        w=ob.modifiers.new('Flat face normals','WEIGHTED_NORMAL');w.keep_sharp=True;w.weight=75
    return ob
tau=2*pi
def arc(x,y,r,a,b,n):
    return [(x+r*cos(a+(b-a)*i/n),y+r*sin(a+(b-a)*i/n)) for i in range(n+1)]
def circle(x,y,r,n=64):return arc(x,y,r,0,tau,n)[:-1]
def rect(x,y,w,h,r=0,n=7):
    if not r:return [(x+i*w/2,y+j*h/2) for i,j in [(1,1),(-1,1),(-1,-1),(1,-1)]]
    r=min(r,w*.499,h*.499)
    return sum([arc(x+i*(w/2-r),y+j*(h/2-r),r,a*pi/2,(a+1)*pi/2,n) for a,(i,j) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)])],[])
def orient(p,axis):
    x,y,z=p
    return (x,z,-y) if axis=='Y' else (z,y,-x) if axis=='X' else p
def plate(g,m,outline,z,d,b=0,holes=(),axis='Z',name=None):
    loops=[outline]+list(holes)
    for i,l in enumerate(loops):
        area=sum(a[0]*c[1]-a[1]*c[0] for a,c in zip(l,l[1:]+l[:1]))
        if (area<0)==(i==0):loops[i]=l[::-1]
    if holes and b and m!=brass:
        # Parallel contours avoid bevels crossing triangulation bridges between bores.
        pts=[];fs=[];n=sum(map(len,loops))
        offsets=[]
        for l in loops:
            directions=[]
            for i,a in enumerate(l):
                v=Vector(a)-Vector(l[i-1]);v.normalize()
                w=Vector(l[(i+1)%len(l)])-Vector(a);w.normalize()
                directions.append(Vector((-v.y-w.y,v.x+w.x))/max(.3,1+v.dot(w)))
            offsets.append(directions)
        segments=4 if b>.12 else 2
        rows=[(b*(1-cos(k*pi/(2*segments))),d/2-b+b*sin(k*pi/(2*segments))) for k in range(segments+1)]
        rows=[(u,-v) for u,v in rows[::-1]]+rows
        for step,(inset,height) in enumerate(rows):
            shape=[[Vector((x+inset*t.x,y+inset*t.y,0)) for (x,y),t in zip(l,dirs)] for l,dirs in zip(loops,offsets)]
            pts.extend(orient((p.x,p.y,z+height),axis) for loop in shape for p in loop)
            j=step*n
            if step==0 or step==len(rows)-1:
                for tri in geometry.tessellate_polygon(shape):
                    fs.append(tuple(j+i for i in tri))
            if step:
                for l in loops:
                    for i in range(len(l)):
                        a=j+i;c=j+(i+1)%len(l)
                        fs.append((a-n,c-n,c,a))
                    j+=len(l)
        ob=make(g,m,pts,fs,0,name)
        # Keep broad titanium flats level between their rounded edges.
        ob.modifiers.new('Face area normals','WEIGHTED_NORMAL').keep_sharp=True
        return ob
    face=geometry.tessellate_polygon([[Vector((x,y,0)) for x,y in l] for l in loops])
    pts=[orient((x,y,t),axis) for t in (z-d/2,z+d/2) for l in loops for x,y in l]
    n=len(pts)//2
    fs=[tuple(reversed(f)) for f in face]+[tuple(i+n for i in f) for f in face]
    j=0
    for l in loops:
        for i in range(len(l)):
            a=j+i;c=j+(i+1)%len(l)
            fs.append((a,c,c+n,a+n))
        j+=len(l)
    return make(g,m,pts,fs,b,name)
def box(g,m,x,y,z,w,h,d,b=0,name=None):
    return plate(g,m,rect(x,y,w,h),z,d,b,name=name)
def disk(g,m,x,y,z,r,d,axis='Z',b=0,n=40,name=None):
    a,c,t=(x,-z,y) if axis=='Y' else (-z,y,x) if axis=='X' else (x,y,z)
    return plate(g,m,circle(a,c,r,n),t,d,b,axis=axis,name=name)
def lathe(g,m,x,y,z,profile,n=88,axis='Z',name=None):
    pts=[];faces=[];rows=[]
    for r,h in profile:
        row=[]
        for i in range(n if r else 1):
            u,v,t=orient((r*cos(i*tau/n),r*sin(i*tau/n),h),axis)
            row.append(len(pts));pts.append((x+u,y+v,z+t))
        rows.append(row)
    for a,c in zip(rows,rows[1:]+rows[:1]):
        if len(a)+len(c)==2:continue
        for i in range(n):
            f=[a[i%len(a)],a[(i+1)%len(a)],c[(i+1)%len(c)],c[i%len(c)]]
            faces.append(tuple(dict.fromkeys(f)))
    return make(g,m,pts,faces,0,name)
def ring(g,m,x,y,z,r,ri,d,axis='Z',n=72):
    b=min(d*.26,(r-ri)*.26,.095);h=d/2
    return lathe(g,m,x,y,z,[(ri,-h),(r,-h),(r,h-b),(r-b,h),(ri+b,h),(ri,h-b)],n,axis)
def wire(g,m,path,r):
    points=[Vector(a) for a in path];pts=[];faces=[]
    up=Vector((0,0,1))
    for i,p in enumerate(points):
        t=(points[min(i+1,len(points)-1)]-points[max(0,i-1)]).normalized()
        if abs(t.dot(up))>.99:up=Vector((0,1,0))
        u=t.cross(up).normalized();up=u.cross(t).normalized()
        for j in range(8):
            pts.append(p+r*(cos(j*pi/4)*u+sin(j*pi/4)*up))
            if i:
                a=i*8+j;b=i*8+(j+1)%8;faces.append((a-8,b-8,b,a))
    faces.extend([tuple(range(8)),tuple(range(len(pts)-8,len(pts)))])
    make(g,m,pts,faces)
def screw(g,x,y,z,axis='Z',sign=1,r=.84):
    disk(g,dark,x,y,z,r,.09,axis,n=24)
    def point(a,b,c):
        i,j,k=orient((a,b,c*sign),axis);return x+i,y+j,z+k
    disk(g,steel,*point(0,0,.056),r*.83,.11,axis,.025,24)
    for a in [.45,2.02]:
        wire(g,blk,[point(t*cos(a),t*sin(a),.115) for t in (-r*.57,r*.57)],r*.1)
def text(g,s,x,y,z,w,h,m=ink,side='Z',angle=0):
    c=bpy.data.curves.new(s,'FONT');c.body=s;c.align_x='CENTER';c.align_y='CENTER'
    c.resolution_u=4;c.space_character=1.07;c.extrude=.002
    o=bpy.data.objects.new('Print '+s,c);sc.collection.objects.link(o);o.parent=g
    o.location=xyz((x,y,z))-centers[g];c.materials.append(m)
    o.rotation_euler=({'Z':Matrix.Rotation(pi/2,3,'X'),'B':Matrix.Rotation(pi,3,'Z')@Matrix.Rotation(pi/2,3,'X'),'Y':Matrix.Identity(3),'D':Matrix.Rotation(pi,3,'X')}[side]@Matrix.Rotation(angle,3,'Z')).to_euler()
    o['width_mm']=w;o['height_mm']=h
    return o
# Formed sheet panels. The rear seam rises under the selector and drops at the battery bay.
top=part('Crown','钛金属顶盖',0,54,0)
base=part('Base','钛金属底板与三脚架螺孔',0,-52,0)
front=part('Fascia','钛金属前壳',0,-48,76)
core=part('Chassis','胶片通道与机架',0,0,0)
backpart=part('Rear','后盖、遮光槽与弹片',0,0,-152)
# The film door wraps around the end. The hinge is on the side, forward of the rear plane.
pivot=(-48.54,0,6.52)
back=node('Hinge',backpart,pivot,'door')
def rearPiece(name,title,dx,dy,dz):
    return node(name+'Pivot',part(name,title,dx,dy,dz),pivot,'door')
capBack=rearPiece('CornerCap','后盖转角压盖',-12,15,-146)
topline=[(-45.12,17.55),(1,17.55),(2,17.78),(3.5,19.27),(4.4,19.7),(18,19.7),(19.1,20.1),(31.2,26.7),(32.05,27.41),(32.54,28.12),(45.25,28.12)]
bottomline=[(-45.12,-21.7),(-24,-21.7),(-22,-22.15),(-20,-23.12),(-1,-23.12),(1,-23.52),(5,-25.6),(7,-26.08),(45.25,-26.08)]
# Rear photo is viewed from -Z.
def flip(line):return [(-x,y) for x,y in line]
plate(back,ti,flip(topline+bottomline[::-1]),-13.49,1.07,.135,[rect(-38.25,-.9,5.45,18.65,2.5)],name='Stamped back')
# Stop the rear crown wall at the shoulder. Nothing spans the open cartridge bay.
rearEdge=[(-x,y+.24) for x,y in topline[:-2]]+[(-32.21,28.1)]
plate(top,ti,rearEdge+[(46,28.12)],-13.48,1.05,.115)
plate(top,blk,[(x,y-.23) for x,y in rearEdge]+[(46,28.05)],-12.65,.57,.045)
plate(base,ti,[(-x,y-.21) for x,y in bottomline]+[(-45.25,-27.82),(46,-27.82)],-13.48,1.05,.091)
plate(base,blk,flip(bottomline)+[(-45.25,-27.82),(46,-27.82)],-12.86,.23,.058)
# Rolled satin edges. Match the vertical return tangentially to the crown and sole.
# On the front edge the stamping drops into the thumb lever recess.
def perimeter(t):
    contour=rect(0,0,99-2*t,28.05-2*t,4.25-t,18)
    # Rect starts at the rear right. Keep a major interval on the front straight.
    return contour[:57]+[(u,-14.025+t) for u in [-28,-26.7,-25.2,-7.57,-6.07,-4.77]]+contour[57:]
def roll(g,sign):
    vertices=[];faces=[];corner=[]
    rows=[(0,0),(.041,.16),(.138,.32),(.31,.49),(1.09,1.17),(1.28,1.28),(1.51,1.35),(1.76,1.38)]
    if sign<0:rows=[(1.68*(1-cos(i*pi/20)),1.68*sin(i*pi/20)) for i in range(11)]
    for j,(t,h) in enumerate(rows):
        contour=perimeter(t)
        if sign>0:
            contour.insert(38,(-49.5+t,-.08))
            contour.insert(19,(-32.4,14.025-t))
        n=len(contour)
        for i,(u,v) in enumerate(contour):
            dip=0
            if sign>0 and 59<=i<65:
                # Stamped recess ends in a flat 45-degree bed, with sloping end walls.
                f=[0,.46,1,1,.46,0][i-59]
                dip=f*(28.12+h-(26.65+2.85*j/(len(rows)-1)))
                v+=f*(2.85*j/(len(rows)-1)-t)
            vertices.append((u,sign*((28.12 if sign>0 else 27.82)+h-dip),-v))
            if j:
                a=j*n+i;b=j*n+(i+1)%n
                (corner if sign>0 and 19<=i<39 else faces).append((a-n,b-n,b,a))
    if corner:
        ids=sorted({i for face in corner for i in face})
        remap={i:k for k,i in enumerate(ids)}
        capVertices=[]
        for i in ids:
            u,h,w=vertices[i]
            if i%n==19:u-=.21
            if i%n==39:w-=.19
            capVertices.append((u,h,w))
        make(capBack,ti,capVertices,[tuple(remap[i] for i in face) for face in corner],name='Rolled hinge shoulder')
        used=sorted({i for face in faces for i in face})
        mapping={i:k for k,i in enumerate(used)}
        vertices=[vertices[i] for i in used]
        faces=[tuple(mapping[i] for i in face) for face in faces]
    make(g,ti,vertices,faces,name='Drawn shoulder' if sign>0 else 'Rolled base')
roll(top,1);roll(base,-1)
outline=perimeter(1.76)
for i,f in enumerate([0,.46,1,1,.46,0],57):
    outline[i]=(outline[i][0],outline[i][1]+1.09*f)
notch=[(-3.43,12.265),(-3.43,5.35)]+arc(-14,5.35,10.57,0,-pi,72)[1:]+[(-24.57,12.265)]
# Rounded shutter shelf and its complementary return on the moving shell.
curve=[(-32.4,12.265)]+[(-32.4-15.34*cos(a),-.08+11.61*sin(a)) for a in [pi/2-i*pi/96 for i in range(49)]]
topshape=outline[:19]+notch+curve+outline[38:]
cornerShape=outline[19:38]+[(u-.21,v+.19) for u,v in curve[::-1]]
# Recessed black seal follows the crown bend from the back lip to the end wall.
plate(capBack,blk,[(u-.025,v+.022) for u,v in curve[1:]]+[(u-.208,v+.189) for u,v in curve[1:][::-1]],29.261,.386,.016,axis='Y',name='Crescent gasket')
wire(capBack,blk,[(-32.505,28.13,-13.945),(-32.505,28.57,-13.67),(-32.505,29.26,-12.91),(-32.505,29.397,-12.58),(-32.505,29.397,-11.63)],.095)
wire(capBack,blk,[(-47.84,29.39,-.015),(-48.34,29.21,-.014),(-49.14,28.58,-.014),(-49.4,28.12,-.015)],.084)
plate(capBack,ti,cornerShape,29.108,.774,.087,axis='Y',name='Moving corner of back')
# A second thin return on the lid slips into a relief below the shutter shelf.
tongue=[(-47.63,.48),(-46.85,.51),(-41.53,1.63),(-40.79,1.95),(-34.15,7.64),(-33.74,8.2),(-32.94,11.58)]
plate(capBack,ti,tongue+[(u-.49,v+.64) for u,v in curve[3:-2]],28.28,.412,.087,axis='Y',name='Nested shutter-side dust lip')
plate(capBack,blk,cornerShape,28.605,.222,.061,axis='Y')
plate(capBack,blk,[(u-.55,v+.76) for u,v in curve[3:-2]]+[(u-1.05,v+1.21) for u,v in curve[3:-2][::-1]],27.47,1.19,.064,axis='Y')
plate(capBack,blk,[(-46.47,11.42),(-35.91,11.42),(-35.91,12.82),(-46.27,12.82)],27.28,1.94,.14,axis='Y')
# The cut edge has a short downturned titanium lip and a recessed black seal.
plate(top,ti,curve+[(u+.69,v-.59) for u,v in curve[::-1]],28.703,.182,.054,axis='Y')
plate(top,blk,[(u+.15,min(11.65,v-.14)) for u,v in curve[1:-7]]+[(u+1.2,v-1.1) for u,v in curve[1:-7][::-1]],27.237,1.382,.093,axis='Y')
# Recess the inner baffle beyond the sweep of the moving shoulder.
box(top,blk,-35.42,27.68,.24,21.89,2.13,.38,.074)
plate(top,ti,topshape,29.132,.736,.033,[rect(36.38,1,13.37,16.6,1.07)],'Y','Crown with dial well')
plate(top,ti,rect(-14,7.4,21.4,10.08,.51),28.53,.45,.09,axis='Y')
box(top,steel,-14,28.18,-13.21,20.85,.57,.92,.17)
disk(top,ti,-14,28.67,-5.35,10.56,.27,'Y',.08,88)
# Interior wall below the shutter recess, with the rear quarter open.
plate(core,blk,[(u+.64,v-.63) for u,v in curve[1:]]+[(u+1.49,v-1.53) for u,v in curve[1:][::-1]],26.022,1.089,.095,axis='Y')
plate(core,blk,arc(-33.04,0,11.79,-pi,0,64)+arc(-33.04,0,11.13,0,-pi,64),19.32,12.37,.088,axis='Y')
# The upper saddle follows the stepped crown edge and closes the gap above the well.
roof=arc(-33.04,0,11.51,pi,2*pi,64)+[(-21.53,8.82),(-26.45,10.58),(-32.07,10.58)]+[(u+.94,v-1.01) for u,v in curve[2:-3]]+[(-46.66,.05)]
plate(core,finish('PocketCeiling','09090c',.02,.82),roof,25.56,.83,.106,axis='Y',name='Cartridge chamber roof')
plate(core,rubber,[(u+1.11,v-1.22) for u,v in curve[3:-5]]+[(u+1.92,v-2.12) for u,v in curve[3:-5][::-1]],25.18,.64,.109,axis='Y',name='Curved felt seal')
# Viewed from below, the local plate coordinate is -Z.
batteryCutout=arc(-22.26,-10.09,.89,pi,1.5*pi,9)+arc(14.91,-10.09,.89,-pi/2,0,9)
batteryCutout+=arc(8.2,-1.59,8.83,-.535,.535,28)+arc(14.92,6.79,.88,0,pi/2,9)
batteryCutout+=[(6.96,7.67),(6.96,9.41),(-10.34,9.41),(-10.34,7.67),(-21.11,7.67)]+arc(-23.15,7.67,2.04,0,-pi/2,10)
plate(base,ti,perimeter(1.68),-29.11,.78,.031,[batteryCutout,circle(-35.5,1.86,3.74),circle(-16.79,10.79,1.08,36)],'Y')
# Wraps terminate at the back-door and fascia. Adjacent panels share the same bend radius.
# Only the front portion of the left wall stays on the body.
frontBend=arc(45.25,-9.77,4.25,-pi/2,0,18)
rearBend=arc(45.25,9.77,4.25,0,pi/2,18)
frontInside=arc(45.25,-9.77,3.13,0,-pi/2,18)
rearInside=arc(45.25,9.77,3.13,pi/2,0,18)
sideWall=frontBend+rearBend+rearInside+frontInside
shortWall=frontBend+frontInside
# Side opening coordinates are (-Z, Y). The long joint is the end of the moving door.
slotU,slotV=2.73,-16.31
slot=rect(slotU,slotV,5.18,6.99,1.12,12)
for side in [-1,1]:
    for y,h,g in [(21.515,13.21,top),(-4.99,39.4,core),(-26.33,2.98,base)]:
        if side>0 and g!=base:
            # Continue the rolled front edge into a pierced, flat titanium side.
            plate(g,ti,shortWall,y,h,axis='Y')
            plate(g,ti,rect(-1.285,y,16.97,h),48.94,1.12,holes=[slot] if g==core else [],axis='X',name='Pierced release side' if g==core else 'Shutter end of crown')
            continue
        profile=shortWall if side<0 and g!=base else sideWall
        plate(g,ti,[(side*a,b) for a,b in profile],y,h,.092,axis='Y',name='Rolled side return')
    for yy in [14.85,-24.76]:
        profile=shortWall
        if side>0:profile=frontBend+[(49.5,7.2),(48.38,7.2)]+frontInside
        plate(core,blk,[(side*a*.998,b*.995) for a,b in profile],yy,.15,axis='Y')
# Return around the latch end. The narrow strip between the two shells is black felt.
endFold=[(49.5,7.57)]+rearBend+rearInside+[(48.38,7.57)]
plate(back,ti,endFold,-2.075,39.25,.081,axis='Y',name='Latch end of back')
plate(top,ti,endFold,22.95,10.34,.083,axis='Y')
plate(base,ti,endFold,-23.33,2.72,.085,axis='Y')
box(core,blk,48.66,-4.98,-7.36,.74,39.39,.37,.042)
box(top,blk,48.66,21.515,-7.36,.74,13.21,.37,.042)
for v in (-21.84,17.66):
    plate(core,blk,[(u-.17,t-.14) for u,t in endFold],v,.19,.034,axis='Y')
wrap=rearBend+rearInside
plate(back,ti,[(-a,b) for a,b in wrap],1.75,52.73,.084,axis='Y',name='Continuous wrap from back to side')
# Side photograph: the joint jogs forward twice before reaching the long side hinge.
steps=[(.08,28.12),(.25,26.31),(.44,26.03),(3.53,25.54),(3.84,25.28),(3.84,15.03),(4.13,14.73),(6.34,14.73),(6.52,14.53),(6.52,-22.33),(4.87,-22.33),(4.54,-22.63),(4.54,-24.62)]
# Offset the jogs normal to each edge to maintain the gap on horizontal runs.
steps2=[Vector((-z,h)) for z,h in steps]
movingEdge=[];fixedEdge=[]
for i,a in enumerate(steps2):
    u=(a-steps2[i-1]).normalized() if i else Vector((0,-1))
    v=(steps2[i+1]-a).normalized() if i+1<len(steps2) else Vector((0,-1))
    d=.163*Vector((-u.y-v.y,u.x+v.x))/(1+u.dot(v))
    movingEdge.append(tuple(a+d))
    fixedEdge.append(tuple(a-d))
# Leave the hinge knuckles exposed between the two folds of the side wall.
movingEdge[8:10]=[(-5.43,14.41),(-5.43,-22.14)]
fixedEdge[8:10]=[(-7.61,14.6),(-7.61,-22.43)]
plate(core,blk,movingEdge[:8]+fixedEdge[:8][::-1],-49.313,.27,.028,axis='X',name='Side light seal')
plate(back,ti,[(9.77,28.12)]+movingEdge+[(9.77,-24.62)],-48.95,1.1,.075,axis='X',name='Stepped hinge-side door skin')
plate(top,ti,[(-9.77,28.12)]+fixedEdge[:6]+[(-9.77,15.03)],-48.95,1.1,.069,axis='X',name='Stepped crown return')
plate(core,ti,[(-9.77,14.8),(-4.27,14.8)]+fixedEdge[7:]+[(-9.77,-24.62)],-48.95,1.1,.062,axis='X')
lining=finish('DoorLining','17171d',.14,.54)
# Continuous matte inner skin runs all the way to the hinge, including both steps.
inside=[(9.79,27.61),(.31,27.61),(.04,26.22),(-.26,25.93),(-3.36,25.42),(-3.58,25.13),(-3.58,14.88),(-3.84,14.48),(-5.34,14.41),(-5.34,-22.08),(-4.28,-22.34),(-4.28,-24.23),(9.79,-24.23)]
plate(back,lining,inside,-47.904,.947,.082,axis='X',name='One-piece inner hinge flange')
plate(back,lining,arc(-45.25,9.77,3.13,pi,pi/2,28)+arc(-45.25,9.77,2.18,pi/2,pi,28),1.69,51.91,.061,axis='Y')
plate(core,blk,[(-9.77,14.53),(-7.64,14.53),(-7.64,-22.55),(-9.77,-22.55)],-47.68,1.39,.086,axis='X')
plate(base,ti,rect(0,-26.33,90.51,2.98,.035),13.505,1.04,.022)
plate(front,ti,rect(0,-4.95,90.51,39.4,.065),13.505,1.04,.049,[rect(2.4,-.03,30.5,21.63,2.84)],name='Lens port')
for y in [14.85,-24.695]:box(core,blk,0,y,13.45,90.5,.146,1.05)
grip=part('Grip','压纹防滑蒙皮',-10,-53,93)
plate(grip,rubber,rect(-33.83,-4.99,22.94,39.41,.37),14.27,.65,.19)
plate(grip,rubber,arc(-45.25,-9.77,4.83,-pi*.5,-pi*.81,12)+arc(-45.25,-9.77,4.19,-pi*.81,-pi*.5,12),-5,39.4,.09,axis='Y')
# The TC-1 logotype has a wide open C, a stub serif and a rounded crossbar.
plate(front,ink,rect(26.71,-16.92,4.96,.54,.21),14.046,.032)
plate(front,ink,rect(26.7,-18.19,.86,2.82,.18),14.046,.032)
plate(front,ink,arc(31.74,-18.12,1.51,pi/2,1.5*pi,24)+[(34.52,-19.63),(34.52,-19.14)]+arc(31.9,-18.12,1.02,1.5*pi,pi/2,24)+[(34.52,-17.1),(34.52,-16.61)],14.046,.032)
plate(front,ink,rect(37.1,-18.03,1.84,.46,.2),14.046,.032)
plate(front,ink,[(39.44,-16.61),(41.03,-16.61),(41.03,-19.63),(40.12,-19.63),(40.12,-17.1),(39.44,-17.1)],14.046,.032)
text(front,'MINOLTA G-ROKKOR',2.66,-13.96,14.048,24.85,1.68)
text(front,'28mm 1:3.5',2.66,-16.04,14.048,13.96,1.68)
windows=[(-14.79,21.7,14.14,8.03,.63),(2.68,23.56,17.72,8.14,1.76),(34.45,23.16,21.89,9.62,.84)]
plate(top,ti,[(-45.25,14.91),(45.25,14.91),(45.25,28.12),(-4.77,28.12),(-6.07,27.444),(-7.57,26.65),(-25.2,26.65),(-26.7,27.444),(-28,28.12),(-45.25,28.12)],13.505,1.04,.048,[rect(*a) for a in windows]+[circle(17.99,21.43,3.58)],name='Rangefinder and flash apertures')
text(top,'MIN',-40.15,21.65,14.05,9.36,3.69)
text(top,'LTA',-27.0,21.65,14.05,7.83,3.72)
for i in range(-2,3):
    y=i*.628
    low=-1.945 if i==-2 else y-.212;high=1.945 if i==2 else y+.212
    a=arc(-33.15,21.65,1.946,atan2(low,sqrt(1.946**2-low**2)),atan2(high,sqrt(1.946**2-high**2)),7)
    plate(top,ink,a+[(-66.3-u,v) for u,v in a[::-1]],14.065,.038)
smoke=finish('FinderGlass','28212a',.08,.067,.104)
rimcoat=finish('OpticalRim','141319',.46,.18)
def eye(g,x,y,z,r):
    # Concave seat, retaining land and curved objective, each with a different reflection.
    lathe(g,rimcoat,x,y,z,[(r,-.73),(r,.024),(.949*r,.093),(.898*r,.077),(.84*r,-.17),(.79*r,-.34),(.79*r,-.73)],72)
    ring(g,blk,x,y,z-.22,.83*r,.71*r,.18,n=68)
    lathe(g,blue,x,y,z,[(0,-.61),(.8*r,-.58)]+[(.79*r*cos(t*pi/32),-.29+.63*sin(t*pi/32)) for t in range(16)]+[(0,.34)],72)
    disk(g,blk,x,y,z-.68,r,.1)
fl=node('Strobe',part('Diffuser','闪光灯菲涅耳扩散窗',16,36,67),ctrl='flash')
afglass=part('AFGlass','测距保护窗',-19,36,67)
afCenters=(-17.96,-12.69)
vfglass=part('VFGlass','取景和测光保护窗',-5,36,67)

for j,(x,y,w,h,r) in enumerate(windows):
    g=[afglass,vfglass,fl][j]
    if j:plate(g,blk,rect(x,y,w+.11,h+.11,r),12.19,.63,.15)
    plate(g,rimcoat,rect(x,y,w-.06,h-.06,r),13.2,1.36,.056,[rect(x,y,w-.41,h-.41,r*.85)])
    plate(g,smoke if j<2 else glass,rect(x,y,w-.36,h-.36,r*.81),13.854,.192,.058)
    if j==0:
        mask=part('AFMask','测距双孔遮光座',-21,26,36)
        seat=finish('AFCarrier','414046',.53,.31)
        condenser=finish('Condenser','454459',.23,.083,.67)
        plate(mask,blk,rect(x,y,w-.46,h-.46,.41),12.01,.36,.056,[rect(-15.28,21.55,10.97,6,.27)])
        plate(mask,seat,rect(-15.28,21.55,10.89,5.91,.2),12.04,.39,.04,[rect(u,21.55,3.14,4.08,.123) for u in afCenters],name='Twin rectangular stops')
        box(mask,rimcoat,-9.59,y,12.09,.43,6.2,.37,.055)
        box(mask,steel,-8.81,y,12.1,.56,6.35,.38,.055)
        for k in range(3):
            box(mask,dark,-15.25,18.13+k*.143,12.222,10.57,.073,.075,.021)
        # Each cropped convex surface has curvature along both axes and a flat rear face.
        for i,u in enumerate(afCenters):
            group=part('AFCondenser'+str(i),('左','右')[i]+'测距凸透镜',-22+i*3,31,52)
            nx,ny=24,32
            pts=[];faces=[]
            for row in range(ny+1):
                for col in range(nx+1):
                    X=2*col/nx-1;Y=2*row/ny-1
                    pts.append((u+1.48*X,21.55+1.96*Y,13.54-.39*X**2-.47*Y**2))
                    if row<ny and col<nx:
                        a=row*(nx+1)+col
                        faces.append((a,a+1,a+nx+2,a+nx+1))
            edge=list(range(nx))+[k*(nx+1)+nx for k in range(ny)]+[ny*(nx+1)+k for k in range(nx,0,-1)]+[k*(nx+1) for k in range(ny,0,-1)]
            rearStart=len(pts)
            for k,a in enumerate(edge):
                pts.append((*pts[a][:2],12.36))
                nxt=(k+1)%len(edge)
                faces.append((a,edge[nxt],rearStart+nxt,rearStart+k))
            faces.append(tuple(reversed(range(rearStart,len(pts)))))
            make(group,condenser,pts,faces,.022,'Plano-convex AF element')
    if j==1:
        plate(g,rimcoat,rect(-1.84,y,7.74,7.27,1.38),12.73,.83,.22,[circle(-1.95,y-.15,3.07,72)])
        plate(g,dark,rect(-1.84,y,7.39,7.01,1.28),13.19,.16,.053,[circle(-1.95,y-.15,3.12,72)])
        eye(g,-1.95,y-.15,13.314,3.12)
        ring(g,dark,7.66,y,12.99,2.51,1.59,.71,n=72)
        eye(g,7.66,y,13.227,1.71)
g=part('LampBezel','辅助灯凸透镜与压圈',4,36,67)
ring(g,steel,17.99,21.43,13.49,3.51,3.31,.94)
eye(g,17.99,21.43,13.39,3.29)
nodeLamp=node('Indicator',g,ctrl='lamp')
disk(nodeLamp,lamp,17.99,21.43,13.782,1.01,.067)
lathe(nodeLamp,smoke,17.99,21.43,13.6,[(0,.82),(1,.74),(2,.49),(2.59,.19),(2.91,-.17),(2.9,-.3),(0,-.28)],56)
plate(fl,chrome,rect(35.94,23.2,17.45,8.17,.82),12.69,.31,.13)
plate(fl,bulb,rect(36.02,23.18,16.4,7.31,.71),13,.21,.09)
disk(fl,bulb,36,23.17,13.31,.4,15.77,'X',n=32)
for i in range(8):box(fl,chrome,23.99+.4*i,23.16,13.24,.18,8.38,.37,.052)
for i in range(13):box(fl,steel,25.29,19.06+i*.69,13.48,2.91,.13,.13)
for i in range(17):box(fl,glass,36.02,19.95+i*.408,13.2,16.19,.101,.16,.028)
for side in [-1,1]:
    box(fl,steel,35.91,23.16+side*3.69,13.37,16.91,.43,.38,.11)
    box(fl,chrome,35.91+side*8.24,23.16,13.32,.54,7.67,.36,.12)
# Top controls and knurling
dialpart=part('DialAssembly','功能拨盘与锁销',0,77,0)
dial=node('Dial',dialpart,(-14,0,-5.35),'dial')
release=node('Release',dial,ctrl='release')
disk(dial,dark,-14,28.92,-5.35,10.4,.73,'Y',.13,88)
disk(dial,steel,-14,29.87,-5.35,9.94,1.84,'Y',.17,96)
disk(dial,ti,-14,30.66,-5.35,9.83,.62,'Y',.15,96)
for j in range(36):
    a=j*tau/36
    plate(dial,chrome,arc(-14,5.35,10.21,a-.049,a+.049,3)+arc(-14,5.35,9.76,a+.049,a-.049,3),30.02,1.7,.079,axis='Y')
# Looking down from behind the camera, the red-eye symbol is at the index.
for i,label in enumerate(['HOLD','flash','eye','timer','ISO','AF/M','comp']):
    a=tau*(i-2)/7
    r=[6.13,7.32,7.09,7.24,6.87,6.47,7.03][i]
    x,z=-14+r*cos(a),-5.35+r*sin(a)
    def mark(u,v):
        return (x-u*cos(a)-v*sin(a),-z+u*sin(a)-v*cos(a))
    def stroke(coords,thickness=.105):
        wire(dial,ink,[(u,30.994,-v) for u,v in (mark(*pt) for pt in coords)],thickness)
    if label=='flash':
        plate(dial,ink,[mark(u,v) for u,v in [(-.45,1.61),(.1,1.61),(-.27,.39),(.82,.39),(.29,-.92),(.68,-.92),(-.28,-1.75),(-.67,-.64),(-.24,-.79),(.18,-.02),(-.91,-.02)]],30.991,.028,axis='Y')
    elif label=='eye':
        for sign in (-1,1):
            stroke([(1.64*t,sign*1.06*(1-t*t)**.79) for t in [j/20 for j in range(-20,21)]])
        ring(dial,ink,x,30.994,z,.61,.29,.028,'Y',48)
    elif label=='timer':
        stroke(arc(0,0,1.12,2.25,7.13,42),.118)
        stroke([(0,0),(-.82,1.14)],.121)
        u,v=mark(.08,1.16)
        disk(dial,ink,u,30.994,-v,.24,.025,'Y',n=24)
    elif label=='comp':
        for path in [[(-1.13,-.79),(.96,.88)],[(-1.08,.79),(-.13,.79)],[(-.61,.32),(-.61,1.26)],[(.21,-.78),(1.14,-.78)]]:
            stroke(path,.121)
    else:
        text(dial,label,x,30.991,z,{'ISO':3.92,'HOLD':5.25,'AF/M':5.49}[label],1.76,jade if i==0 else ink,'Y',pi-a)
encoder=part('Encoder','模式拨盘编码触点板',0,29,0)
disk(encoder,jade,-14,27.76,-5.35,8.11,.54,'Y',.12,72)
ring(encoder,dark,-14,27.72,-5.35,8.28,8.05,.61,'Y',72)
for r in [3.28,4.29,5.31,6.38,7.35]:
    ring(encoder,brass,-14,28.064,-5.35,r,r-.32,.037,'Y',64)
for i in range(7):
    a=i*tau/7
    plate(encoder,brass,arc(-14,5.35,8.05,a,a+.29,7)+arc(-14,5.35,4.76,a+.29,a,7),28.11,.045,axis='Y')
disk(encoder,steel,-14,28.01,-5.35,2.31,.91,'Y',.18)
for j in range(3):
    a=j*tau/3
    screw(encoder,-14+7.93*cos(a),28.22,-5.35+7.93*sin(a),'Y',r=.56)
disk(release,dark,-14,31,-5.35,2.21,.09,'Y')
disk(release,chrome,-14,31.46,-5.35,1.98,.93,'Y',.19)
disk(release,ti,-14,31.9,-5.35,1.86,.12,'Y',.051)
plate(top,ink,rect(-.86,5.35,2.91,1.02,.48),29.539,.054,.018,axis='Y')
sh=node('Shutter',part('ShutterCap','快门释放钮',-9,72,0),ctrl='shutter')
lathe(top,ti,-31.4,29.49,5.87,[(6.71,0),(6.62,.088),(6.08,.204),(5.69,.234),(5.39,.208),(5.12,.081),(5.11,-.08)],96,'Y')
for r,y,h,m,g in [(5.19,29.55,.12,dark,top),(4.97,29.77,.58,chrome,sh),(4.69,30.01,.25,ti,sh)]:
    disk(g,m,-31.4,y,5.87,r,h,'Y',min(.11,h*.39),80)
af=node('AF',part('AFKey','AF 复位键',0,66,0),ctrl='af')
disk(af,steel,-6.8,29.49,7.37,2.23,.27,'Y',.09)
disk(af,chrome,-6.8,29.85,7.37,1.95,.54,'Y',.14)
plate(top,ink,rect(.61,-7.35,4.31,3.16,.43),29.519,.022,holes=[rect(.61,-7.35,3.87,2.74,.3)],axis='Y')
trigger=part('ReleaseContact','快门分段触点与回位弹簧',-16,24,3)
plate(core,blk,rect(-31.4,-5.87,12.34,10.99,1.57),25.99,.56,.124,axis='Y')
for u in [-36.21,-26.56]:
    disk(core,blk,u,25.69,9.37,1.027,.72,'Y',.11)
    disk(core,steel,u,26.92,9.37,.62,.18,'Y',.048)
plate(trigger,jade,rect(-31.4,-5.87,12.23,10.91,1.51),26.59,.61,.14,axis='Y')
for i in range(5):
    box(trigger,brass,-35.5+i*2,26.96,9.91,1.11,.13,2.24,.06)
disk(trigger,chrome,-31.4,27.18,5.87,3.12,.55,'Y',.17)
wire(trigger,brass,[(-31.4+2.7*cos(i*.21),27.42+i*.011,5.87+2.7*sin(i*.21)) for i in range(119)],.13)
text(top,'AF',.61,29.55,7.35,2.74,1.86,ink,'Y',pi)
display=node('Display',part('LCDPanel','液晶显示屏及框架',0,70,0),ctrl='light')
plate(display,steel,rect(36.38,1,13.72,16.81,.98),29.04,.68,.14,axis='Y')
plate(display,lcd,rect(36.38,1,13,16,.72),29.37,.09,.037,axis='Y')
plate(display,glass,rect(36.38,1,13.23,16.22,.71),29.55,.09,.037,axis='Y')
# Local +Z is the outward normal to the slanted thumb rest.
sel=node('Selector',part('SlideKey','选择拨杆',0,55,19),(-16.47,28.075,12.6),'selector')
sel.rotation_euler.x=-pi/4
slider=node('Slider',sel,(-16.47,28.075,12.6))
plate(sel,ti,rect(-16.47,28.075,17.21,3.57,.21),12.639,.067,.032)
plate(sel,steel,rect(-16.47,28.075,12.54,1.94,.23),12.723,.076,.028)
plate(slider,steel,rect(-16.47,28.075,13.31,2.86,.38),12.827,.174,.062)
plate(slider,ti,rect(-16.47,28.075,13.16,2.74,.31),13.061,.52,.137,name='Sliding thumb rest')
for j in range(-2,3):
    u=-16.47+j*1.35
    # Tapered stamped ribs with sloped sides.
    pts=[(u+du,v,w) for v,f in [(27.05,.09),(27.43,.86),(29.26,1),(29.39,.24)] for du,w in [(-.56*f,13.306),(-.169*f,13.32+.37*f),(.169*f,13.32+.37*f),(.56*f,13.306)]]
    make(slider,ti,pts,[(0,1,2,3),(12,13,14,15)]+[(i+j,i+(j+1)%4,i+4+(j+1)%4,i+4+j) for i in [0,4,8] for j in range(4)],.044)
# Lens axis, rotary aperture selector, concentric blackened lands and coated elements
barrel=node('Barrel',part('Mask','钛制镜筒前框与遮光纹',0,0,134),(-.5,-1.6,0),'aperture')
x,y=-.5,-1.6
lever=node('Lever',part('SelectorRing','光圈拨环与红色指针',0,0,149),(x,y,0),'aperture')
plate(barrel,dark,rect(2.4,0,30.1,21.42,2.64),13.2,1.8,.25,[circle(x,y,7.55,96)])
plate(barrel,ti,rect(2.4,0,29.76,21.03,2.54),15.16,2.48,.28,[circle(x,y,7.56,96)])
mask=arc(x,y,9.79,.326,pi+.11,92)+[(-11.83,-3.64)]+arc(-9.79,-8.1,2.04,pi,1.5*pi,10)+arc(14.86,-8.1,2.04,1.5*pi,2*pi,10)+arc(15.44,.28,1.29,0,pi/2,9)
plate(barrel,ti,mask,18.64,4.48,.146,[circle(x,y,7.53,112)],name='Milled nose')
ring(barrel,chrome,x,y,20.44,7.55,7.18,.94,n=112)
ring(barrel,blk,x,y,18.31,7.34,6.11,3.38)
for j in range(6):ring(barrel,dark if j==0 else blk,x,y,19.97-.25*j,7.15-.161*j,6.97-.161*j,.164,n=96)
# A continuous scalloped sector, including the lands and recessed flutes.
# The swept radii of the selector lie between the nose and the scale flange.
plate(barrel,dark,arc(x,y,11.11,.34,3.19,86)+arc(x,y,9.84,3.19,.34,86),16.445,.09,.021)
profile=arc(x,y,10.88,1.072,1.712,27)
for i in range(3):
    angle=1.712+i*.367
    lands=[(.035,11.07),(.066,11.65),(.094,11.84),(.216,11.84),(.246,11.7),(.272,11.03)]
    if i<2:lands+=[(.284,10.98),(.303,11.26),(.318,11.26),(.327,10.99),(.344,11.26),(.359,11.22),(.367,10.88)]
    profile.extend((x+r*cos(angle+t),y+r*sin(angle+t)) for t,r in lands)
profile+=arc(x,y,10.88,2.74,3.145,19)
profile+=arc(x,y,9.96,3.145,1.072,89)
mx,my=x+10.42*cos(1.072),y+10.42*sin(1.072)
profile+=arc(mx,my,.46,1.072+pi,1.072+tau,18)[1:-1]
plate(lever,ti,profile,18.71,4.21,.091,name='Scalloped aperture lever')
disk(lever,chrome,mx,my,20.815,.387,.048,b=.018)
disk(lever,red,mx,my,20.857,.302,.065,b=.028)
scaleLip=[(5.32,9.76),(14.12,9.76)]+arc(14.12,7.44,2.32,pi/2,0,14)[1:]+[(16.44,1.84),(10.19,1.84)]+arc(x,y,11.21,.342,1.075,44)
plate(barrel,ti,scaleLip,18.57,4.34,.135)
for j,s in enumerate(['3.5','5.6','8','16']):
    a=1.072-.218*j
    wire(barrel,ink,[(x+t*cos(a),y+t*sin(a),20.768) for t in (11.49,12.47)],.113)
    text(barrel,s,x+11.7*cos(a)+2.93,y+11.7*sin(a),20.775,3.26 if j<2 else len(s)*1.34,1.49)
# Digitised from the supplied section (subject on the left). Pixel distances
# preserve relative sag and thickness, not a published optical prescription.
def axial(px):return (1190-px)*.024
sections=[
    ('双凹前片',247,447,430,488,521),
    ('正透镜',204,526,600,636,642),
    ('双面非球面镜片',171,666,674,710,728),
    ('非球面弯月镜片',224,848,827,960,881),
    ('阶梯式后组弯月镜片',253,1126,960,1167,1073)]
for i,(title,r,fc,fe,bc,be) in enumerate(sections):
    group=part('Element'+str(i+1),'G'+str(i+1)+' · '+title,0,0,[108,99,79,40,30][i])
    z=axial((fc+bc)*.5)
    g=node('Glass'+str(i),group,(x,y,z),'aperture')
    def surface(radius,center,edge,asph=False):
        # Spherical sag with a fourth-order correction on highlighted faces.
        d=edge-center
        k=abs(2*d*radius/(radius*radius+d*d))
        pts=[]
        for j in range(17):
            t=j/16
            sag=t*t*(1+sqrt(1-k*k))/(1+sqrt(1-(k*t)**2))
            if asph:sag+=.11*t*t*(1-t*t)
            pts.append((radius*.0226*t,axial(center+d*sag)-z))
        return pts
    profile=surface(r,fc,fe,i==2)
    if i==4:
        profile+=[(6.68,axial(960)-z),(6.76,axial(964)-z),(6.76,axial(1013)-z),(7.48,axial(1013)-z),(7.57,axial(1018)-z)]
    else:
        profile+=[(r*.0226+.085,axial(fe+4)-z),(r*.0226+.085,axial(be-4)-z)]
    profile+=surface(335 if i==4 else r,bc,be,i in (2,3))[::-1]
    g['section']=[c for rad,dz in profile for c in (round(1190-(z+dz)/.024,3),round(rad/.0226,3))]
    lathe(g,lensmat,x,y,z,profile,112,name='G%d ground glass'%(i+1))
opt=node('Optical',part('Lens','前组压圈与消光筒',0,0,118),(x,y,0),'aperture')
for i in range(5):
    land=node('Baffle'+str(i),opt)
    ring(land,blk if i==4 else dark,x,y,16.35+.42*i,6.98,5.72,.41)
    ring(land,blk,x,y,16.46+.42*i,7.02,6.91,.13)
spacer=part('Spacer','中间隔圈与定位座',0,0,89)
for i,(z,r,ri,d) in enumerate([(15.52,7,4.79,.67),(14.05,7.28,4.96,2.19),(12.48,7.12,4.12,.9),(11.45,7.18,4.2,1.1)]):
    stopring=node('StopRing'+str(i),spacer)
    ring(stopring,[steel,blk,brass,dark][i],x,y,z,r,ri,d)
rearcell=part('RearCell','后组镜座与锁紧环',0,0,14)
for i,(z,r,ri,d) in enumerate([(.46,9.41,7.15,.8),(2.64,9.21,7.64,3.51),(5.12,8.76,6.96,1.43),(7.36,8.82,5.38,3.01),(9.18,9.16,5.35,.59)]):
    seat=node('Seat'+str(i),rearcell)
    ring(seat,dark,x,y,z,r,ri,d)
    ring(seat,steel,x,y,z+.12,r+.046,r-.11,.18)
for i in range(3):
    a=i*tau/3;screw(seat,x+7.42*cos(a),y+7.42*sin(a),9.5,r=.56)
ap=part('Aperture','手动光圈 · 三片圆孔板',0,0,61)
# PDF p.25: f/3.5 is the clear bore, the other stops pivot above the pupil.
ring(ap,steel,x,y,10.82,9.65,4.11,.22)
ring(ap,blk,x,y,10.95,8.98,4,.07)
for i,r in enumerate([2.5,1.75,.875]):
    blade=node('Iris'+str(i),ap,(x,y+8.28,0))
    contour=arc(x,y,4.61,pi-.49,2*pi+.49,56)+arc(x,y+8.28,1.43,.22,pi-.22,24)
    holes=[circle(x,y,r,72),circle(x,y+8.28,.68,24),circle(x+.91,y+5.28,.39,16)]
    plate(blade,[dark,steel,ink][i],contour,10.36+i*.12,.091,.015,holes)
    ring(blade,blk,x,y,10.411+i*.12,r+.23,r,.019,n=64)
    blade.rotation_euler.y=-(1.27+i*.12)
disk(ap,brass,x,y+8.28,10.57,.63,1.16)
screw(ap,x,y+8.28,11.16,r=.84)
camplate=part('StopCam','光圈联动凸轮与限位销',0,0,70)
plate(camplate,steel,arc(x,y,10.16,.14,2.98,72)+arc(x,y,7.21,2.98,.14,72),11.29,.33,.058,
      [arc(x,y,9.41,.44,1.33,26)+arc(x,y,8.38,1.33,.44,26),circle(x,y+8.28,.94,24)])
for a in [.26,1.86,2.62]:
    disk(camplate,brass,x+8.67*cos(a),y+8.67*sin(a),11.51,.73,.56,b=.1,n=32)
    screw(camplate,x+8.67*cos(a),y+8.67*sin(a),11.81,r=.41)
leaf=part('Leaf','镜间电子快门与驱动盘',0,0,50)
ring(leaf,dark,x,y,9.74,9.82,4.38,.42)
for i in range(5):
    a=i*tau/5
    plate(leaf,steel,arc(x,y,8.66,a,a+1.19,50)+arc(x,y,5.11,a+1.19,a,50),10,.1,.024)
    screw(leaf,x+7.32*cos(a+.44),y+7.32*sin(a+.44),10.08,r=.57)
    disk(leaf,brass,x+6.08*cos(a+.99),y+6.08*sin(a+.99),10.09,.39,.15,n=16)
for i,sign in enumerate([-1,1]):
    half=node('Curtain'+str(i),leaf,(0,0,0))
    plate(half,dark,arc(x,y,5.15,i*pi-pi/2,i*pi+pi/2,48),10.142+.082*i,.063)
    half.location.x+=sign*5.2
cover=node('Cover',part('Shield','旋移式镜头保护盖',38,-8,43),(2.4,0,0))
plate(cover,steel,rect(2.4,0,30.12,21.36,2.55),13.46,.48,.16)
plate(cover,ti,rect(2.4,0,29.9,21.14,2.49),13.8,.26,.11)

plate(cover,steel,[(-12,-6),(-9.5,-10),(12,-10),(16,-7),(16,9),(-8,9),(-12,5)],13.07,.31,.12)
for u in [-8,13]:
    screw(cover,u,7.3,12.9,sign=-1,r=.68)
cover.rotation_euler.y=-pi/2;cover.location=xyz((28.16,-3.4,-1.05))
# Eyepiece, dioptre wheel, backlight and spot metering. Back photo only guides placement.
eyepiece=part('Eyepiece','目镜、屈光度调节轮',0,16,-60)
plate(eyepiece,blk,rect(22.13,23.47,19.31,12.02,1.04),-14.22,2,.35,[rect(19.79,22.93,9.8,8.48,.48)])
plate(eyepiece,finish('Ocular','244941',.53,.15),rect(19.79,22.93,9.82,8.51,.49),-14.61,.44,.14)
plate(eyepiece,dark,rect(19.79,22.93,10.26,8.93,.62),-14.89,.28,.06,[rect(19.79,22.93,9.16,7.83,.36)])
plate(eyepiece,glass,rect(19.79,22.93,9.81,8.5,.49),-15.04,.19,.06)
plate(eyepiece,blk,rect(19.79,22.93,10.45,9.19,.67),-15.146,.33,.08,[rect(19.79,22.93,9.11,7.65,.36)])
for v in [19.4,26.45]:box(eyepiece,steel,19.79,v,-14.88,8.84,.14,.11,.035)
wheel=node('Diopter',part('DiopterWheel','屈光度调节轮',8,16,-75),(28.23,21.08,0),'diopter')
ring(eyepiece,ink,28.23,21.08,-15.27,2.93,2.5,.4)
disk(wheel,blk,28.23,21.08,-15.39,2.47,.55,b=.19)
disk(wheel,dark,28.23,21.08,-15.67,2.12,.095,b=.038)
def dialLine(coords,r=.123):
    wire(wheel,ivory,[(28.23-u,21.08+v,-15.732) for u,v in coords],r)
dialLine([(-1.65,-.38),(-.56,-.38)])
dialLine([(-1.1,-.92),(-1.1,.16)])
dialLine([(-.21,.6),(-.42,1.61)])
for a,b in [(-.11,1.16),(-.68,-2.15)]:
    dialLine(arc(0,0,1.53,a,b,19))
    t=b-(.23 if b>a else -.23)
    plate(wheel,ivory,[(28.23-r*cos(u),21.08+r*sin(u)) for r,u in [(1.53,b),(.99,t),(1.91,t)]],-15.755,.054)
keys=part('RearKeys','机背背光、电源及点测光键',0,39,-55)
for x1,y1,ctrl in [(36.13,23.13,'light'),(0,24.28,'power'),(-19.12,24.3,'spot')]:
    g=node(ctrl+'Key',keys,ctrl=ctrl)
    if ctrl!='power':
        disk(g,steel,x1,y1,-14.084,2.24,.195,b=.071)
        ring(g,dark,x1,y1,-14.179,2.119,1.971,.121)
    if ctrl=='power':
        disk(g,chrome,x1,y1,-14.12,3.14,.33,b=.1)
        disk(g,dark,x1,y1,-14.37,2.26,.21,b=.07)
    disk(g,ti,x1,y1,-14.57,2.04,1.17,b=.32,n=52)

text(top,'ON',8.83,25.26,-14.043,3.05,1.6,ink,'B')
text(top,'OFF',4.87,23.32,-14.043,3.56,1.61,ink,'B')
wire(top,ink,[(8.86,22.37,-14.06),(5.48,26.14,-14.06)],.088)
text(top,'SPOT',-13.31,24.36,-14.042,5.98,1.57,ink,'B')
screw(top,5.1,20.63,-14.08,sign=-1)
ring(top,ink,40.62,23.07,-14.052,.984,.704,.052)
plate(top,ink,rect(40.62,24.08,.98,.61,.104),-14.063,.047,holes=[rect(40.62,24.118,.52,.22,.043)])
for j in range(8):
    if j==2:continue
    a=j*pi/4
    wire(top,ink,[(40.62+t*cos(a),23.07+t*sin(a),-14.067) for t in [1.38,1.84]],.135)
for xx in [-20.6,23.83]:
    for yy in [-16.21,10.24]:
        disk(back,ti,xx,yy,-14.36,2.01,.79,b=.32)
for j in range(3):
    u,v=-27.21-j*2.96,18.76+j*1.4
    wire(back,ti,[(u-.1,v-.18,-13.92),(u-.33,v-.6,-14.09),(u-4.01,v-7.28,-14.09),(u-4.27,v-7.75,-13.92)],.51)
window=rearPiece('BackWindow','观察窗及密封圈',-12,0,-123)
plate(window,glass,rect(-38.25,-.9,5.36,18.6,2.48),-13.49,.61,.2)
# Black light trap, spring clips, latch and pressure pad on the moving back.
liner=flip(topline+bottomline[::-1])
plate(back,blk,liner,-12.72,.53,.19,[rect(-38.25,-.9,5.42,18.62,2.49)])
plate(window,rubber,rect(-38.25,-.9,11.05,25.34,1.2),-12.07,.85,.19,[rect(-38.25,-.9,5.58,18.73,2.49)])
for edge in [topline,bottomline]:
    wire(back,rubber,[(-u,v+(-.51 if v>0 else .51),-12.464) for u,v in edge],.161)
for u in [-45,45]:box(back,dark,u,-2,-12.22,1.61,38,.79,.25)
# Spring strips folded back on themselves on the hinge side of the pressure plate.
springs=rearPiece('LeafSprings','双折弯压簧',-10,0,-88)
for v in [-15.67,11.22]:
    bend=[(-38.97,12.38),(-37.5,12.38),(-35.9,11.46),(-29.2,10.97),(-26.22,11.26),(-25.66,11.94),(-23.45,11.94),(-23.45,11.59),(-25.42,11.59),(-26.03,10.88),(-29.13,10.59),(-36.05,11.07),(-37.68,12.04),(-38.97,12.04)]
    plate(springs,chrome,bend,v,3.12,.095,axis='Y')
    plate(springs,steel,rect(-25.24,v,2.47,4.14,.41),-12.24,.38,.091)
    disk(springs,steel,-37.92,v,-12.09,.52,.57,b=.09)
    box(springs,blk,-24.17,v,-11.67,1.28,4.09,1.51,.21)
bracket=rearPiece('PadCarrier','压片板弹性托架',0,0,-126)
plate(bracket,blk,rect(0,-3.31,46.68,33.54,1.1),-12.265,.32,.115)
plate(bracket,chrome,[(-23.2,-20.88),(-23.2,-19.31),(-16.74,-19.31),(-16.74,-18.37),(18.44,-18.37),(18.44,-20.24),(-7.7,-20.24),(-12.41,-22.56),(-21.13,-22.56)],-11.93,.38,.093)
for u,v in [(-21,-20.77),(17.51,-19.33),(-14.55,-19.43)]:disk(bracket,steel,u,v,-11.67,.36,.16,n=20)
rightClip=rearPiece('GuideClip','压板导向夹与转轴',13,0,-90)
# Two formed spring fingers share one pierced heel. The roller is only on the top pair.
springMetal=finish('SpringSteel','acaaab',.88,.274)
plate(rightClip,springMetal,rect(24.55,10.35,4.31,7.32,.46),-12.15,.36,.073,[circle(24.22,10.35,.94,36)])
for v in [8.62,12.08]:
    strip=[(26.38,12.315),(30.72,12.315),(31.12,12.28),(35.63,11.17),(36.04,10.97),(36.72,10.76),
           (36.45,10.52),(35.87,10.74),(35.54,10.89),(31.08,11.97),(30.71,12.006),(26.38,12.006)]
    plate(rightClip,springMetal,strip,v,2.61,.073,axis='Y',name='Bent roller spring')
    plate(rightClip,chrome,rect(24.57,v,3.48,1.61,.29),-11.73,.407,.091)
for v in [-17.28,10.35]:
    ring(rightClip,steel,24.21,v,-11.8,1.19,.73,.42,n=40)
    disk(rightClip,chrome,24.21,v,-11.51,.91,.61,b=.14)
plate(rightClip,springMetal,rect(24.5,-17.28,4.49,4.3,.46),-12.14,.41,.071,[circle(24.21,-17.28,.92,36)])
for v in [-18.49,-16.07]:
    plate(rightClip,chrome,rect(24.65,v,3.94,1.27,.26),-11.77,.33,.079)
# Rolled ends, exposed spindle, central ferrule and small cross-drilling.
rx,rz=36.81,-10.74
lathe(rightClip,chrome,rx,8.63,rz,[(0,-5.06),(.63,-5.06),(.802,-4.91),(.802,-4.62),(.718,-4.51),(.718,4.47),(.84,4.54),(.84,4.91),(.74,5.02),(0,5.02)],56,'Y','Guide roller')
for v in [3.86,13.32]:
    ring(rightClip,steel,rx,v,rz,.921,.73,.159,'Y',52)
ring(rightClip,springMetal,rx,7.43,rz,.81,.722,1.62,'Y',48)
disk(rightClip,ink,rx,7.43,rz+.797,.161,.041,n=20)
disk(rightClip,steel,rx,13.69,rz,.576,.181,'Y',.069)
catch=rearPiece('LatchRail','后盖锁钩',20,0,-139)
plate(catch,steel,rect(44.72,-2.41,1.34,35.99,.42),-11.84,.46,.086)
for v in [-16,12]:
    disk(catch,chrome,44.68,v,-11.56,.46,.27,b=.083)
plate(catch,chrome,[(43.72,11.74),(45.28,11.74),(45.28,9.17),(44.45,8.19),(43.21,8.19),(43.21,8.83),(44.09,9.12),(44.35,10.99),(43.72,11.08)],-3.42,5.34,.112,axis='Y')
pressure=rearPiece('Pressure','浮动压片板',0,0,-107)
padOutline=[(-23.05,12.94),(-21.58,12.94),(-21.58,15.56),(-10.67,15.56),(-8.68,14.11),(12.6,14.11),(13.19,13.61),(21.71,13.61),(21.71,11.84),(22.85,11.84),(22.85,7.76),(23.18,7.33),(23.18,-14.64),(22.34,-15.19),(22.34,-19.52),(20.3,-19.52),(20.3,-20.62),(16.42,-20.62),(16.42,-19.48),(-22.32,-19.48),(-23.05,-18.78)]
plate(pressure,blk,padOutline,-11.949,.62,.136,name='Stepped pressure plate rim')
padMat=finish('PressurePad','1b1b21',.31,.495)
plate(pressure,padMat,rect(0,-3.27,42.85,30.68,.92),-11.54,.42,.15)
for i in range(25):
    for j in range(18):
        x=(i-12)*1.70;y=(j-8.5)*1.665-3.27
        if any((x+3.57)**2+(y-v)**2<1.3 for v in [-13.95,7.41]):continue
        lathe(pressure,padMat,x,y,-11.34,[(0,0),(.298,0),(.239,.063),(.131,.099),(0,.104)],10)
for v in [-13.95,7.41]:
    ring(pressure,blk,-3.57,v,-11.31,.916,.621,.181,n=32)
    disk(pressure,dark,-3.57,v,-11.282,.619,.08,b=.033)
pin=part('HingePin','机背铰轴',-14,17,-22)
hx,_,hz=pivot
disk(pin,steel,hx,-3.93,hz,.453,36.93,'Y',.06)
nickel=finish('SatinNickel','c4bfb7',.84,.29)
for low,high,leaf in [(-22.21,2.71,back),(2.81,5.36,core),(5.46,14.35,back)]:
    y=(low+high)/2
    ring(leaf,nickel,hx,y,hz,.935,.49,high-low,'Y',56)
    side=-1 if leaf==back else 1
    box(leaf,nickel,hx+.09,y,hz+side*1.12,1.11,high-low-.19,.81,.09)
for y in [-22.31,14.45]:
    disk(pin,chrome,hx,y,hz,.87,.174,'Y',.058)
    disk(pin,steel,hx,y,hz,.42,.216,'Y',.05)
receiver=part('LatchReceiver','机背锁座',19,0,-29)
plate(receiver,ink,rect(44.02,-2.2,3.82,37.58,.54),-11.12,1.62,.23,[rect(44.12,-3.42,2.67,7.41,.46)])
box(receiver,blk,44.12,-3.42,-9.89,3.13,7.74,1.1,.26)
box(receiver,chrome,44.13,-3.82,-10.95,1.92,1.07,1.62,.13)
for v in [-15.4,9.6]:screw(receiver,44.14,v,-11.97,sign=-1,r=.6)
# The groove is fixed. Only the short thumb pad travels, below the shell surface.
plate(core,ink,rect(slotU,slotV,5.53,7.38,1.22),48.27,.23,.065,axis='X',name='Release track gasket')
trackMetal=finish('ReleaseTrack','afa7a0',.74,.43)
plate(core,trackMetal,rect(slotU,slotV,4.95,6.81,1.04),48.436,.166,.072,axis='X',name='Brushed release track')
# Radiused lip and dark setback on the four walls of the drawn pocket.
rows=[(49.503,0),(49.489,.055),(49.443,.11),(49.36,.132),(48.64,.132),(48.526,.208)]
pocket=[];quads=[]
for k,(depth,inset) in enumerate(rows):
    loop=rect(slotU,slotV,5.18-2*inset,6.99-2*inset,1.12-inset,12)
    n=len(loop)
    pocket.extend((depth,v,-u) for u,v in loop)
    if k:
        for i in range(n):
            a=(k-1)*n+i;b=(k-1)*n+(i+1)%n
            quads.append((a,b,b+n,a+n))
make(core,ti,pocket,quads,name='Rolled thumb recess')
latch=node('Latch',core,(48.97,slotV,-slotU),'door')
latch['stroke']=2.03
thumbY=slotV+.51
plate(latch,blk,rect(slotU,thumbY,4.56,2.49,.75),48.621,.188,.076,axis='X')
def arrow(r):
    # Circular corners on all three points of the stamped downward triangle.
    return (arc(slotU+.608,thumbY+.445,r,-pi/6,pi/2,10)+
            arc(slotU-.608,thumbY+.445,r,pi/2,7*pi/6,10)+
            arc(slotU,thumbY-.608,r,7*pi/6,11*pi/6,10))
plate(latch,ti,rect(slotU,thumbY,4.41,2.36,.72),49.09,.793,.128,[arrow(.264)],'X',name='Rounded release slider')
plate(latch,steel,arrow(.258),49.101,.402,.047,axis='X',name='Triangle stamp shadow')
plate(latch,ti,arrow(.191),49.294,.103,.036,axis='X',name='Recessed arrow floor')
for xx,zz in [(-44,-10.28),(44,10.22),(-44,10.22),(-27.73,-10.49),(16.73,-10.49)]:
    disk(base,chrome,xx,-29.51,zz,1.33,.087,'Y',.032)
    disk(base,ti,xx,-29.56,zz,1.16,.08,'Y',.028)
    for theta in [xx*.3,xx*.3+pi/2]:
        wire(base,ink,[(xx+d*cos(theta),-29.62,zz+d*sin(theta)) for d in (-.77,.77)],.144)
for u in [-39.41,38.92]:
    for v in [-10.63,10.31]:
        lathe(base,chrome,u,-29.492,v,[(0,-.04),(.39,-.052),(.58,-.18),(.76,-.03),(.91,0)],32,'Y')
tripod=part('TripodSocket','三脚架螺纹座',-8,-65,0)
lathe(tripod,chrome,-35.5,-29.51,-1.86,[(3.72,5.07),(3.72,.16),(3.91,.09),(3.96,-.05),(3.85,-.13),(3.56,-.15),(3.21,.04),(2.93,.44),(2.91,5.07)],80,'Y')
wire(tripod,steel,[(-35.5+2.947*cos(t*.14),-28.93+t*.018,-1.86+2.947*sin(t*.14)) for t in range(239)],.199)
lathe(tripod,steel,-35.5,-24.21,-1.86,[(0,.86),(1.18,.73),(2.26,.39),(2.9,-.31),(3.73,-.31),(3.73,.95),(0,.95)],72,'Y')
lid=node('BatteryHinge',part('BatteryDoor','电池仓门',0,-67,0),(-2,-29.52,-8.6),'battery')
plate(lid,ti,[((u+3)*.991-3,v*.978) for u,v in batteryCutout],-29.16,.79,.077,[rect(-6.49,-7.83,23.61,3.96,.46)],axis='Y')
plate(lid,blk,[((u+3)*.999-3,v*.999) for u,v in batteryCutout],-28.69,.12,.032,axis='Y')
plate(lid,blk,rect(-2,0,37.44,15.11,1.3),-28.48,.44,.15,axis='Y')
for u in [-17,13]:
    plate(lid,steel,rect(u,0,4.2,12.92,.56),-28.08,.34,.11,[rect(u,0,2.2,6.57,.56)],axis='Y')
    for v in [-5.1,5.1]:screw(lid,u,-27.86,v,'Y',r=.69)
lock=node('BatteryLockPivot',part('BatteryLock','电池门推锁',0,-79,7),(-2,-29.52,-8.6),'battery')
plate(lock,steel,rect(-6.49,-7.83,23.46,3.87,.45),-28.96,.4,.12,axis='Y')
plate(lock,ti,rect(-6.49,-7.83,23.11,3.57,.38),-29.24,.29,.09,axis='Y')
plate(lock,ti,rect(-7.56,-7.83,20.07,3.34,.21),-29.504,.39,.127,axis='Y')
for u in [-17.22,-3.84]:
    for i in range(8):box(lock,chrome,u+i*.853,-29.74,7.83,.53,.29,3.31,.123)
etch=finish('LaserEtch','918782',.71,.44)
text(base,'JAPAN',33.1,-29.524,-7.52,8.22,1.49,etch,'D')
rewind=node('Rewind',part('RewindKey','回卷键',-3,-64,-11),ctrl='rewind')
disk(rewind,blk,-16.79,-29.28,-10.79,1.04,.51,'Y',.077)
ring(base,ink,-14.08,-29.547,-10.81,.82,.58,.052,'Y',48)
disk(base,ink,-14.08,-29.547,-10.81,.27,.06,'Y',n=28)
box(base,ink,-13.67,-29.545,-11.56,.83,.061,.188)
for u in [-12.81,-11.69]:
    plate(base,ink,[(u,10.64),(u+.94,10.19),(u+.94,11.09)],-29.54,.06,axis='Y')
box(base,ink,-11.7,-29.547,-11.52,2.23,.072,.24)
plate(base,blk,rect(-46.4,-7.64,2.67,4.31,.71),-29.504,.093,.032,axis='Y')
wire(base,chrome,[(-47.28,-29.562,5.74),(-46.85,-29.78,6.23),(-46.79,-29.81,9.01),(-47.27,-29.579,9.61)],.325)
tray=part('BatteryCradle','电池仓绝缘衬套',0,-19,0)
plate(tray,blk,arc(0,-20.9,8.56,-.47,pi+.47,56)+arc(0,-20.9,7.89,pi+.47,-.47,56),-1.48,38.08,.095,axis='X')
for u in [-20.77,17.93]:
    plate(tray,blk,rect(0,-20.9,16.78,16.38,.87),u,.54,.124,axis='X')
cell=node('Cell',part('Battery','CR123A 锂电池',0,-31,0),ctrl='battery')
disk(cell,blk,-2,-20.9,0,7.58,32.4,'X',.18,64)
disk(cell,red,-15.42,-20.9,0,7.61,2.67,'X',n=64)
for xx in [-18.31,14.31]:disk(cell,chrome,xx,-20.9,0,7.36,.27,'X',.07)
disk(cell,chrome,-18.8,-20.9,0,3,.74,'X',.11)
wire(cell,chrome,[(14.6+j*.044,-20.9+3*cos(j*.26),3*sin(j*.26)) for j in range(101)],.24)
text(cell,'CR123A',-2,-28.54,0,17.2,3.24,ivory,'D')
# Film gate and guide rails (viewer looking at front, cartridge on left)
for yy in [-22.2,14.03]:
    lower=yy<0
    if lower:plate(core,blk,rect(0,4,88,15.1,.39),yy,2.22,.14,[circle(32.8,0,2.36)],axis='Y')
    else:plate(core,blk,[(-22,2.02),(6.12,2.02),(6.12,-3.55),(44,-3.55),(44,11.55),(38.22,11.55),(38.22,9.16),(35.51,9.16),(35.51,11.55),(22.83,11.55),(22.83,10.67),(-22,10.67)],yy,2.22,.19,axis='Y')
    box(core,blk,0 if lower else 11.6,yy+(-1.3 if lower else 2.46),-11.36,88.76 if lower else 67.79,3.26 if lower else 1.54,1.23,.24)
    for xx in ([-41,-25,25,41] if lower else [25,41]):screw(core,xx,yy,3.63)
# Close the electronics bay, leaving a continuous opening from the back to the top.
plate(core,blk,flip(topline[:6])+[(-22.17,21.77),(-22.17,16.07),(45.11,16.07)],-11.28,1.7,.13)
plate(core,blk,[(-22.18,15),(-22.18,21.76),(-31.79,26.99),(-31.79,25.39),(-23.29,20.58),(-23.29,15)],-11.37,1.72,.115)
# The diagonal bridge closes the space behind the metering switch.
plate(core,blk,[(-22.25,15.5),(-22.25,20.99),(-31.98,26.36),(-32.91,26.36),(-26.71,20.24),(-24.62,15.5)],-9.98,.88,.092)
box(core,blk,-23.46,15.16,-5.65,2.54,1.12,10.26,.16)
plate(core,blk,rect(6.14,17.42,11.37,6.82,.64),-22.46,.74,.094,axis='X')
plate(core,blk,[(max(x,-44.65),y) for x,y in flip(bottomline)]+[(-44.65,-22.53),(-22.88,-22.53),(-21.46,-20.88),(45.13,-20.88)],-11.3,1.53,.15)
plate(core,dark,rect(-33.21,-21.74,22.41,1.54,.31),-11.12,1.77,.097)
plate(core,steel,rect(-33.21,-21.76,21.91,.53,.24),-12.045,.082,.033)
wire(core,rubber,[(-44.11,-24.98,-12.08),(-23.42,-24.98,-12.08),(-21.98,-24.16,-12.08)],.28)
fork=part('RewindFork','回卷叉轴',-21,-20,-5)
contacts=part('DXContacts','DX 触点座',-26,0,-11)
for xx in [-33.04,32.8]:
    # The take-up roller is narrower than the cartridge. Relieve the wall for the driver PCB.
    outer,inner=(9.23,8.84) if xx>0 else (11.94,11.63)
    wallLow=-18.94 if xx>0 else -21.26
    plate(core,blk,arc(xx,0,outer,-pi,0,48)+arc(xx,0,inner,0,-pi,48),(13.34+wallLow)/2,13.34-wallLow,.097,axis='Y')
    if xx<0:
        for v,r,h in [(-20.08,4.58,2.72),(-18.28,3.82,.76),(-16.44,3.51,3.07)]:
            disk(fork,blk,xx,v,0,r,h,'Y',.15)
        lathe(fork,ink,xx,-14.96,0,[(0,-.33),(2.79,-.33),(2.84,.51),(2.63,1.62),(2.46,1.77),(0,1.77)],64,'Y')
        for zz in [-1.28,1.28]:box(fork,dark,xx,-12.85,zz,3.16,1.51,.78,.149)
        for v in [-20.32,-19.68]:ring(fork,ink,xx,v,0,4.72,4.51,.274,'Y')
        # Open-ended pocket in the underside of the roof, entered from the back.
        mouth=arc(xx-.82,1.85,5.72,0,-pi,56)
        shoulder=arc(xx,0,11.13,pi,2*pi,62)+[(-21.91,4.1),(-24.66,6.3),(-27.62,6.45),(-28.14,5.96)]+mouth+[(-39.58,4.28),(-40.08,4.86),(-42.72,3.1),(-44.17,.32)]
        plate(core,blk,shoulder,23.18,3.93,.18,axis='Y',name='Recessed cartridge saddle')
        edge=arc(xx-.82,1.85,5.716,0,-pi,56)+arc(xx-.82,1.85,5.55,-pi,0,56)
        plate(core,dark,edge,21.73,1.05,.052,axis='Y',name='Inner bevel of spool recess')
        plate(core,blk,[(-22.07,15.17),(-22.07,20.75),(-31.57,25.86),(-31.57,24.82),(-25.07,20.57),(-23.14,17.48),(-23.14,15.17)],-8.96,1.39,.163,name='Darkroom shoulder return')
    if xx>0:box(core,blk,45.64,-4,-6,3.7,36,12,.48)
    else:
        plate(core,blk,rect(0,-4.07,3.44,35.49,.42),-46.35,1.62,.15,axis='X')
        plate(core,blk,[(-47.27,-1.88),(-44.86,-1.88),(-44.86,2.12),(-46.97,2.12)],2.84,48.75,.136,axis='Y')
    if xx<0:
        plate(core,blk,arc(xx,0,11.57,-pi,0,40)+arc(xx,0,11.13,0,-pi,40),-3.86,35.39,.051,axis='Y')
        # Thin return at the film gate leaves the cartridge cylinder unobstructed.
        plate(core,blk,[(-21.68,1.76),(-22.18,1.76),(-22.18,-2.86),(-23.18,-5.62),(-21.68,-5.62)],-3.86,35.36,.12,axis='Y')
        plate(core,blk,[(-21.91,-3.88),(-23.67,-6.3),(-25.41,-8.7),(-24.97,-10.31),(-21.91,-10.31)],14.51,2.17,.118,axis='Y')
        disk(core,blk,xx,-20.97,0,11.56,.51,'Y',.12)
        # Curved floor and raised light seal return under the hinge.
        floorArc=arc(-44.32,9.11,2.84,pi/2,pi,18)
        plate(core,blk,[(-22.39,.13),(-22.39,11.95)]+floorArc+[(-47.16,.13)],-20.99,.72,.118,axis='Y')
        plate(core,blk,[(-43.1,11.95)]+floorArc+[(-47.16,1.61),(-44.16,1.61),(-44.16,9.15),(-43.1,9.15)],-23.51,4.69,.124,axis='Y')
        wire(core,ink,[(-22.54,-20.61,-11.56)]+[(u,-20.61,-v) for u,v in arc(-44.32,9.11,2.45,pi/2,pi,18)]+[(-46.77,-20.61,-1.51)],.184)
    box(core,ink,xx/abs(xx)*21.23,-3.96,-3.14,2.03,34.79,13.58,.36)
    if xx>0:box(core,rubber,44.89,-3.41,-11.949,1.21,34.82,.64,.19)
# DX strip on the gate-facing quadrant. Rotate the whole seat about the rewind axis.
dx=node('ContactStrip',contacts,(-33.04,0,0))
dx.rotation_euler.z=radians(29)
dxGold=finish('ContactGold','d69755',.74,.38)
dxBase=finish('ContactSeat','2d282b',.29,.51)
cx=-33.04
levels=[1.31+(j-2.5)*4.595 for j in range(6)]
plate(dx,blk,rect(cx,1.31,4.03,27.12,.88),10.75,.59,.126,[rect(cx,1.31,3.09,26.12,.68)],name='Recessed DX surround')
plate(dx,dxBase,rect(cx,1.31,3.06,26.08,.64),10.77,.39,.065,[circle(cx,v,.708,32) for v in levels],name='Six contact insulator')
for v in levels:
    ring(dx,ink,cx,v,10.68,.703,.61,.17,n=36)
    lathe(dx,dxGold,cx,v,10.62,[(0,.39),(.606,.39),(.604,-.042),(.57,-.174),(.47,-.29),(.28,-.368),(0,-.398)],44,name='Gold DX contact')
for v in [17.17,-14.19]:
    plate(dx,blk,rect(cx,v,2.59,1.69,.49),10.77,.57,.09)
    disk(dx,ink,cx,v,10.48,.567,.231,b=.081)
# Rolled pressure leaf, countersunk fixing and the short inclined tab above it.
sheet=finish('FilmSpring','414552',.56,.438)
for radius,mat,lo,hi,height in [(11.16,blk,-2.53,-1.404,15.53),(10.998,sheet,-2.49,-1.443,14.97)]:
    plate(core,mat,arc(-33.04,0,radius,lo,hi,36)+arc(-33.04,0,radius-.155,hi,lo,36),4.64,height,.048,axis='Y')
seatFix=node('WellRetainer',core,(-33.04,0,0))
seatFix.rotation_euler.z=radians(-54)
fastener=node('SpringAnchor',core,(-33.04,0,0))
fastener.rotation_euler.z=radians(-64)
plate(fastener,ink,rect(-33.04,12.67,2.73,3.34,1.05),10.91,.44,.092)
screw(fastener,-33.04,12.67,10.66,sign=-1,r=.98)
plate(seatFix,blk,rect(-33.04,18.07,3.75,5.78,.74),10.67,.76,.137)
plate(seatFix,steel,[(-u,v) for u,v in [(9.89,20.83),(10.34,20.83),(10.34,19.64),(9.03,16.3),(8.61,14.73),(8.16,14.76),(8.59,16.44),(9.89,19.73)]],-33.04,2.61,.103,axis='X',name='Bent cartridge retaining leaf')
plate(seatFix,dark,rect(-33.04,14.92,1.79,1.28,.57),8.38,.51,.149)
screw(seatFix,-33.04,20.32,9.87,sign=-1,r=.43)
# The black fillet seals the stepped rear panel up to the edge of the gate.
wire(core,rubber,[(-x,y-.26,-11.965) for x,y in topline[:9]],.29)
plate(core,blk,[(-23.12,15.23),(-22.66,21.03),(-25.54,22.46),(-25.54,15.23)],-4.43,8.61,.18)
plate(core,blk,[(-22.28,12.82),(-22.28,19.83),(-23.01,20.28),(-23.11,12.82)],-4.03,8.57,.089)
plate(core,blk,[(-16.57,19.5),(-19.32,19.87),(-29.3,25.31),(-29.3,24.71),(-19.22,19.19),(-16.57,18.92)],-12.19,.22,.039)
plate(core,blk,[(-46.99,-2.1),(-44.03,-2.1),(-44.03,2.51),(-46.99,2.51)],19.61,11.58,.19,axis='Y')
for v in (19.18,22.41):screw(core,-45.67,v,-2.55,sign=-1,r=.88)
for v in [8.4,9.6,11.1]:disk(core,chrome,24.51,v,-9.04,.86,1.08,'Y',.07,16)
for xx in [-44.15,-20.18,20.18,44.15]:
    if abs(xx)<22:
        box(core,dark,xx,-4.05,-2.58,2.84,34,15.4,.44)
        continue
    box(core,dark,xx,-4.05,2.2 if xx< -40 else -1.91,2.84,34,8.52 if xx< -40 else 16.74,.44)
    for yy in [-18,-12,-4,6,11]:
        box(core,steel,xx,yy,6.8,3.33,3.47,.87,.18)
        screw(core,xx,yy,7.31)
gate=part('FilmGate','36 × 24 mm 片门与不锈钢导轨',0,0,-30)
plate(gate,blk,rect(0,-3.1,44.8,36.5,.71),-9.27,2.51,.21,[rect(0,-3.1,36,24,.2)])
rails=part('GuideRails','片道导轨',0,0,-45)
for i,v in enumerate([-15.97,9.77]):
    box(rails,chrome,0,v,-10.786,41.54,1.44,.37,.07)
    box(rails,chrome,0,v,-10.98,41.51,.21,.035)
    if i==0:box(rails,chrome,0,-20.43,-11.081,18.71,1.11,.32,.066)
    else:
        for u,width in [(-19.77,2.97),(-7.32,17.81)]:
            plate(rails,chrome,rect(u,14.61,width,1.12,.198),-11.078,.32,.074)
            box(rails,steel,u,15.62,-11.13,width,.33,.332,.061)
        plate(rails,blk,rect(-17.27,14.96,1.92,2.24,.55),-11.03,.57,.149)
        box(rails,steel,-17.24,14.8,-11.34,1.08,.34,.19,.061)
    for u in [-18.42,18.42]:screw(gate,u,[-18.85,12.4][i],-10.59,sign=-1,r=1.06)
    for u in [-11.56,11.56]:disk(gate,dark,u,[-18.86,12.4][i],-10.62,.66,.21,b=.06,n=16)
plate(rails,chrome,[(-20.78,-15.38),(-16.33,-15.38),(-15.06,-16.11),(-14.92,-18.41),(-20.78,-18.41)],-11.045,.12,.037,[rect(-19.05,-16.91,2.04,1.3,.17)])
box(rails,blk,-19.05,-16.91,-10.99,1.92,1.19,.16,.048)
# Four sloping baffles lead from the film plane to the rear lens cell.
def throat(z,w,h,c):return [(u,v,z) for u,v in rect(-.5,c,w,h)]
tunnel=part('LightTunnel','片门消光筒',0,0,-15)
sides=throat(-9.82,36.6,24.4,-3.1)+throat(-.75,12.7,9.56,-1.6)+throat(-.75,16.5,13.8,-1.6)+throat(-9.82,38,26,-3.1)
make(tunnel,blk,sides,[(a+i,a+(i+1)%4,(a+(i+1)%4+4)%16,(a+i+4)%16) for a in range(0,16,4) for i in range(4)])
plate(tunnel,blk,rect(0,-2.66,39,29,1.51),-.58,.46,.087,[rect(-.5,-1.6,12.7,9.56,.47)])
for u,v in [(-17.21,-20.26),(17.21,-20.26),(-20.04,14.62)]:
    box(rails,chrome,u,v,-11.12,4.01,1.21,.29,.07)

ring(core,steel,-.5,-1.6,1.74,11.6,9.62,1.25)
for j in range(4):
    a=j*pi/2+.78
    screw(core,-.5+10.32*cos(a),-1.6+10.32*sin(a),2.44)
# Hollow winding drum. The stationary drive can sits inside its lower end.
spool=part('Takeup','收片轴',63,23,0)
mx=32.8
ring(spool,blk,mx,-2.66,0,8.47,7.28,32.22,'Y')
ring(spool,dark,mx,-18.57,0,8.71,7.28,.69,'Y')
disk(spool,dark,mx,13.89,0,9.03,1.16,'Y',.18)
disk(spool,blk,mx,13.89,0,8.21,1.48,'Y',.086)
disk(spool,blk,mx,13.89,0,4.11,3.81,'Y',.2)
box(spool,steel,mx,13.89,0,1.16,3.89,5)
plate(spool,ink,arc(mx,0,8.73,-2.44,-2.19,9)+arc(mx,0,8.48,-2.19,-2.44,9),-4,26,.071,axis='Y')
motor=part('DriveMotor','卷片马达、安装座与引线',63,-5,0)
zinc=finish('PassivatedSteel','b7b47e',.77,.34)
# Two pressed flats, a crimped lid and a shallow bearing boss.
can=arc(mx,0,6.94,-.97,.97,40)+arc(mx,0,6.94,pi-.97,pi+.97,40)
plate(motor,zinc,can,-12.09,13.86,.31,axis='Y',name='Pressed motor shell')
plate(motor,dark,can,-5.18,.15,.048,axis='Y')
plate(motor,zinc,can,-5,.27,.096,axis='Y',name='Motor end cap')
lathe(motor,zinc,mx,-4.89,0,[(0,0),(2.97,0),(2.59,.16),(2.46,.29),(2.46,.71),(2.31,.86),(0,.86)],64,'Y')
ring(motor,steel,mx,-4.02,0,1.07,.69,.09,'Y')
disk(motor,chrome,mx,-3.96,0,.67,.22,'Y',.042)
for sign in [-1,1]:
    plate(motor,ink,rect(0,-6.37,1.49,.76,.2),mx+sign*6.92,.078,.029,axis='X')
    box(motor,zinc,mx+sign*6.94,-6.18,0,.095, .33,1.09,.029)
    box(motor,zinc,mx+sign*3.55,-12.12,5.73,.17,13.12,.055,.021)
disk(motor,blk,mx,-19.47,0,7.04,1.04,'Y',.19)
ring(motor,dark,mx,-19.61,0,7.77,7.02,.53,'Y')
foot=[(23.94,-6.04),(26.09,-8.28),(39.48,-8.28),(41.72,-6.63),(41.72,7.06),(40.58,8.21),(25.01,8.21),(23.94,7.1)]
plate(motor,blk,foot,-20.51,1.06,.183,[circle(26.02,6.24,.78),circle(39.75,-6.22,.78)],axis='Y',name='Motor mounting foot')
for u,v in [(26.02,-6.24),(39.75,6.22)]:
    ring(motor,dark,u,-19.75,v,1.26,.79,.52,'Y')
    screw(motor,u,-19.47,v,'Y',r=.76)
disk(motor,steel,mx,-21.21,0,2.18,.49,'Y',.09)
disk(motor,chrome,mx,-23.17,0,.62,3.75,'Y',.07)
# Route insulated leads around the frame with rounded bends and tinned ends.
solder=finish('Solder','b9bab0',.85,.24)
maskGreen=finish('SolderMask','174631',.23,.42)
track=finish('EtchedCopper','608866',.43,.35)
ceramic=finish('Ceramic','ac8960',.22,.62)
amber=finish('Polyimide','b95d21',.4,.32)
def lead(g,m,path,r=.16):
    v=[Vector(p) for p in path]
    points=[v[0]]
    for prev,cur,nxt in zip(v,v[1:],v[2:]):
        a=cur.lerp(prev,.34);b=cur.lerp(nxt,.34)
        points.extend(a*(1-t)**2+cur*2*t*(1-t)+b*t*t for t in (0,.2,.4,.6,.8,1))
    points.append(v[-1])
    wire(g,m,points,r)
    for pt in (v[0],v[-1]):disk(g,solder,*pt,r*2.12,.37,b=.078,n=16)
def smd(g,u,v,z,sign,m=ceramic):
    box(g,m,u,v,z+sign*.14,1.22,.59,.29,.048)
    for t in [-1,1]:box(g,solder,u+t*.57,v,z+sign*.14,.32,.62,.32,.038)
def integrated(g,x,y,z,sign,n,pitch=.6):
    # Four rows of gull-wing pins, including solder pads and a pin-one dimple.
    size=n*pitch+.48
    plate(g,ink,rect(x,y,size,size,.34),z+.443*sign,.774,.127)
    # Mould seam and pin-one marker on the package.
    plate(g,blk,rect(x,y,size-.38,size-.38,.23),z+.848*sign,.064,.026)
    disk(g,steel,x-size*.36,y+size*.36,z+.881*sign,.214,.035,n=18)
    for i in range(n):
        a=(i-(n-1)/2)*pitch
        for side in [-1,1]:
            xy=[(size*.5-.09,.422),(size*.5+.34,.422),(size*.5+.47,.099),(size*.5+.84,.099)]
            for swap in (False,True):
                wire(g,solder,[(x+(a if swap else side*d),y+(side*d if swap else a),z+sign*h) for d,h in xy],.109)
                k=side*(size*.5+.71)
                box(g,brass,x+(a if swap else k),y+(k if swap else a),z+sign*.026,.27 if swap else .79,.79 if swap else .27,.044)
def socket(g,x,y,z,sign,count):
    w=count*.62+.84
    box(g,ivory,x,y,z+sign*.37,w,1.93,.72,.12)
    box(g,ink,x,y+.32,z+sign*.762,w-.67,.82,.18,.059)
    for j in range(count):
        u=x+(j-(count-1)/2)*.62
        box(g,brass,u,y-.37,z+sign*.768,.27,.51,.14)
        box(g,solder,u,y-1.01,z+sign*.12,.31,.66,.23)
for i,m in enumerate([red,blk]):
    u=35.75-5.91*i
    box(motor,brass,u,-19.75,7.02,1.07,.36,1.32,.068)
    lead(motor,m,[(u,-19.51,7.29),(u+.67,-19.48,8.79),(39.88+i,-19.5,9.05+.57*i),(42.92+i,-18.94,9.23+.54*i),(43+i*.74,-16.91,9.97)],.20)
flex=node('CartridgeFlex',part('FPC','卷片驱动柔性排线',-24,4,45))
flex.location.y=-.73
rightflex=part('ControlFlex','右侧驱动排线',59,3,19)
# Folded flex passes over the cartridge wall and terminates in two combs below the lens.
plate(flex,amber,[(-41.18,6.11),(-37.31,7.52),(-29.88,7.52),(-26.52,9.7),(-26.52,11.93),(-20.91,11.93),(-20.91,-10.69),(-10.82,-10.69),(-10.82,-14.83),(-8.94,-16.32),(-8.94,-19.98),(-28.77,-19.98),(-28.77,-15.38),(-28.77,-9.85),(-27.43,-7.99),(-27.43,1.12),(-30.31,3.14),(-36.48,3.14),(-36.48,-1.89),(-41.18,-1.89)],11.42,.217,.07,[circle(-23.55,9.53,1.08,24)])
plate(flex,amber,rect(-39.12,4.66,5.24,11.99,.73),11.61,.16,.054)
for i in range(7):
    a=-25.69+.53*i
    wire(flex,foil,[(a,7.11,11.547),(a,-14.33+.09*i,11.547),(a+4,-19.49+.59*i,11.547),(-9.53,-19.49+.59*i,11.547)],.072)
for j in range(4):
    for i in range(2):disk(flex,brass,-40.32+i*2.43,1.16+j*2.48,11.738,.773,.093,n=20)
for u,v,n in [(-20.6,-19.01,14),(-16.24,-11.72,12)]:
    box(flex,ink,u,v,11.59,n*.72+.33,1.89,.16,.05)
    for j in range(n):
        t=u+(j-(n-1)/2)*.72
        box(flex,solder,t,v,11.766,.381,1.58,.19,.043)
        box(flex,brass,t,v+.8,11.722,.32,.65,.07)
# Exposed solder tabs and the folded amber contact extension at the base.
for i in range(5):
    x=-26.41+i*.56
    wire(flex,foil,[(-38.91,6.94-i*.5,11.55),(x-2.53,6.94-i*.5,11.55),(x,4.41-i*.5,11.55),(x,-7.83,11.55)],.079)
plate(flex,amber,[(-28.65,-14.71),(-25.78,-14.71),(-25.78,-20.29),(-24.36,-21.56),(-19.55,-21.56),(-19.55,-22.39),(-26.43,-22.39),(-28.65,-20.26)],11.68,.19,.052)
for i in range(2):
    ring(flex,brass,-27.13,-18.34,11.82+i*.092,1.21-i*.27,.81-i*.12,.111,n=28)
    box(flex,solder,-28.04+1.39*i,-11.6,11.71,.69,2.08,.26,.051)
controller=part('ControllerPCB','驱动板',38,3,12)
plate(controller,maskGreen,[(20.3,-19.47),(42.4,-19.47),(44.8,-16.87),(44.8,10.3),(41.87,13.16),(25.13,13.16),(25.13,6.67),(20.3,2.81)],10.54,.68,.14,[circle(42.7,8.61,1,24),circle(22.47,-17.53,.91,24)])
for u,v in [(42.7,8.61),(22.47,-17.53)]:
    for sign in [-1,1]:ring(controller,brass,u,v,10.54+.35*sign,1.37,1,.047,n=28)
for i in range(12):
    u=21.3+i*.59
    wire(controller,track,[(u,-15.8,10.92),(u,-9.41,10.92),(u+6.81,-2.22,10.92),(u+6.81,10.3,10.92)],.061)
    if i%2:disk(controller,brass,u,-15.81,10.95,.191,.09,n=12)
integrated(controller,30.03,-4.61,10.89,1,12)
integrated(controller,29.63,6.65,10.19,-1,8,.58)
integrated(controller,29.11,5.08,10.89,1,7,.53)
for j in range(6):
    x=27.61+j*.59
    wire(controller,track,[(x,2.86,10.91),(x,1.88,10.91),(x-.58,1.3,10.91),(x-.58,.11,10.91)],.054)
    ring(controller,brass,x-.58,.11,10.941,.163,.078,.052,n=14)
for k in range(8):
    u=36.18+k*.58
    h=3.93-k*.46
    wire(controller,track,[(u,11.38,10.926),(u,h,10.926),(u-4,h-4,10.926),(u-4,-9.24,10.926),(u-2.61,-10.63,10.926)],.056)
    ring(controller,brass,u-2.61,-10.63,10.947,.179,.093,.064,n=16)
    box(controller,solder,u,11.53,10.987,.289,1.4,.17,.038)
for j in range(5):smd(controller,23.22,-10.79-j*1.14,10.89,1,ink if j%2 else ceramic)
socket(controller,30.51,11.67,10.89,1,12)
socket(controller,35.68,-16.98,10.19,-1,14)
for u,v in [(22.21,-5.9),(36.46,-5.9),(33.17,4.21),(37.82,-14.88)]:
    for i in range(4):smd(controller,u,v+i*1.09,10.89,1,ceramic if i%3 else blk)
for i in range(9):smd(controller,41.14,-11.34+i*1.56,10.19,-1,ink if i%2 else ceramic)
plate(rightflex,amber,[(33.48,11.78),(40.83,11.78),(40.83,4.63),(45.64,1.09),(45.64,-14.89),(42.64,-17.99),(29.18,-17.99),(29.18,-12.86),(37.96,-12.86),(37.96,1.02),(33.48,4.95)],11.11,.2,.062,[circle(39.47,-15.71,.93,24)])
for i in range(10):
    a=38.53+i*.55
    wire(rightflex,foil,[(34.27+i*.55,11.41,11.246),(34.27+i*.55,5.39,11.246),(a,.83,11.246),(a,-12.08,11.246)],.079)
    box(rightflex,brass,30.21+i*.66,-16.97,11.283,.38,1.62,.086)
ring(rightflex,brass,39.47,-15.71,11.264,1.35,.953,.082,n=32)
screw(rightflex,39.47,-15.71,11.387,r=.713)
# Key contacts and rear-facing signal board lie above the light seal, clear of the film path.
rearPCB=part('RearPCB','机背测光与按键电路板',1,17,-37)
plate(rearPCB,maskGreen,[(-22.21,23.35),(-15.24,20.36),(1.14,20.16),(5.1,17.98),(13.83,17.98),(13.83,26.33),(25.4,26.33),(25.4,18.09),(44.26,18.09),(45.64,19.58),(45.64,26.4),(44.09,27.84),(-22.21,27.84)],-12.031,.427,.074,[circle(43.41,25.83,.69,18),circle(-15.48,21.94,.61,18)])
for u,v in [(43.41,25.83),(-15.48,21.94)]:
    ring(rearPCB,brass,u,v,-12.291,1.11,.675,.075,n=24)
    screw(rearPCB,u,v,-12.384,sign=-1,r=.658)
for u,v in [(-19.12,24.3),(0,24.28),(36.13,23.13)]:
    ring(rearPCB,brass,u,v,-12.291,2.43,1.97,.068,n=40)
    disk(rearPCB,dark,u,v,-12.373,1.97,.131,b=.061)
    lathe(rearPCB,solder,u,v,-12.39,[(1.84,0),(1.8,-.09),(1.12,-.27),(0,-.35),(0,0)],36)
    for d in [-1,1]:box(rearPCB,brass,u+2.34*d,v,-12.287,1.08,.7,.046)
integrated(rearPCB,-9.23,24.05,-12.255,-1,7,.57)
integrated(rearPCB,29.74,22.74,-12.255,-1,8,.56)
socket(rearPCB,8.16,24.77,-12.26,-1,13)
for u,v in [(-13.86,23.35),(-4.58,21.47),(39.93,19.57),(42.93,19.57)]:
    for j in range(4):smd(rearPCB,u,v+1.013*j,-12.263,-1,ceramic if j%2 else ink)
for j in range(5):
    h=18.37+j*.52
    wire(rearPCB,track,[(4.18,h,-12.26),(10.84,h,-12.26),(12.74,h+1.78,-12.26),(12.74,23.11,-12.26)],.061)
    disk(rearPCB,brass,4.18,h,-12.28,.169,.043,n=12)
    box(rearPCB,brass,38.16+j*1.21,27.21,-12.29,.79,.72,.074)
# Flexible return across the upper shoulder, turned down to the rear socket.
returnFlex=part('DisplayRibbon','显示排线',11,23,-23)
bend=[(5.76,27.49),(10.88,27.49)]+arc(10.88,25.58,1.91,pi/2,0,13)[1:]+[(12.79,24.93),(12.6,24.93)]+arc(10.88,25.58,1.72,0,pi/2,13)+[(5.76,27.3)]
plate(returnFlex,amber,bend,8.13,8.2,.059,axis='X')
for i in range(12):
    u=4.51+i*.655
    wire(returnFlex,foil,[(u,27.51,-5.98)]+[(u,v,-w) for w,v in arc(10.88,25.58,1.942,pi/2,0,13)]+[(u,25.14,-12.822)],.069)
harness=part('Wiring','镜筒与驱动线束',-11,-11,36)
for i,m in enumerate([blk,jade,ivory]):
    k=i*.46
    lead(harness,m,[(-22.5+k,-10.61,9),(-23.31+k,-13.07,11.84),(-21.67+k,-16.26,12.14),(-12.65+k,-16.11-k,12.09),(-8.12,-20.73-k,12.05),(1.67,-21.68-k,11.89),(5.41+k,-18.62,11.91),(7.31+k,-14.58,10.44),(10.66+k,-10.52,8.78)],.169)
for i,m in enumerate([red,blk]):
    lead(harness,m,[(37.88+i*.47,-16.68,11.48),(41.22+i*.48,-17.44,11.78),(44.31+i*.45,-13.34,11.77),(44.42+i*.51,4.98,11.69),(43.81+i*.46,11.57,11.65),(44.47+i*.54,16.46,5.75),(44.31+i*.47,18.92,1.13)],.188)
for u in [-13.83,-11.64]:box(harness,ink,u,-16.55,12.31,.73,2.41,.29,.087)
bridge=part('Carrier','镜筒导轨与支架',0,-4,28)
for x,y,w,h in [(1,12,43,3),(6,-18.91,48,5),(26,-7,5,24),(-19,-4,3,30)]:
    if w>h:
        slots=[rect(x+t*w*.235,y,w*.26,h*.45,h*.19,5) for t in [-1,1]]
    else:
        slots=[rect(x,y+t*h*.235,w*.42,h*.26,w*.17,5) for t in [-1,1]]
    plate(bridge,steel,rect(x,y,w,h,.89),10.44,.96,.16,slots)
    for a in [-1,1]:screw(bridge,x+a*(w/2-1.6),y+a*(h/2-1.52),11)
for u in [-18.52,25.9]:
    disk(bridge,chrome,u,-3.37,9.21,.62,27.6,'Y',.12,32)
    for v in [-15.67,6.94]:
        disk(bridge,brass,u,v,9.21,1.06,2.09,'Y',.15,28)
        box(bridge,steel,u+1.21,v,9.21,2.41,2.07,1.15,.12)
for u in [-9.49,11.13]:
    plate(bridge,chrome,rect(u,-8.32,8.91,4.34,.67),-18.51,.42,.06,[circle(u,-8.32,1.12,28)],'Y')
worm=part('Helix','镜筒进给丝杆及支承座',-6,-16,29)
for xx in [-22.1,-1.98]:
    plate(worm,steel,rect(-10,-13,4.68,4.79,.65),xx,1.21,.13,[circle(-10,-13,1.26,32)],axis='X')
    disk(worm,brass,xx,-13,10,1.32,1.55,'X',.12,32)
disk(worm,steel,-12,-13,10,1.11,19,'X')
wire(worm,chrome,[(-21+i*.054,-13+1.12*cos(i*.44),10+1.12*sin(i*.44)) for i in range(332)],.14)
finder=part('Finder','取景器棱镜',-4,21,14)
prism=finish('Prism','9cb9d3',.36,.086,.6)
# Bevelled blocks along the folded finder path and a separate AF baseline.
def finderLens(group,u,v,depth,r,axis):
    lathe(group,prism,u,v,depth,[(0,-.45),(.53*r,-.41),(.85*r,-.3),(r,-.18),(r,.25),(.83*r,.44),(.5*r,.63),(0,.69)],48,axis)
    ring(group,dark,u,v,depth,r+.28,r-.04,.62,axis,48)
prism2=part('ReturnPrism','取景折返直角棱镜',5,21,-12)
frame=part('FinderFrame','取景器遮光框与压簧',0,8,0)
plate(finder,prism,[(-6.33,-4.9),(2.27,-4.9),(2.27,1.1),(-6.33,9.67)],22.13,8.28,.19,axis='Y')
plate(prism2,prism,[(4.45,1.32),(13.99,1.32),(22.14,9.76),(4.45,9.76)],22.13,8.3,.22,axis='Y')
plate(frame,ink,[(-7,-11),(3,-11),(3,.65),(23,.65),(23,13.1),(13,13.1),(13,10.54),(-7,10.54)],17.44,.63,.16,axis='Y')
for u,d in [(-6,9),(21,9),(-6,-8)]:
    disk(frame,steel,u,22,-d,.55,9.15,'Y',.1,24)
    screw(frame,u,26.65,-d,'Y',r=.68)
finderLens(finder,-2,22.13,9.4,3.78,'Z')
finderLens(finder,-2,22.13,6.2,3.51,'Z')
finderLens(prism2,3.34,22.13,-5.54,3.87,'X')
finderLens(prism2,18.12,22.13,-11.41,3.82,'Z')
# Folded-path finder. Leave the objective, the side relay and ocular unobstructed.
housing=part('FinderHousing','取景器注塑壳',0,32,0)
plate(housing,blk,[(-7.13,-11.4),(3.49,-11.4),(3.49,.36),(14.89,.36),(23.62,9.11),(23.62,12.89),(12.84,12.89),(12.84,10.69),(-7.13,10.69)],26.68,.74,.093,
    [rect(-1.98,1.27,7.55,8.91,.56),rect(9.37,5.66,9.98,7.26,.42),rect(-1.97,-8.13,7.44,3.11,.29)],axis='Y')
for u,v,w,d in [(-6.76,-.46,.71,20.71),(3.02,5.01,.69,10.97),(3.01,-9.84,.82,1.25),(3.21,-.73,1.13,1.21),(8.47,-1.01,11.83,.65),(3.25,-10.19,19.11,.63),(23.12,-11.23,.76,3.2),(13.3,-11.86,.63,2.88)]:
    box(housing,blk,u,22,v,w,8.87,d,.137)
for u,v in [(-6.35,9.44),(-6.39,-9.02),(2.86,9.34),(13.41,-10.62),(22.67,-11.73)]:
    ring(housing,ink,u,22.27,v,.74,.46,9.43,'Y',32)
    screw(housing,u,27.08,v,'Y',r=.51)
objective=part('FinderObjective','取景物镜与矩形压框',-5,18,32)
plate(objective,blk,rect(-1.91,22.19,10.39,9.49,.68),10.96,1.49,.13,[rect(-1.91,22.19,9.24,7.32,1.83)])
plate(objective,prism,rect(-1.91,22.19,9.22,7.29,1.78),11.19,.69,.29)
for u in [-6.64,2.77]:box(objective,steel,u,22.21,11.71,.29,3.82,.27,.068)
clamp=part('PrismClip','棱镜固定簧片',-5,42,3)
def rotated(w,h):
    return [(-2+.8*a-.6*b,1.45+.6*a+.8*b) for a,b in rect(0,0,w,h,.18)]
plate(clamp,steel,rotated(6.69,4.18),27.28,.29,.056,[rotated(4.88,2.45)],'Y')
for u,v in [(-4.74,.61),(.73,-3.51)]:
    box(clamp,chrome,u,27.24,v,1.53,.19,1.85,.074)
    box(clamp,steel,u,26.55,v,1.52,1.37,.24,.06)
shade=part('PrismHood','折返棱镜遮光罩',13,29,-15)
plate(shade,ink,[(4.13,1.3),(14.39,1.3),(23.29,9.97),(22.93,12.1),(14.16,12.1),(12.82,10.16),(4.13,10.16)],27.27,.37,.088,[rect(7.6,5.31,2.77,2.69,.24)],'Y')
plate(shade,blk,[(14.11,1.58),(14.65,1.04),(23.55,9.71),(23.03,10.24)],22.3,9.21,.12,axis='Y')
for j in range(4):box(shade,blk,14+j*1.85,26.94,-10.99,.71,.83,1.32,.12)
forkClip=part('FinderBridge','目镜定位叉簧',8,40,-8)
plate(forkClip,chrome,[(3.58,.65),(11.58,.65),(11.58,2.52),(6.68,2.52),(6.68,3.32),(9.75,3.32),(9.75,7.38),(6.53,7.38),(6.53,8.65),(10.14,8.65),(10.14,10.06),(3.58,10.06)],27.63,.24,.066,[rect(7.6,5.31,2.85,2.84,.16),rect(5.07,1.59,1.23,.9,.11),rect(9.87,1.59,1.32,.92,.11)],'Y')
ribbon=part('FinderFlex','取景显示排线',-16,30,9)
plate(ribbon,copper,[(3.72,-.66),(8.15,-.66),(8.15,1.87),(6.06,1.87),(6.06,3.28),(3.72,3.28)],27.91,.11,.036,axis='Y')
for j in range(6):
    wire(ribbon,foil,[(4.16+j*.26,27.99,-3.18),(4.16+j*.26,27.99,-.23+j*.09),(7.99,27.99,-.23+j*.09)],.051)
wire(ribbon,ivory,[(-6.89,19.61,9.62),(-8,20.17,9.84),(-10.3,25.69,9.84),(-12,26.49,8.86),(-13.74,26.74,5.38),(-18.9,26.79,4.81),(-21.26,26.73,5.76)],.163)
af=part('Rangefinder','双窗测距模组',-21,21,20)
plate(af,dark,rect(-15.18,21.86,16.52,8.45,.94),6.91,8.2,.39)
for xx in afCenters:
    ring(af,rimcoat,xx,21.55,11.37,2.55,2.22,.69)
    lathe(af,rimcoat,xx,21.55,11,[(0,.13),(2.2,.13),(2.19,.24),(1.68,.49),(1.11,.66),(.56,.74),(0,.77)],64)
    disk(af,blk,xx,21.55,11.06,2.36,.11)
    screw(af,xx,21.55,2.79,sign=-1)
flash=part('FlashModule','闪光灯反光杯与支架',27,22,10)
plate(flash,steel,rect(33.97,22.47,21.81,8.91,.92),6.35,9.2,.29,[rect(33.97,22.47,19.92,7.28,.57)])
for i in range(9):
    v=i/8
    box(flash,chrome,34,22.45+3.36*cos(v*pi),10.85-4.82*sin(v*pi),20.18,1.29,1.51,.34)
ignition=part('FlashPCB','闪光升压板与触发变压器',31,18,-10)
plate(ignition,jade,rect(35.34,22.09,20.63,10.11,1.08),.58,.66,.12,[circle(43.82,18.98,.83,16)])
box(ignition,blk,30,22,-.43,6.31,7.89,1.38,.18)
for i in range(13):disk(ignition,copper,28.31+i*.29,22,1.78,2.3,.245,'X',.055,24)
for i in range(6):
    box(ignition,steel,34.93+i*1.48,24.13,1.1,.92,2.42,.48,.1)
    box(ignition,dark,34.93+i*1.48,24.13,1.29,.97,1.53,.38,.07)
    box(ignition,brass,34.93+i*1.48,18.51,1.04,.73,1.59,.24,.09)

cap=part('Capacitor','闪光储能电容',30,20,-32)
disk(cap,blk,31,21,-6,5,24,'X',.32)
for xx in [21,23,39,41]:disk(cap,chrome,xx,21,-6,5.07,.7,'X')
tube=part('Xenon','氙气管与触发电极',29,27,22)
disk(tube,ivory,34,22.47,10.48,.79,18.64,'X',.19,36)
disk(tube,glass,34,22.47,10.48,1.09,19.76,'X',.15,40)
for xx in [24.83,43.23]:
    disk(tube,steel,xx,22.47,10.48,1.25,1.27,'X',.13,24)
    wire(tube,brass,[(xx,22.47,10.48),(xx,22.47,8.44),(xx,20.15,7.5),(xx,20.15,2.1)],.22)
for i,m in enumerate([red,blk]):wire(flash,m,[(43,20+i*2,-6),(45,20+i*2,-2),(44,20+i*2,8),(40,21+i*2,12)],.34)
# Main board, mezzanine, pads and two ribbon connectors, left of the lens.
pcb=node('MainBoard',part('PCB','主电路板与排线插座',-23,14,1))
pcb.location.x=2.95
plate(pcb,jade,[(-24.1,-13),(-17,-13),(-17,9),(-14,11),(-14,14),(-24.1,14)],7.23,.67,.15,[circle(-22.84,12,.87,16),circle(-19,-11,.81,16)])
plate(pcb,jade,[(-24.32,-8.565),(2.8,-8.565),(2.8,1.765),(-21.62,1.765),(-21.62,-4.77)],14.29,.73,.097,axis='Y')
for i in range(16):
    u=-23.9+i*.425
    box(pcb,brass,u,8.21,7.66,.28,4.42,.12)
    box(pcb,chrome,u,6.02,7.84,.28,.92,.36)
    box(pcb,brass,-23.01+i*1.17,14.69,6.24,.69,.14,2.28)
# Populate both legs of the L-shaped board. Local XY here follows the shelf.
shelf=node('LogicShelf',pcb,(0,14.655,0))
shelf.rotation_euler.x=-pi/2
for u,n in [(-18.44,7),(-11.28,8),(-4.21,6)]:
    integrated(shelf,u,12.97,0,1,n,.519)
    for j in range(3):
        x=u+(j-1)*.93
        wire(shelf,track,[(x,10.76,.018),(x,10.21,.018),(x-.59,9.62,.018),(x-.59,7.13,.018)],.055)
        ring(shelf,brass,x-.59,7.13,.046,.153,.078,.055,n=12)
for u in [-14.98,-7.57,.19]:
    for j in range(4):smd(shelf,u,10.99+j*1.28,0,1,ceramic if j%3 else ink)
for j in range(6):smd(pcb,-18.48,-1.73-j*1.26,7.58,1,ink if j%2 else ceramic)
for v in [5.7,2.76]:
    box(pcb,brass,-20.49,v,8.17,7.18,2.31,1.43,.17)
    box(pcb,blk,-20.49,v,8.91,6.91,1.35,.12)
    for j in range(14):box(pcb,foil,-23.64+j*.49,v,9,.23,1.12,.16)
box(pcb,ivory,-22.34,-5.29,8.33,4.5,8.12,1.61,.22)
for j in range(10):
    box(pcb,brass,-22.35,-8.65+j*.72,9.26,2.63,.36,.34)
    box(pcb,steel,-24.16,-8.65+j*.72,7.91,.79,.42,.83)
for u,v in [(-22.84,12),(-19,-11)]:
    ring(pcb,brass,u,v,7.64,1.44,.84,.17,n=24)
    screw(pcb,u,v,7.82)
integrated(pcb,-20.57,-4.17,6.89,-1,6,.548)
for j in range(5):
    smd(pcb,-18.63,1.13+j*1.16,6.89,-1)
    smd(pcb,-22.21,1.13+j*1.16,6.89,-1,blk)
coil=part('Actuator','快门电磁驱动线圈',10,-4,30)
disk(coil,steel,12,-6,6,3.29,6.62,b=.19)
for i in range(16):ring(coil,foil,12,-6,3.4+i*.34,3.55,3.23,.306,n=36)
for zz in [2.97,9.12]:ring(coil,dark,12,-6,zz,3.81,2.42,.57,n=40)
disk(coil,brass,12,-6,9.52,1.96,.56,b=.13)
for i in range(2):wire(coil,copper,[(15,-7,4+i),(17,-9,4+i),(17,-13,7+i),(12,-15,8+i)],.21)
# Pivoted steel linkage and sprung rack beside the rotating lens cover.
link=part('Linkage','保护盖连杆、滑轨与回位簧',26,6,12)
disk(link,chrome,19.06,-3.39,7.61,.77,34.22,'Y',.14)
for v in [-18.42,8.6,11.28]:
    disk(link,steel,19.06,v,7.61,2.2,1.26,'Y',.16)
    disk(link,brass,19.06,v+.8,7.61,1.61,.38,'Y',.08)
wire(link,steel,[(19.06+1.29*cos(j*.4),-16.41+j*.048,7.61+1.29*sin(j*.4)) for j in range(181)],.21)
plate(link,steel,[(17.5,9),(20,10),(22.55,7),(22,-3),(24,-10),(22,-16),(18,-16),(17,-13),(20,-9),(19,-5)],9.02,.84,.18)
plate(link,chrome,[(18.21,9),(20.49,9),(20.4,12.53),(-6,13.64),(-9,11.71),(-5,10.81),(16.68,11.13)],9.67,.52,.12,[rect(7.57,12.14,13.7,.69,.31)])
for u,v in [(19,9),(20.88,3),(21.4,-5.3),(21.82,-10),(19.44,-14.45),(-5.4,12.17)]:
    disk(link,brass,u,v,9.67,.94,.71,b=.12,n=24)
    screw(link,u,v,10.04,r=.61)
# Slotted return below the lens.
plate(link,steel,[(-10.81,-11.84),(-3.38,-11.84),(-2.02,-14.01),(14.33,-14.01),(17.13,-11.43),(17.13,-18.81),(16.81,-20.52),(-8.55,-20.52),(-10.81,-18.26)],11.72,.56,.116,[circle(-8.49,-13.48,.89),circle(-5.61,-13.48,.89),rect(1.13,-18.08,13.03,1.03,.51)],name='Lower cover guide')
for u in [-8.49,-5.61]:ring(link,chrome,u,-13.48,12.08,1.19,.89,.23)
train=part('Transport','卷片齿轮系与离合器',63,-33,0)
deck=part('BearingPlate','传动桥板与轴承',63,-17,0)
axes=[(20.1,6.6,14),(26.78,6.6,23),(34.01,6.6,17),(39.8,3,21),(32.8,0,19),(26.11,-2.41,19),(20.9,-7,19),(39.91,-7.91,21)]
for j,(u,v,n) in enumerate(axes):
    r=n*.18
    level=-25.09+(.99 if j>3 else 0)
    teeth=[(u+(r+h)*cos((k+t)*tau/n),-v+(r+h)*sin((k+t)*tau/n)) for k in range(n) for t,h in [(0,-.31),(.18,.29),(.53,.29),(.71,-.31)]]
    holes=[circle(u,-v,.7,16)]+[circle(u+r*.58*cos(a*tau/5),-v+r*.58*sin(a*tau/5),r*.146,10) for a in range(5)]
    pinion=node('Pinion'+str(j),train)
    plate(pinion,[steel,brass,dark,steel][j%4],teeth,level,.83,.036,holes,axis='Y')
    if j!=4:disk(train,chrome,u,-25.21,v,.63,5.38,'Y',.085,16)
    ring(pinion,brass,u,level+.56,v,r*.46,.69,.67,'Y',28)
    if j%2:disk(pinion,dark,u,level-.82,v,r*.63,.78,'Y',.11,28)
    ring(deck,brass,u,-22.99,v,1.28,.68,.41,'Y',24)
    if j!=4:screw(deck,u,-22.73,v,'Y',r=.64)
plate(train,steel,rect(30.97,0,27.63,23.43,2.51),-27.47,.71,.14,axis='Y')
plate(deck,steel,[(18,-9.11),(33,-9.11),(35,-10.56),(43.31,-7),(43.31,9.1),(33,9.1),(30,5.21),(18,9.54)],-23.28,.47,.1,[circle(u,-v,.76,18) for u,v,n in axes]+[rect(29.97,-3.16,10.63,2.55,1.24)],axis='Y')
for u,v in [(19,-8),(41,6),(28,9)]:
    disk(train,steel,u,-25.31,v,1.08,4.21,'Y',.09,20)
    screw(train,u,-27.86,v,'Y',-1)
# Film metering sprocket and roller sit just off the film gate.
meter=part('Sprocket','计长齿轮与导片轴',19,0,-45)
disk(meter,blk,24.5,-4,-8.56,1.2,34.63,'Y',.16,36)
for yy in [11.43,-19.04]:
    disk(meter,blk,24.5,yy,-8.56,2.32,2.06,'Y',.19,32)
    for j in range(4):
        a=j*pi/2
        disk(meter,chrome,24.5+2.39*cos(a),yy,-8.34+2.39*sin(a),.469,1.49,'Y',.11,14)
for yy in [9.67,-17.27]:disk(meter,ink,24.5,yy,-8.56,1.77,.75,'Y',.14,32)
# Perforated stamped lens carriage, light seals and registration pins.
mount=part('LensMount','镜头安装板与定位柱',0,0,-2)
plate(mount,steel,[(-13,9.97),(-11,12),(11.88,12),(16.91,8.21),(16.91,-10.47),(14.82,-12.69),(-11.28,-12.69),(-13,-10.38)],2.98,.72,.129,
    [circle(-.5,-1.6,9.62,96),circle(12,-6,3.85,40),rect(10.84,6.66,7.12,2.48,1.16),rect(-5.93,9.88,8.76,1.41,.65)])
ring(mount,blk,-.5,-1.6,3.41,10.47,9.54,.34,n=96)
for u,v in [(-10.78,7.47),(14.73,3.43),(-10.78,-10.54),(6.25,-10.65)]:
    disk(mount,brass,u,v,4.39,1.06,2.84,b=.09,n=28)
    screw(mount,u,v,5.91,r=.93)
# Lanyard eye on the hinge end.
plate(base,steel,rect(-6.26,-26.19,5.16,2.64,.72),-49.52,.23,.066,[rect(-6.26,-26.19,3.96,1.71,.51)],'X')
plate(base,blk,rect(-6.26,-26.19,3.87,1.68,.49),-49.54,.13,.05,axis='X')
disk(base,chrome,-49.64,-26.19,6.26,.26,1.71,'Y',.04,24)
# Small outriggers and spring contacts on the flash and finder carrier.
for u in [-4,4,11,18]:
    box(frame,steel,u,17.18,-6.23,3.47,.56,5.59,.24)
    screw(frame,u,16.81,-6.23,'Y',-1,.67)
for u in [-17.87,-15.32,-12.79]:
    box(af,brass,u,17.61,6.25,1.01,.42,3.31,.09)
# Folded flex tail of the right hand control board. The copper follows the bend.
for i in range(14):
    u=35.2+i*.38
    wire(rightflex,foil,[(u,11.14,11.33),(u,12.33,11.33),(u,12.84,11.11),(u,13.21,10.69),(u,13.31,10.15),(u,13.31,6.37)],.097)
    box(rightflex,brass,u,13.48,6.7,.24,.13,1.36)
box(rightflex,ink,37.71,13.18,5.94,6.31,.81,1.16,.15)
ring(flex,brass,-23.55,9.53,11.58,1.39,1.08,.115,n=32)
screw(flex,-23.55,9.53,11.71,r=.94)
# Authoring file keeps every fastener, editable lettering and five-segment bevels.
bpy.context.view_layer.update()
for o in sc.objects:
    if o.type=='FONT':
        bounds=[Vector(v) for v in o.bound_box]
        lo,hi=bounds[0],bounds[6]
        o.scale=(o['width_mm']/max(hi.x-lo.x,.001),o['height_mm']/max(hi.y-lo.y,.001),1)
        o.location-=o.rotation_euler.to_matrix()@Vector(((lo.x+hi.x)*o.scale.x/2,(lo.y+hi.y)*o.scale.y/2,0))
studio=bpy.data.collections.new('Studio');sc.collection.children.link(studio)
sc.world=bpy.data.worlds.new('Light tent');sc.world.color=(.23,.23,.23)
for i,(loc,energy,w,h) in enumerate([((-78,-78,106),230000,135,70),((91,-22,48),140000,27,160),((-22,72,88),250000,152,31),((14,-92,-43),48000,80,50)]):
    data=bpy.data.lights.new('Strip %d'%i,'AREA');data.energy=energy;data.shape='RECTANGLE';data.size=w;data.size_y=h
    o=bpy.data.objects.new('Softbox',data);studio.objects.link(o);o.location=loc
    o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.cameras.new('85 mm');cam.lens=85
sc.camera=bpy.data.objects.new('Product view',cam);studio.objects.link(sc.camera)
sc.camera.location=(116,-301,101);sc.camera.rotation_euler=(-sc.camera.location).to_track_quat('-Z','Y').to_euler()
sc.render.engine='CYCLES';sc.cycles.samples=24;sc.render.resolution_x=1600;sc.render.resolution_y=1200
for area in bpy.context.screen.areas if bpy.context.screen else []:
    if area.type=='VIEW_3D':
        a=area.spaces.active;a.overlay.show_overlays=False;a.region_3d.view_distance=142
        a.region_3d.view_rotation=sc.camera.rotation_euler.to_quaternion()
        a.shading.color_type='MATERIAL';a.shading.show_cavity=True
bpy.context.view_layer.update()
# Keep the native animation and the web explosion on the same local axes.
sc.frame_start=1;sc.frame_end=80;sc.render.fps=30
sc.timeline_markers.new('Assembled',frame=1);sc.timeline_markers.new('Exploded',frame=80)
for group in root.children:
    offset=Vector(group['explode'])
    if 'lensStation' in group:
        depths=[(child.matrix_world@Vector(corner)).y for child in group.children_recursive if child.type=='MESH' for corner in child.bound_box]
        offset.z=group['lensStation']*1.26+13+(min(depths)+max(depths))*.5
        group['explode']=list(offset)
    delay=18 if 'lensStation' in group else 0 if abs(offset.y)>=40 or abs(offset.z)>=60 else 9
    group['delay']=delay/75
    if offset.length==0:continue
    group.keyframe_insert(data_path='location',frame=1+delay)
    group.location=xyz(offset)
    group.keyframe_insert(data_path='location',frame=69+round(delay*.61))
    group.location=(0,0,0)
sc.camera.keyframe_insert(data_path='location',frame=1)
sc.camera.keyframe_insert(data_path='rotation_euler',frame=1)
sc.camera.location=(670,-488,361)
sc.camera.rotation_euler=(Vector((0,-13,1))-sc.camera.location).to_track_quat('-Z','Y').to_euler()
sc.camera.keyframe_insert(data_path='location',frame=80)
sc.camera.keyframe_insert(data_path='rotation_euler',frame=80)
sc.frame_set(1)
print('Authoring objects:',len(sc.objects))
bpy.ops.wm.save_as_mainfile(filepath=str(out/'TC-1.blend'),compress=True)
# Web copy: evaluate at a lower bevel resolution, batch stationary parts under
# each moving pivot, and preserve the machined corner normals and glTF extras.
for o in sc.objects:
    for mod in o.modifiers:
        if mod.type=='BEVEL':mod.segments=3 if mod.width>.135 else 1
for m in list(M.values()):

    for link in list(m.node_tree.links):
        if link.to_socket.name=='Normal':m.node_tree.links.remove(link)
print("Evaluating")
deps=bpy.context.evaluated_depsgraph_get()
batches=defaultdict(list);originals=[]
for o in list(sc.objects):
    if o.type not in ['MESH','FONT']:continue
    originals.append(o)
    ev=o.evaluated_get(deps);me=ev.to_mesh()
    transform=o.matrix_local;normal=transform.to_3x3().inverted_safe().transposed()
    batches[o.parent,me.materials[0]].append(([transform@v.co for v in me.vertices],[p.vertices[:] for p in me.polygons],[(normal@v.vector).normalized() for v in me.corner_normals]))
    ev.to_mesh_clear()
print("Batched",len(originals))
for o in sc.objects:o.select_set(o.type=="EMPTY")
for (g,m),pieces in batches.items():
    vs=[];fs=[];ns=[]
    for v,f,n in pieces:
        k=len(vs);vs.extend(v);ns.extend(n)
        fs.extend([tuple(i+k for i in face) for face in f])
    me=bpy.data.meshes.new(g.name+'_'+m.name)
    me.from_pydata(vs,[],fs);me.materials.append(m);me.shade_smooth();me.normals_split_custom_set(ns)
    o=bpy.data.objects.new(me.name,me);sc.collection.objects.link(o);o.parent=g;o.select_set(True)
root.scale=(.001,)*3
sc.unit_settings.scale_length=1
bpy.context.view_layer.update()
print('Export batches:',len(batches))
bpy.ops.export_scene.gltf(filepath=str(out/'TC-1.glb'),export_format='GLB',use_selection=True,export_extras=True,export_animations=False,export_yup=True,export_texcoords=False,export_cameras=False,export_lights=False)
