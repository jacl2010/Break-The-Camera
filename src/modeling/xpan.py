"""Hasselblad XPan (1998). Blender 4.5, millimetres, +Z towards subject.
Evidence and estimation limits: specs/XPan-references.md.
"""
from camera_mesh import *

root.name='XPAN'
x,y,seat=5,-9,23
coat=finish('PanTitanium','514e50',.56,.47)
anod=finish('Barrel','1c1c20',.6,.38)
satin=finish('Satin','a8a6a3',.87,.31)
rim=finish('Edge','333439',.7,.32)
jet=finish('Flock','080809',.08,.73)
green=finish('Board','115344',.26,.43)
amber=finish('Amber','e17b34',.4,.4)
orange=finish('Scale','f17745',.08,.54)
yellow=finish('Yellow','ffbd41',.12,.5)
mint=finish('DX','72dc77',.12,.45)
purple=finish('Violet','805295',.15,.47)
sky=finish('Sky','46a8b9',.18,.45)
violet=finish('Finder','261e33',.44,.115)
opal=finish('Opal','adb4b4',.24,.36)
def unit(name,title,layer,end,internal=False):
    g=part(name,title,*end)
    g['layer']=list(map(float,layer))
    if internal:g['internal']=True
    return g
def inside(name,title,layer,end):return unit(name,title,layer,end,True)
def ribs(g,m,u,v,z,r,d,n,axis='Z',depth=.25,gap=0):
    pts=[];fs=[]
    for i in range(n):
        a=i*tau/n
        if gap and sin(a)>cos(gap):continue
        if g.name.startswith('Focus') and cos(a*4)<-.91:continue
        if g.name.endswith('Index') and (abs(cos(a))<.69 or abs(a-2.659)<.08):continue
        k=len(pts)
        for t in [-d/2,d/2]:
            for j,h in [(-.46,-.1),(-.24,depth),(.24,depth),(.46,-.1)]:
                b=a+j*tau/n
                xx,yy,zz=orient(((r+h)*cos(b),(r+h)*sin(b),t),axis)
                pts.append((u+xx,v+yy,z+zz))
        fs.extend(tuple(k+i for i in f) for f in [(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    make(g,m,pts,fs)

# A1. Rolled ends, two shoulder heights and open viewfinder apertures.
outline=rect(0,1,162,36,12,15)
# F1: die-cast bridge. The emulsion plane and both film wells stay open.
cast=finish('DieCast','514f4d',.73,.48)
land=finish('Machined','bdb9b2',.86,.34)
ch=inside('Chassis','铝压铸中框与安装座',(0,0,0),(0,0,0))
for h in [16,-35]:
    sign=1 if h>0 else -1
    holes=[circle(39.7,-6.95,8.54),circle(63,1,12.8),circle(-63,0,11.2),
           rect(-9,1.7,42,20,2.7),rect(21,2.6,12,18,2.1),rect(-40,3.7,11,14,2.3)]
    seats=[(-49,-9.5),(-48,10),(31,-10),(49,9.5),(49,-9.5)]
    outlineCh=rect(0,-.25,155,32,9)
    if h>0:
        # Relief under the flexible printed circuit and beside the battery cutout.
        outlineCh=[pt for pt in outlineCh if pt[1]>0 or (pt[0]<0 and pt[1]>=-12)]
        outlineCh+=[(-67,-12),(-31,-12),(-28,-16.25)]+arc(68.5,-7.25,9,1.5*pi,tau,7)
    plate(ch,cast,outlineCh,h,1.68,.17,holes+[circle(a,-z,.91,24) for a,z in seats],'Y')
    for a,z in seats:
        ring(ch,cast,a,h-sign*1.8,z,2.09,.86,2.32,'Y',32)
        ring(ch,land,a,h+sign*.91,z,1.64,.87,.19,'Y',32)
    # Flanges along the long sides and triangular returns at the uprights.
    box(ch,rim,-9,h-sign*1.73,-11.76,77,2.24,1.34,.26)
    for a,side in [(-47,1),(48,-1)]:
        plate(ch,cast,[(a,h),(a+side*7.8,h),(a+side*1.8,h-sign*6.8),(a,h-sign*6.8)],-8.6,1.36,.15)
for a in [-48,48]:
    plate(ch,cast,rect(0,-9.5,22.8,49.6,1.08),a,1.62,.21,
          [rect(1.8,-9.5,13.2,30.8,2.36)],'X')
    box(ch,cast,a,-9.5,-10.79,4.3,49.6,1.94,.32)
    box(ch,rim,a,-9.5,10.82,3.28,49.6,1.86,.21)
    for h in [-30.7,11.7]:
        ring(ch,cast,a,h,12.12,2.27,.86,2.34)
        ring(ch,land,a,h,13.26,1.84,.86,.27)
        for dv in [-2.75,2.75]:
            box(ch,cast,a,h+dv,12.14,1.04,2.55,2.3,.19)
# Lands behind the curtain carrier. No webs across the 65 mm picture area.
for a in [-42.1,29.9]:
    box(ch,cast,a,-9.5,-1.7,2.62,49.6,4.38,.39)
    for h in ([-25.6,8.3] if a<0 else [-28.2,10.2]):
        ring(ch,cast,a,h,1.03,2.34,.79,2.07)
        ring(ch,land,a,h,2.08,1.6,.79,.26)
for h in [13.94,-32.57]:
    plate(ch,cast,rect(-5.4,h,77,3.41,.82),-1.96,4.25,.19,
          [rect(u,h,w,1.36,.63) for u,w in [(-26,20),(-5.5,13),(17,16)]])
    box(ch,land,-5.4,h+(-1 if h>0 else 1)*1.5,.14,75,.46,.28,.065)
# Two small pierced lugs on the cartridge-side vertical flange (A2).
for h in [-16,-6]:
    plate(ch,cast,rect(50.23,h,6.7,4.66,.91),12.05,2,.14,[circle(51.25,h,1.09,28)])
    ring(ch,land,51.25,h,13.11,1.64,1.09,.21,n=32)
for a in [-1,1]:
    for h in [-31.8,12.7]:
        plate(ch,cast,rect(a*69.2,h,13.64,5.3,.96),9.3,3.12,.23,[circle(a*71,h,.91,28)])
        ring(ch,land,a*71,h,10.95,1.82,.9,.26,n=32)
        screw(ch,a*71,h,11.15,r=1.33)
    plate(ch,cast,rect(0,-9.46,13.75,49.72,1.77),a*77.12,1.46,.19,
          [rect(.6,h,7.66,lh,1.42) for h,lh in [(-21.87,14.66),(-.51,18.87)]],'X')
    for h in [-31.81,12.69]:
        plate(ch,cast,[(a*u,-z) for u,z in [(70.1,8.22),(73.67,8.22),(76.99,3.91),(76.99,.26),(75.29,.26)]],h,2.03,.17,axis='Y')
    box(ch,rim,a*76.54,-9.4,-5.92,1.68,49.6,2.62,.27)
def loft(g,m,rows):
    # Identical winding for every closed cross-section.
    n=len(rows[0])
    faces=[tuple(range(n)),tuple(range((len(rows)-1)*n,len(rows)*n))]
    for k in range(n,n*len(rows),n):
        for i in range(n):
            j=k+(i+1)%n
            faces.append((k+i-n,j-n,j,k+i))
    return make(g,m,[p for row in rows for p in row],faces)

def side_path(r):
    return arc(69,-5,r,-pi/2,0,18)+arc(69,7,r,0,pi/2,18)

top=unit('Crown','阶梯式钛顶盖',(0,52,0),(0,90,-9))
for a in [-1,1]:
    box(ch,rim,a*77.3,-9,0,2.4,50,18,1)
    joint=21.35 if a<0 else 16
    if a>0:box(ch,ink,76.39,-10,-11.89,1.14,50.71,9.41,.29)
    else:box(ch,ink,-74.16,-9.41,-13.97,1.36,50.64,4.51,.29)
    g=unit('Lug'+str(a),'背带耳',(a*29,0,0),(a*70,16,4))
    # Folded strap loop. The slot projects beyond the shell.
    plate(g,satin,rect(a*80.88,.58,4.24,15.9,1.48),joint-.89,1.65,.28,[rect(a*81.81,.58,1.23,12.39,.57)],'Y')
    if a<0:
        plate(g,satin,[(a*u,v) for u,v in arc(69,-5,12.42,-1.22,0,12)+arc(69,-5,11.88,0,-1.22,12)],joint-2,3.68,.16,axis='Y')
        plate(g,anod,rect(.58,joint-1.15,16.8,4.07,1.62),-80.83,.49,.14,axis='X')
    else:
        box(g,steel,79.26,joint-1.02,-.58,1.76,2.58,15.93,.38)

    # The drive dial sits in a dropped shelf. The sync side has a longer draft.
    h=31.78 if a<0 else 37.4
    slope=.044 if a<0 else .096
    rows=[]
    for v,r in [(joint,11.78),(joint+.28,12.0),((joint+h)/2,12.0)]+[(h-1.65+1.65*sin(t*pi/16),10.35+1.65*cos(t*pi/16)) for t in range(9)]:
        def end_path(radius):
            return [(a*(69+(u-69)*(1-slope*(v-joint)/12)),v,-w+max(0,-w-5)/12) for u,w in side_path(radius)]
        rows.append(end_path(r)+end_path(10.04)[::-1])
    loft(top,coat,rows)
    lip=[(u,-w) for u,_,w in end_path(10.35)]
    if a<0:
        # Short return above the hinge closes the step between the back and the high shoulder.
        plate(top,coat,[(-u,w) for u,w in side_path(11.8)[31:]+side_path(9.24)[:30:-1]],18.67,5.38,.12,axis='Y')
        # One low deck under the counter and selector, with a radiused island above it.
        plate(top,coat,lip+[(-25.9,17.35),(-25.9,-16.21)],h-.62,1.24,.08,
              [circle(-68,1,7.2),circle(-51,-6,5.25),circle(-34,-.5,5.12),rect(-51,10,10.7,10.5,1.3)],'Y')
        island=[(-24.9,-17.48),(-69,-17.48),(-71.96,-17.07),(-74.69,-15.85),(-76.16,-14.28),(-76.3,-13.55),(-75.89,-12.62)]
        island+=arc(-68,1,11.37,-2.03,.02,32)+[(-56.28,1.91),(-55.4,2.23),(-46.76,2.23),(-45.89,2.54)]
        island+=arc(-34,-.5,11.98,2.79,pi/2,24)+[(-24.9,11.48)]
        plate(top,coat,island,32.68,2.04,.66,[circle(-51,-6,5.25),circle(-34,-.5,5.12)],'Y')
    else:
        plate(top,coat,lip+[(-22.42,17.35),(-22.42,-16.21)],h-.8,1.6,.06,[circle(3,10,3.1)],'Y')
ramp=[(-26.71,31.78),(-26.18,31.87),(-25.79,32.11),(-25.42,32.62),
      (-23.53,36.58),(-23.2,37.03),(-22.74,37.32),(-22.29,37.4)]
plate(top,coat,[(-26.71,30.62),(-21.7,30.62),(-21.7,37.4)]+ramp[::-1],-.74,35.7,.07)
windows=[rect(-9,27.3,10.5,8.2,1),rect(12,27.3,17.8,9.3,1.1),rect(51,26.8,28.2,13.9,1.8)]
edge=[(-69,21.35),(-69,33.7),(-29,33.7),(-27,34),(-25,36.7),(-23,37.4),(69,37.4),(69,16),(-53,16),(-56,21.35)]
plate(top,coat,edge,16.73,2.54,.83,windows)
plate(top,coat,[(-69,21.35),(-69,31.78)]+ramp+[(69.73,37.4),(69.73,16),(-69,16)],-17.25,3.06,.73,[rect(54,26.4,18,11,1.6),circle(19,26,5.1)])
# A1 figs. 2, 07 and TX-1 top view. One continuous surround turns from the
# rear eyepiece to the sync terminal, under the narrow lip of the top cover.
trim=unit('OcularSeat','目镜座及同步插座包边',(0,52,-5),(6,70,-35))
def ocular_surround(trim):
    seatEdge=arc(19,26,6.12,-1.15,1.15,33)
    seatEdge+=[(21.25,32.25),(21.25,34.43)]+arc(22.64,34.43,1.39,pi,pi/2,9)[1:]
    seatEdge+=[(42.55,35.82),(42.55,34.75),(65.45,34.75),(65.45,35.82),
               (68.5,35.82),(68.5,16.18),(22.38,16.18)]
    seatEdge+=arc(22.38,17.31,1.13,-pi/2,-pi,8)[1:]+[(21.25,19.88)]
    syncEdge=[(7,35.82),(7,16.18)]+arc(-4.83,18.52,2.34,-pi/2,-pi,10)+arc(-4.83,33.48,2.34,pi,pi/2,10)
    # Roll the outside edges before triangulating the perforated faces. The two
    # open ends share the same profile, joined around the tapered shoulder.
    pts=[];fs=[];ends=[]
    for side,outline,holes in [
        (False,seatEdge,[rect(54,26.14,21.23,15.41,1.09),circle(30.43,19.08,1.43,40)]),
        (True,syncEdge,[circle(.24,27.16,3.4),circle(5.11,18.61,1.25,32)])]:
        depth=.93 if side else 3.92
        tangent=7 if side else 68.5
        def point(u,h,d):
            return (80.59-.096*(h-26)-d,h,-u) if side else (u,h,-22.5+d)
        # Offset the perimeter only. Machined bores stay cylindrical.
        offsets=[]
        for i,q in enumerate(outline):
            v=(Vector(q)-Vector(outline[i-1])).normalized()
            w=(Vector(outline[(i+1)%len(outline)])-Vector(q)).normalized()
            offsets.append(Vector((v.y+w.y,-v.x-w.x))/(1+v.dot(w)))
        profile=arc(.28,.28,.28,-pi/2,-pi,5)+[(0,depth)]
        upper=[];lower=[];n=len(outline)
        base=len(pts)
        for j,(inset,d) in enumerate(profile):
            start=len(pts)
            contour=[]
            for i,((u,h),normal) in enumerate(zip(outline,offsets)):
                if u==tangent:
                    (upper if h>26 else lower).append(start+i)
                else:u+=inset*normal.x
                h+=inset*normal.y
                contour.append(Vector((u,h,0)))
                pts.append(point(u,h,d))
            if j:
                for i in range(n):
                    if outline[i-1][0]==outline[i][0]==tangent:continue
                    u=start+(i-1)%n;v=start+i
                    fs.append((u-n,v-n,v,u))
            if not j:outer=contour
        ends.append(upper+lower[::-1])
        first=len(pts)
        for d,ringPoints in [(0,outer),(depth,contour)]:
            offset=start if d else base
            indices=list(range(offset,offset+n))
            for loop in holes:
                for u,h in loop:
                    indices.append(len(pts));pts.append(point(u,h,d))
            for f in geometry.tessellate_polygon([ringPoints]+[[Vector((u,h,0)) for u,h in loop] for loop in holes]):
                fs.append(tuple(indices[i] for i in f))
        stride=sum(map(len,holes))
        for loop in holes:
            for i in range(len(loop)):
                u=first+(i-1)%len(loop);v=first+i
                fs.append((u,v,v+stride,u+stride))
            first+=len(loop)
    prev,end=ends
    for j in range(1,33):
        row=end
        if j<32:
            row=list(range(len(pts),len(pts)+len(end)))
            a=j*pi/64
            for start,stop in zip(ends[0],end):
                u,h,z=pts[start]
                pts.append((u+(pts[stop][0]-u)*sin(a),h,-7+(z+7)*cos(a)))
        for i in range(len(row)):fs.append((prev[i-1],prev[i],row[i],row[i-1]))
        prev=row
    make(trim,anod,pts,fs).modifiers.new('Flat face normals','WEIGHTED_NORMAL').keep_sharp=True
ocular_surround(trim)
# Light seal beneath the return, just clear of the back as it swings out.
plate(trim,blk,arc(68.5,7,12.34,.31,pi/2,22)+[(41.4,19.34),(41.4,17.42)]+
      arc(68.5,7,10.42,pi/2,.31,22),15.7,1.04,.12,axis='Y')
ring(trim,rim,30.43,19.08,-22.24,1.39,1.06,.51)
screw(trim,30.43,19.08,-22.46,'Z',-1,1.04)
screw(top,-28,19.2,-18.83,'Z',-1,1.09)
ring(top,ivory,19,37.43,-13.1,.95,.71,.05,'Y',32)
box(top,ivory,19,37.44,-13.1,4.3,.061,.3)
# Thin outlined XPan on the right shoulder, readable from behind.
for path in [[(64,11),(62,11),(56,3),(58,3),(64,11)],[(64,3),(62,3),(56,11),(58,11),(64,3)],[(57,3),(43,3)],[(57,4.6),(57,9.5),(53,9.5),(52.3,9),(52.3,7.45),(53,7),(57,7)],[(52.5,4.6),(50,9.6),(47.5,4.6)],[(51.7,6),(48.3,6)],[(46.8,4.6),(46.8,9.5),(43,4.6),(43,9.5)]]:
    wire(top,ivory,[(u,37.417,v) for u,v in path],.205)
front=unit('Fascia','一体式前壳、两侧围及卡口弹簧',(0,0,14),(0,-86,77))
# The two returns are continuations of the same pressing. Sweep the four
# corners of each end face around the body, sharing the edges at the tangents.
shell=plate(front,coat,[(-69,-35.94),(69,-35.94),(69,15.94),(-53,15.94),(-56,21.29),(-69,21.29)],
            16.12,1.76,holes=[circle(x,y,24.24),circle(-39,13,2.08),circle(-24,-27,3.6)])
bm=bmesh.new()
bm.from_mesh(shell.data)
for side in [-1,1]:
    cap=next(f for f in bm.faces if all(abs(v.co.x-side*69)<.001 for v in f.verts))
    prev=list(cap.verts)
    bm.faces.remove(cap)
    paths=[side_path(-v.co.y-5) for v in prev]
    for j in range(1,32 if side<0 else 20):
        row=[bm.verts.new((side*path[j][0],path[j][1],v.co.z)) for v,path in zip(prev,paths)]
        for k in range(4):
            bm.faces.new((prev[k-1],prev[k],row[k],row[k-1]))
        prev=row
    bm.faces.new(prev)
assert all(e.is_manifold for e in bm.edges)
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
for e in bm.edges:e.smooth=e.calc_face_angle()<.81
for face in bm.faces:face.smooth=True
bm.to_mesh(shell.data)
bm.free()
bevel=shell.modifiers.new('Rolled shell rim','BEVEL')
bevel.width=.21;bevel.segments=5;bevel.angle_limit=.55;bevel.harden_normals=True
shell.modifiers.new('Flat face normals','WEIGHTED_NORMAL').keep_sharp=True
plate(front,rim,rect(53.4,12,34.2,3.74,.92),17.04,.2,.075)
brand=text(front,'H A S S E L B L A D',53.4,12,17.17,31.84,2.21,ivory)
brand.data.shear=.31;brand.data.offset=.028
ring(front,rim,51,-26.5,17.12,3.67,3.13,.52)
disk(front,coat,51,-26.5,17.26,3.1,.33,b=.13)
# A2: spring bridge and eyelet on the inside of the front plate.
plate(front,anod,rect(x,y,53.6,49,4.55),14.54,1.28,.18,[rect(x,y,37.6,26.5,1.7)])
for u,h in [(-16.6,7.7),(26.6,7.7),(-14.8,-26.9),(24.8,-26.9)]:
    ring(front,steel,u,h,13.8,1.82,.84,.45)
    screw(front,u,h,13.51,'Z',-1,1.29)
# G4. Viewed from behind, the long return spring sits to the left of the aperture.
plate(front,anod,rect(31.1,-9,6.72,46.2,1.23),14.67,1.09,.16,[rect(31.1,6,2.19,8.37,1.04)])
plate(front,steel,[(28.7,-30),(33.5,-30),(33.5,10.4),(35.2,12.1),(35.2,15.7),
                   (32.6,15.7),(30.2,12.9),(28.7,12.9)],13.94,.41,.084,
      [rect(31.07,6.1,2.08,6.51,1.03),rect(31.1,-19.9,1.94,10.63,.93)])
for h in [11.44,-28.89]:
    ring(front,land,31.12,h,13.61,1.47,.71,.38)
    screw(front,31.12,h,13.35,'Z',-1,1.01)
for h in [6.15,-25.73]:
    disk(front,steel,31.09,h,13.47,.81,1.21,b=.11)
    ring(front,brass,31.09,h,12.92,1.27,.72,.31)
wire(front,steel,[(31.1,-25.73,13.17),(30.37,-24.75,13.17)]+
     [(31.1-.74*cos(i*pi/4),-24+i*.073,13.18+.74*sin(i*pi/4)) for i in range(393)]+
     [(30.39,5.52,13.17),(31.1,6.15,13.17)],.119)
plate(front,cast,[(32,10),(39,10),(41,12),(40,14),(34,14),(32,13)],13.6,.54,.095)
disk(front,land,38.67,12,13.15,2.36,.47,b=.13)
# Release retaining ear and insulating washer on the opposite lower corner.
plate(front,satin,[(-26,-27),(-25,-24),(-21,-20),(-18.4,-20),(-18.4,-22.3),(-22,-26.2),(-23,-29)],13.71,.46,.086,[circle(-24,-26.47,1.19)])
ring(front,red,-24,-26.8,13.33,2.49,1.64,.38)
ring(front,steel,-24,-26.8,13.07,1.82,1.31,.34)
screw(front,-19.85,-21.3,13.39,'Z',-1,1.03)
ring(front,brass,-39,13,14.68,3.63,2.21,1.06)
for a in range(3):
    box(front,brass,-40+a,9.13,14.58,.65,3.14,.27,.094)
g=unit('Grip','三点固定握把',(-12,0,25),(-35,-122,104))
# From the three screw lands to the flattened ridge, in one moulding.
# Each station sets the outer outline, right toe of the ridge and its rise.
rows=[]
for v,l,r,toe,rise,z in [
    (-39,-68.2,-35.1,-44.9,.18,18.23),(-38.75,-69.25,-33.62,-44.28,1.8,19.07),
    (-38.15,-69.77,-32.86,-43.51,3.8,19.49),(-37.2,-70,-32.26,-43.15,5.3,19.7),
    (-35.8,-70,-31.98,-43,6.09,19.8),(-33,-70,-31.88,-42.9,6.305,19.8),
    (-26,-70,-32.44,-42.91,6.305,19.8),(-18,-70,-33.47,-43.11,6.3,19.8),
    (-11,-70,-34.89,-43.45,6.2,19.8),(-6,-70,-36.39,-44.21,6.09,19.8),
    (-2,-70,-38.57,-45.19,5.94,19.8),(1,-70,-41.05,-46.44,5.76,19.8),
    (4,-70,-44.36,-48.11,5.51,19.8),(7,-70,-47.45,-49.94,5.22,19.8),
    (10,-70,-49.64,-51.64,4.85,19.8),(14,-70,-51.81,-53.81,4.21,19.8),
    (17,-70,-53.41,-55.29,3.47,19.8),(19.7,-70,-54.86,-56.54,2.59,19.8),
    (20.75,-69.9,-55.69,-57.32,1.89,19.63),(21.35,-69.59,-56.68,-58.24,1.1,19.31),
    (21.58,-69.02,-57.67,-59.12,.27,18.66)]:
    back=17.98 if v>=17 else 16.97
    left=-64.35
    w=min(4.3,(toe-left)*.38)
    profile=[(l,back),(l,z-.61),(l+.22,z-.18),(l+.7,z),(left-.4,z)]
    profile += [(left+w*t,z+rise*k) for t,k in [(0,.01),(.14,.05),(.27,.2),(.42,.57),(.56,.8),(.73,.92),(1,.975)]]
    profile += [((left+toe)/2,z+rise)]
    profile += [(toe-w*t,z+rise*k) for t,k in [(1,.96),(.76,.88),(.55,.69),(.27,.25),(.13,.08),(0,.017)]]
    profile += [(r-.87,z),(r-.39,z-.11),(r-.09,z-.48),(r,back)]
    rows.append([(u,v,d) for u,d in profile])
loft(g,rubber,rows)
for u,v,z,sl in [(-67.03,12.3,19.77,.43),(-67.03,-31.2,19.77,-1.04),(-37.36,-31.2,19.77,.32)]:
    ring(g,blk,u,v,z,1.98,1.62,.61)
    disk(g,satin,u,v,z+.23,1.62,.44,b=.11)
    wire(g,blk,[(u+i*1.58*cos(sl),v+i*1.58*sin(sl),z+.445) for i in [-1,1]],.18)
base=unit('Base','底盖',(0,-35,0),(0,-79,-31))
# The latch side lies on +X. Both the tripod boss and the battery are here.
bx,bz=39.7,6.95
plate(base,coat,outline,-38.54,4.92,.69,[circle(bx,-bz,8.83),circle(55,0,3.48),circle(74.5,-1,1.23)],'Y')
for a in [-63,68]:
    for z in [-9,9]:screw(base,a,-40.971,z,'Y',-1,1.06)
for a,z in [(57,-10),(-71,-11),(8,12)]:
    disk(base,rim,a,-41,z,.89,.19,'Y',.08)
disk(base,blk,74.5,-40.39,1,1.27,.36,'Y')
plate(base,rim,rect(-37,-2,24,3.83,.88),-41.022,.066,.023,axis='Y')
text(base,'JAPAN',-37,-41.04,-6,7,1.43,rim,'D')
for a,b in [(-20,-.3),(-16,-.3)]:
    plate(base,ivory,arc(a,b,2.45,1.35,4.93,26)+arc(a,b,1.75,4.93,1.35,26),-41.054,.086,axis="Y")
box(base,ivory,-16.87,-41.09,-.3,2.21,.12,.77)
g=unit('TripodSocket','三脚架座',(0,-51,0),(0,-99,-31))
ring(g,satin,55,-38.4,0,3.44,3.1,5.22,'Y')
for i in range(6):ring(g,steel,55,-40.5+i*.72,0,3.14,2.84,.27,'Y')
g=unit('BatteryDoor','旋入式电池盖',(0,-51,0),(0,-96,-31))
disk(g,satin,bx,-38.23,bz,8.67,4.51,'Y',.3)
slot=[(bx+u*.73+v*.683,-bz-u*.683+v*.73) for u,v in rect(0,0,10.7,1.56,.72)]
plate(g,satin,circle(bx,-bz,8.64),-40.72,.54,.11,[slot],'Y')
plate(g,dark,slot,-40.56,.07,axis='Y')
g=inside('BatteryCradle','双 CR2 电池筒',(0,0,0),(32,-15,-10))
ring(g,ink,bx,-9.4,bz,8.16,7.7,53.2,'Y')
g=inside('CellContact','电池筒顶端接触座',(0,8,0),(24,30,15))
disk(g,ink,bx,18.6,bz,8.16,1.68,'Y',.21)
ring(g,brass,bx,17.67,bz,4.1,2.9,.31,'Y')
disk(g,brass,bx,17.68,bz,2.88,.2,'Y')
box(g,brass,bx+4,19.49,bz,7.29,.26,2.7,.1)
for i in range(2):
    g=unit('Cell'+str(i),'CR2 3V',(0,-29-30*i,0),(64,-55-9*i,16+i*23))
    cy=4.24-i*26.7
    disk(g,dark,bx,cy,bz,7.58,25.2,'Y',.35)
    disk(g,satin,bx,cy+13,bz,3.16,.8,'Y',.21)
    ring(g,orange,bx,cy+9,bz,7.62,7.5,2.6,'Y')
    text(g,'CR2',bx,cy,bz+7.65,5,2,ivory)

# A2. Bayonet seat, three interrupted flanges, rangefinder follower and latch.
g=unit('Bayonet','卡口基座及内爪',(0,0,28),(0,0,80))
plate(g,rim,arc(x,y,32,radians(116),radians(424),94),19.67,5.34,.45,[circle(x,y,26.8,90)])
ring(g,anod,x,y,21.64,28.3,23.9,2.58,n=104)
ring(g,steel,x,y,23,26.55,24.25,.14,n=108)
for a in [30,150,270]:
    plate(g,satin,arc(x,y,24.3,radians(a-16),radians(a+16),16)+arc(x,y,22.3,radians(a+16),radians(a-16),16),21.05,1.38,.09)
for a in range(0,360,60):
    q=radians(a);screw(g,x+25.32*cos(q),y+25.32*sin(q),23.02,r=.88)
for a in [46,134,270]:
    q=radians(a);screw(g,x+27.28*cos(q),y+27.28*sin(q),22.99,r=1.27)
disk(g,steel,x-21.67,y-14.58,23.08,.83,.83,b=.1)
disk(g,red,x-26.17,y+13.85,22.44,.85,.19)
# Light box behind the flange. The aperture opens onto the shutter, not the base.
g=inside('LightBox','卡口遮光腔',(0,0,2),(0,0,32))
plate(g,jet,rect(x,y,43.2,30.9,1.93),11.4,2,.18,[rect(x,y,37,25.4,.64)])
plate(g,anod,rect(x,y,43.5,31.42,2.02),12.41,.41,.085,[rect(x,y,40.8,29,.91)])
for a in [-1,1]:
    for b in [-1,1]:
        screw(g,x+a*20.1,y+b*13.93,12.69,r=.88)
    for t in [0,.34,.68]:
        box(g,ink,x,y+a*(12.94+t),11.96,37.4,.14,1.04,.044)
for a in [-1,1]:
    pts=[(x+a*u,y+v,z) for u,z in [(18.5,10.4),(33.5,-4)] for v in [-12.7,12.7]]
    make(g,jet,pts+[(u+a*.6,v,z) for u,v,z in pts],[(0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)])
    plate(g,jet,[(x-33.8,4),(x+33.8,4),(x+18.8,-10.4),(x-18.8,-10.4)],y+a*13,.6,.1,axis='Y')
# Metering cell faces the white shutter curtain from below (TX-1 §2.3).
g=inside('AEMeter','TTL 硅光电测光组件',(0,-11,0),(15,-32,-9))
plate(g,anod,rect(6,-26.4,22,7.07,1.22),1.14,4.14,.32,[rect(6,-25.54,9.2,3.9,.53)])
box(g,green,6,-25.69,3.6,17.51,5.21,.73,.14)
box(g,ink,6,-25.54,1.33,8.92,3.73,3.69,.24)
box(g,blue,6,-25.54,-.65,6.76,2.88,.34,.12)
for a in [-2,14]:screw(g,a,-26.4,-.98,'Z',-1)
g=inside('Follower','测距联动滚轮',(0,0,4),(0,14,21))
box(g,anod,5,12.45,12,6,4.3,10,.3)
disk(g,satin,5,10.9,15.7,2,3,'Y',.24)
disk(g,steel,5,11.4,15.7,1,5.1,'Y')
# Upper cam reaches the rangefinder housing. Estimate travel, not tooth count.
p=node('CamLever',g,(5,15.5,9))
plate(p,steel,[(2.7,-11.6),(7.2,-11.6),(7.2,-7.4),(-6,1.2),(-10,.7),(-10,-2.4)],15.56,.6,.095,[circle(5,-9.5,1.24)],'Y')
disk(p,brass,-8,16.53,0,1.42,2.77,'Y',.16)
g=unit('ReleaseBezel','镜头释放按钮外套',(0,0,26),(-26,-12,83))
ring(g,satin,-24,-27,19.35,4.3,3.26,4.5)
g=unit('ReleasePin','卡口释放柱塞',(0,0,36),(-44,-19,103))
pin=node('LensRelease',g,(-24,-27,21.8))
disk(pin,steel,-24,-27,17.26,1.69,6.23,b=.13)
disk(pin,chrome,-24,-27,21.6,3.12,3.1,b=.48)
disk(pin,satin,-24,-27,23.18,2.52,.17,b=.08)

# A1. Four distinct surfaces under the front glass.
for i,(u,v,w,h) in enumerate([(-9,27.3,10.4,8.1),(12,27.3,17.7,9.2),(53.7,26.8,36.9,15.6)]):
    g=unit('Window'+str(i),['测距窗','采光窗','取景窗及自拍灯罩'][i],(0,52,10),(18*i-11,95,26))
    if i==2:
        plate(g,ink,rect(u,v,w,h,1.68),18.14,1.02,.23,[rect(51,v,27,12,1.21)])
        plate(g,anod,rect(u,v,w-.38,h-.34,1.55),19.04,1.6,.34,
              [rect(51,v,27.69,12.17,1.23),rect(68.51,v,2.02,6.95,.96)])
        plate(g,ink,rect(51,v,27.43,12.67,1.29),14.96,4.61,.32,[rect(51.79,26.28,23.78,9.57,.88)])
        plate(g,glass,rect(51,v,26.95,11.93,1.16),17.63,.72,.14)
        plate(g,blk,rect(51,v,27.68,12.16,1.21),18.62,1.43,.18,[rect(51,v,25.76,10.31,.76)])
        plate(g,rim,rect(51,v,26.36,10.94,.97),18.22,.39,.07,[rect(51,v,25.44,10.03,.69)])
        plate(g,lamp,rect(68.51,v,1.67,6.52,.81),19.02,.79,.17)
    else:
        plate(g,anod,rect(u,v,w,h,.86),17.04,1.63,.18,[rect(u,v,w-1.19,h-1.17,.6)])
        plate(g,glass if i==0 else opal,rect(u,v,w-.8,h-.81,.7),16.48,1.18,.16)
g=unit('Eyepiece','目镜框',(0,52,-12),(24,86,-40))
# Recessed eyepiece cassette, with a shallow brow and a tapered light trap.
plate(g,blk,rect(54,26.14,21.06,15.26,.95),-20.55,3.89,.28,[rect(54,26.4,17.48,11.29,.77)])
plate(g,anod,rect(54,26.04,22.58,19.54,.8),-23.15,1.38,.36,[rect(54,26.4,17.96,12.36,.71)])
box(g,anod,54,35.34,-20.69,22.58,.99,3.62,.17)
plate(g,ink,rect(54,26.4,17.92,12.33,.68),-22.39,1.85,.38,[rect(54,26.4,15.85,10.02,.46)])
plate(g,glass,rect(54,26.4,16.66,10.92,.49),-21.23,.58,.14)
plate(g,jet,rect(54,26.4,17.79,10.88,.8),-17.87,6.34,.18,[rect(54,26.4,15.23,9.42,.47)])
shoe=unit('Shoe','热靴导轨',(0,63,0),(8,117,-7))
plate(shoe,blk,rect(3,7.2,22.5,23.6,1.55),37.69,.66,.18,axis='Y')
plate(shoe,satin,rect(3,10.2,18.6,17,.8),38.2,.42,.1,[circle(3,10.3,3.45)],'Y')
disk(shoe,chrome,3,38.2,-10.3,2.27,.8,'Y',.19)
box(shoe,blk,3,38.46,-15.7,4,.14,5.85)
for a in [-1,1]:box(shoe,rim,3+a*1.05,38.56,-15.7,.38,.12,5.8)
for u in [-1,1]:
    box(shoe,satin,3+u*9.75,39.2,-10,1.2,2.98,17,.31)
    box(shoe,satin,3+u*8.34,40.4,-10,3.9,.81,17,.27)
    wire(shoe,steel,[(3+u*7.6,t-.8,z) for t,z in [(39.1,-17),(39.8,-13),(39.1,-7),(39.28,-3)]],.18)
g=unit('ISO','感光度拨轮',(0,0,31),(-86,30,87))
d=node('IsoDial',g,(-39,13,18),'iso')
disk(d,anod,-39,13,19,10.1,4.45,b=.38)
ribs(d,rim,-39,13,19,10,2.7,50)
ring(d,rim,-39,13,21.32,4.04,3.52,.42)
disk(d,satin,-39,13,21.36,3.6,1.09,b=.38)
for i,s in enumerate(['100','50','25','DX','3200','1600','800','400','200']):
    a=(i if i<3 else 2.5 if i==3 else i-1)*tau/8
    text(d,s,-39+8*sin(a),13+8*cos(a),21.364,len(s)*.955,1.72,mint if s=='DX' else ivory,angle=-a)
    if i not in (2,3):
        for j in [1,2]:disk(d,ivory,-39+9.48*sin(a+j*tau/24),13+9.48*cos(a+j*tau/24),21.34,.17,.04,n=10)
box(g,ivory,-39,24.1,18.08,.45,1.42,.1)
for mode,u,v,r in [('Advance',-68,-1,10.64),('Speed',-34,.5,10.63)]:
    g=unit(mode,'拍摄模式拨盘' if u==-68 else '快门速度盘',(0,64,0),(u*.74,116,1))
    if u==-68:
        # Fixed, smooth scale drum. Only the lower tab and the centre wheel move.
        disk(g,anod,u,33.96,v,r,4.36,'Y',.42)
        disk(g,blk,u,36.09,v,10.13,.31,'Y',.12)
        ring(g,rim,u,36.27,v,6.75,6.37,.12,'Y')
        for i,label in enumerate(['-2','-1','0','+1','+2']):
            a=(i-2)*radians(40)
            text(g,label,u-8.38*sin(a),36.27,v+8.38*cos(a),len(label)*1.37,2.03,ivory,'Y',pi-a)
            if i<4:
                t=a+radians(20)
                disk(g,ivory,u-8.12*sin(t),36.294,v+8.12*cos(t),.31,.09,'Y',n=16)
        angles=[-.65,-.052,.309,.685]
        for label,a in zip(['OFF','S','C'],angles):
            text(g,label,u-8.44*sin(a),36.27,v-8.44*cos(a),len(label)*1.51,1.95,red if label=='OFF' else ivory,'Y',pi+a)
        u0,v0=u-8.44*sin(angles[3]),v-8.44*cos(angles[3])
        ring(g,ivory,u0,36.29,v0,1.04,.75,.06,'Y',32)
        wire(g,ivory,[(u0,36.32,v0),(u0+.52,36.32,v0+.48)],.14)
        disk(g,ivory,u0+.86,36.32,v0+.85,.24,.09,'Y')
        d=node('AdvanceDial',g,(u,32.69,v),'drive')
        d['stops']=angles
        d.rotation_euler.z=angles[1]
        # The thumb pad wraps the base of the fixed drum. The index continues over its lip.
        rows=[]
        for h,inset in [(31.88,.41),(31.97,.17),(32.19,.04),(32.47,0),(34.58,0),
                        (34.93,.065),(35.25,.24),(35.47,.54),(35.58,.86)]:
            rows.append([(u+r*sin(t/13),h,v-r*cos(t/13))
                         for t,r in rect(0,11.39,7.6-2*inset,4.06-2*inset,1.02-inset)])
        loft(d,anod,rows)
        for k in range(-5,6):
            a=k*.041
            disk(d,rim,u+13.41*sin(a),33.43,v-13.41*cos(a),.158,2.33,'Y',.071,12)
        wire(d,ivory,[(u,35.56,v-10.6),(u,35.56,v-12.53),(u,35.46,v-12.85),
                      (u,35.23,v-13.16),(u,34.97,v-13.31)],.365)
        g=unit('Compensation','曝光补偿上拨轮',(0,74,0),(-64,128,-1))
        wheel=node('EVWheel',g,(u,36.51,v),'panEV')
        disk(wheel,anod,u,36.49,v,6.31,.48,'Y',.18)
        for j in range(10):
            a=pi/2+j*tau/10
            plate(wheel,anod,arc(u,-v,6.21,a-.207,a+.207,8)+arc(u,-v,3.62,a+.207,a-.207,6),37.02,.69,.08,axis='Y')
        box(wheel,ivory,u,37.405,v+4.94,.86,.09,2.41,.035)
    else:
        d=node('SpeedDial',g,(u,36,v),'speed')
        disk(d,anod,u,35.85,v,r,4.4,'Y',.45)
        ribs(d,anod,u,35.68,v,r-.04,3.17,38,'Y',.34)
        disk(d,blk,u,38.02,v,r-.54,.32,'Y',.12)
        ring(d,rim,u,38.21,v,4.32,3.61,.2,'Y')
        disk(d,satin,u,38.23,v,3.61,.87,'Y',.35)
        labels=['A','1000','500','250','125','60','30','15','8','4','2','1','2','4','8','B']
        for i,label in enumerate(labels):
            a=pi/2-i*tau/16
            if i==0:
                plate(d,mint,rect(u+7.64,-v,4.36,2.59,.23),38.223,.053,0,[rect(u+7.64,-v,4,2.23,.11)],'Y')
                text(d,'A',u+7.64,38.232,v,1.59,1.73,mint,'Y',pi)
                continue
            width=[0,4.28,3.44,3.44,3.01,2.25,2.25,1.94,1.18,1.25,1.16,.39,1.16,1.25,1.18,1.24][i]
            radius=9.78-width/2
            text(d,label,u+radius*sin(a),38.232,v+radius*cos(a),width,1.8,
                 yellow if 12<=i<=14 or i==4 else ivory,'Y',a+pi/2)
        box(top,ivory,-19.85,37.45,v,3.66,.11,.67)
g=unit('ShutterCap','快门释放键',(0,64,0),(-46,103,24))
lathe(g,satin,-51,0,6,[(6.24,33.66),(6.88,33.66),(7.07,33.96),(7.07,36.09),
      (6.87,36.67),(6.61,36.87),(6.27,36.87),(6.11,36.68),(6.11,34.01)],axis='Y')
ring(g,rim,-51,35.61,6,6.13,5.72,1.03,'Y')
d=node('Shutter',g,(-51,37,6),'shutter')
disk(d,chrome,-51,36.4,6,5.94,2.49,'Y',.55)
disk(d,satin,-51,37.62,6,5.37,.16,'Y',.063)
g=unit('Counter','顶计数窗',(0,63,0),(-55,113,-25))
plate(g,anod,rect(-51,10,10.64,10.46,1),31.2,1.28,.23,[rect(-51,10,9.75,9.45,.65)],'Y')
box(g,lcd,-51,31.15,-10,9.8,.52,9.48)

# A2. Upper and front circuit carriers, transcribed from the two service views.
def package(g,u,v,z,w,h,pins,top=False):
    def place(m,a,b,c,l,k,d):
        if top:box(g,m,a,c,-b,l,d,k)
        else:box(g,m,a,b,c,l,k,d)
    place(ink,u,v,z+.5,w,h,.9)
    for side in [-1,1]:
        for i in range(pins):
            t=(i+.5)/pins-.5
            place(satin,u+t*w,v+side*(h/2+.37),z+.18,.24,.85,.29)
            place(satin,u+side*(w/2+.37),v+t*h,z+.18,.85,.24,.29)
def padbank(g,u,v,z,n,dy,hor=False):
    for i in range(n):
        a,b=u+(i%3)*1.27,v+dy*(i//3)
        for j,m in enumerate([satin,dark,satin]):
            if hor:box(g,m,a,z,-b+(j-1)*.51,.75,.39,.5)
            else:box(g,m,a,b+(j-1)*.51,z,.75,.5,.39)
g=inside('SwitchDeck','快门与模式开关支架',(0,25,0),(-27,51,-9))
plate(g,anod,rect(-50,0,54,28,6),29.55,1.36,.22,[circle(-68,1,3.3),circle(-34,-.5,3.3),rect(-51,9,11,7,1)],'Y')
for a,b in [(-72,5),(-57,-8),(-27,-7),(-25,7)]:
    disk(g,anod,a,22.83,b,2.4,12.47,'Y',.18)
    ring(g,steel,a,29,b,2.45,1.1,.7,'Y')
box(g,ink,-34,23,0,12,10,13,1.7)
box(g,rim,-67,23,0,13,11,14,1.7)
g=inside('ControlFlex','左肩电路与开关触点',(0,32,0),(-28,62,14))
plate(g,copper,rect(-50,0,53,27,6),30.51,.36,.08,[circle(-34,-.5,2.4),circle(-68,1,2.6)],'Y')
for u,v in [(-68,1),(-34,-.5)]:
    for r in [3.31,4.4,5.49,6.58,7.65]:
        ring(g,brass,u,30.75,-v,r,r-.37,.1,'Y')
    for i in range(16):
        a=tau*i/16
        plate(g,brass,arc(u,v,8.4,a,a+.25,6)+arc(u,v,6.6,a+.25,a,6),30.83,.08,axis='Y')
    disk(g,anod,u,31.32,-v,2.35,2.42,'Y',.17)
box(g,ink,-51,30.28,-10,10.6,1.14,8.9,.35)
box(g,satin,-51,31.88,6,7,2.25,6.42,.25)
disk(g,ink,-51,33.09,6,1.69,.5,'Y')
for u in [-61,-41]:padbank(g,u,-10,31,6,2.46,True)
g=inside('PCB','顶部控制板',(0,32,0),(0,62,-9))
plate(g,green,[(-21,-14),(15,-14),(15,-12),(20,-12),(20,7),(17,8),(17,13),(8,13),(6,15),(-19,15),(-19,8),(-22,7),(-22,-9),(-21,-9)],34,.94,.14,[circle(4,-1,4.65),circle(-17,-10,1.07),circle(15,-9,1.18)],'Y')
package(g,-11,-3,34.49,6.34,6.2,9,True)
box(g,ink,-12.2,34.81,-7.55,5.62,.62,2.44,.14)
for i in range(9):
    for s in [-1,1]:
        box(g,steel,-14.61+i*.6,34.69,-7.55+s*1.56,.25,.26,.85)
    wire(g,jade,[(-13.81+i*.705,34.52,6.73),(-13.81+i*.705,34.52,7.08+i*.41),(-11.5+i*.705,34.52,9.39+i*.41),(-6.38+i*.705,34.52,9.39+i*.41)],.079)
    disk(g,satin,-6.38+i*.705,34.57,9.39+i*.41,.17,.125,'Y',n=16)
for i in range(4):
    a=3+i
    disk(g,satin,a,34.65,7,.426,.32,'Y',.09,n=16)
    box(g,brass,a,34.55,8.39,.53,.13,2,.03)
for a,b in [(-17,-10),(15,-9)]:
    ring(g,steel,a,34.54,-b,1.57,1.06,.26,'Y')
for u,v,n in [(-18,2,13),(-7,3,8),(10,-2,6),(12,5,6),(-14,-11,3)]:
    padbank(g,u,v,34.78,n,2.25,True)
    for j in range(3):disk(g,satin,u+j*1.26,33.46,-v,.45,.22,'Y',n=14)
for u in [1,11,-14]:
    disk(g,brass,u,34.54,-10,1.4,.13,'Y')
for i in range(4):
    wire(g,foil,[(-9+i,34.53,6),(-9+i,34.53,8+i*.6),(-5+i,34.53,11+i*.6),(-2+i,34.53,11+i*.6)],.09)
g=inside('FrontFPC','前部橙色柔性电路与 ISO 码盘',(0,0,7),(-73,17,49))
plate(g,amber,[(-77,-22),(-73,-26),(-55,-26),(-55,-29),(-52,-29),(-52,-30),(-38,-30),(-38,-26),(-36,-24),(-36,-7),(-33,-5),(-33,1),(-30,4),(-30,14),(-33,21.6),(-52,21.6),(-55,12),(-76,12)],13.06,.29,.065,[circle(-39,13,2.7),circle(-64,4,1.48)])
for r in [3.13,4.45,5.77,7.1]:ring(g,brass,-39,13,13.27,r,r-.76,.075)
for i in range(16):
    a=i*pi/8
    plate(g,brass,arc(-39,13,7.63,a,a+.28,4)+arc(-39,13,6.2,a+.28,a,4),13.34,.048)
# B2. Dual in-line lead rows, with gull wings landing on exposed pads.
def flex_chip(u,v,n,w,h,pitch):
    box(g,ink,u,v,13.61,w,h,.72,.12)
    disk(g,rim,u-w/2+.44,v+h/2-.44,13.983,.19,.054,n=16)
    for i in range(n):
        t=u+(i-(n-1)/2)*pitch
        for side in [-1,1]:
            b=v+side*h/2
            box(g,satin,t,b+side*.85,13.28,pitch*.73,.73,.15,.06)
            wire(g,steel,[(t,b,13.57),(t,b+side*.32,13.57),(t,b+side*.6,13.38),(t,b+side*1.03,13.38)],.107)
flex_chip(-41.4,-19.88,8,4.54,3.97,.58)
flex_chip(-51,-18.36,8,4.51,4.15,.58)
flex_chip(-47.67,-28.14,4,2.91,1.31,.59)
# Follow the visible fan-out only, terminating at pads or via lands.
def trace(points):
    wire(g,copper,[(a,b,13.245) for a,b in points],.095)
    a,b=points[-1]
    ring(g,foil,a,b,13.27,.293,.15,.101,n=18)
    disk(g,steel,a,b,13.285,.13,.095,n=12)
for j in range(5):
    u=-43.43+j*.58;v=-16.32+j*.51
    trace([(u,-16.89),(u,v-.27),(u-.4,v),(-44.1-j*.46,v),(-44.48-j*.46,v-.5),(-44.48-j*.46,-21.91-j*.46)])
for j in range(3):
    u=-40.53+j*.58
    trace([(u,-16.89),(u,-15.92+j*.54),(u+.33,-15.6+j*.54),(-38.2+j*.51,-15.6+j*.54),(-37.89+j*.51,-15.91+j*.54),(-37.89+j*.51,-18.77)])
for j in range(8):
    u=-43.43+j*.58
    trace([(u,-22.9),(u,-23.38),(u+(j-3.5)*.39,-23.92),(u+(j-3.5)*.39,-25.5+(j%3)*.34)])
    t=-53.03+j*.58
    trace([(t,-15.29),(t,-14.62-(j%2)*.12),(t+.16,-14.38),(t+.16,-13.44+(j%2)*.71)])
for j in range(4):
    u=-52.45+j*.58
    trace([(u,-21.41),(u,-23.69+j*.61),(u+.5,-24.18+j*.61),(-48.91+j*.76,-24.18+j*.61)])
for i,m in enumerate([sky,red,jade,yellow]):
    h=-9-i*1.45
    disk(g,satin,-38.55,h,13.42,.63,.41,b=.18,n=20)
    wire(g,m,[(-38.55,h,13.66),(-37,h+.45,14.13),(-36+i*.68,h+1.27,13.74),(-36+i*.68,-8,13.56),(-36+i*.68,-5,12.89)],.24)
    trace([(-38.55,h),(-40.1,h),(-40.6,h+.4),(-42.3,h+.4)])
# Double solder row and the parallel strands on the bent tongue.
plate(g,copper,[(-45.93,-26),(-35.47,-26),(-35.47,-28.3),(-32.6,-28.3),(-30.4,-30.5),(-30.4,-34),(-34.7,-34),(-34.7,-32.12),(-36,-31.14),(-45.93,-31.14)],13.42,.16,.04,[circle(-44.2,-29.19,.46),circle(-40.53,-29.19,.46)])
plate(g,amber,rect(-40.66,-31.98,10.19,2.76,.46),13.19,.21,.07)
for j in range(7):
    u=-44.97+j*1.43
    for v,zp in [(-26.9,13.69),(-32.02,13.49)]:
        box(g,satin,u,v,zp,.75,2.08,.35,.135)
        box(g,steel,u,v,zp+.18,.48,1.25,.125,.06)
    h=-30.12+j*.376
    wire(g,foil,[(u,-27.2,13.56),(u,h+.32,13.56),(u+.35,h,13.56),(-39.1+j*.52,h,13.56),(-37.5+j*.52,h-1.09,13.56),(-35.64+j*.47,h-1.09,13.56),(-33.95+j*.47,-32,13.56),(-33.95+j*.47,-33.83,13.56),(-33.95+j*.47,-34.29,13.07),(-33.95+j*.47,-34.29,10.23)],.126)
box(g,copper,-32.54,-34.19,11.54,4.27,.18,3.18,.06)

package(g,-51,-5,13.25,3.48,4.11,5)
for u,v,n in [(-54,-27,2),(-49,-10,6),(-54,0,6),(-44,-5,5),(-39,-4,3)]:padbank(g,u,v,13.52,n,2.21)
for a,b in [(-38,-17.1),(-38,-20.5),(-47.64,-16.6),(-47.51,-20),(-53,-12.7)]:
    padbank(g,a,b,13.52,1,0)
for i in range(9):
    wire(g,copper,[(-60-i*1.09,-12,13.26),(-60-i*1.09,-8+i*.75,13.26),(-56,-4+i*.94,13.26),(-54,-4+i*.94,13.26)],.15)
box(g,rim,-65,-10,13.43,17,5,.36,.16)
box(g,copper,-59,-5,13.42,2.6,30,.16,.04)
for j in range(8):
    wire(g,foil,[(-60+j*.24,-14,13.54),(-60+j*.24,9,13.54),(-61+j*.24,15,12.2),(-61+j*.24,17,10),(-61+j*.24,18,7)],.072)
for j in range(4):
    u=-56+j*.55
    trace([(u,4.63),(u,.8-j*.64),(u-.58,.31-j*.64),(u-.58,-8.57),(u+.36,-9.51),(u+.36,-11.42)])
for a in [-70,-58,-38]:screw(g,a,5,13.5)
g=inside('FinderLED','自拍指示灯板',(0,16,0),(35,45,13))
plate(g,green,[(66,19.84),(72,19.84),(73.76,22.32),(73.76,27.51),(71.92,32.22),(66,32.22)],13.03,.83,.14)
for u,h in [(71.59,22.36),(71.77,24.83),(71.47,27.52),(70.97,30.26)]:
    disk(g,satin,u,h,13.53,.53,.34,b=.13,n=20)
    box(g,rim,u-1,h,13.6,1.02,.72,.32,.066)
for u in [66.89,68.32,69.75]:
    disk(g,land,u,20.84,13.64,.46,.46,b=.17,n=20)
for v in [23,29]:
    disk(g,steel,69,v,13.62,1.18,.54)
    disk(g,lamp,69,v,14.28,.93,.9,b=.28)
# G3, exposed after removing the rangefinder. The rod stops beside the white idler.
plate(ch,anod,rect(9.5,8.12,66.6,6.41,.96),17.28,.79,.13,
      [rect(8.4,8.12,59.17,3.43,1.48)],'Y')
disk(ch,land,10.15,18.39,-8.15,.46,63.81,'X',.075)
for u in [-21.1,-9.65,40.99]:
    ring(ch,rim,u,18.39,-8.15,1.32,.51,2.54,'X')
    box(ch,cast,u,17.58,-8.15,2.58,.79,5.61,.19)
plate(ch,cast,rect(24.91,12.51,3.73,4.63,.48),17.51,1.34,.14,axis='Y')
plate(ch,steel,rect(24.91,19.17,3.76,4.32,.55),-14.35,1.16,.14,[circle(24.91,19.68,.69)])
g=inside('Harness','顶板至取景器和同步端子的彩色线束',(0,25,0),(3,48,23))
for i,m in enumerate([red,yellow,sky,ivory]):
    wire(g,m,[(3+i,34.8,7),(4+i,35.21,8),(16,35.4,9+i*.66),(22,34,9+i*.69),(25+i*.66,30,12),(26+i*.66,20,13.25),(31,18.8+i*.49,14.5),(64,18.8+i*.49,14.5),(68,20.8+i*.5,14.51),(68+i*.58,22,13.6)],.25)
for i,m in enumerate([red,blk,purple]):
    wire(g,m,[(-45+i,12,13.6),(-49+i,18,13.6),(-51+i,25,13.5),(-51+i,30.8,12.5),(-38,31.6,12.5+i*.55),(-24,31,12.5+i*.55),(-20,35,12+i*.55),(-15+i,35,10)],.23)
for i,m in enumerate([ivory,sky]):
    wire(g,m,[(68+i,22,13.6),(70,21.1+i*.52,13.93),(74,21.1+i*.52,13.2),(76,22.5+i*.52,11),(78,24+i*.52,7),(79.54,25+i*.52,1)],.22)
# G3, fig. 23. The taped bundle crosses the under-finder shelf below the linkage.
for j,m in enumerate([blk,purple,yellow,green,ivory,sky,orange]):
    v=-3.94+.52*j
    wire(g,m,[(-32.5,14.52,v+2),(-27.6,16.66,v),(-21.3,17.02,v),(-15,17.33,v+.57),
              (11,17.33,v+.57),(24.7,17.33,v+.34),(30+j*.24,17.32,v+2.1),
              (31+j*.21,17.3,7.1),(31+j*.21,19,10.5),(30+j*.42,19.8,12.81)],.223)
plate(g,rubber,rect(-4.45,1.79,13.23,5.72,.55),17.66,.29,.082,axis='Y')
# Flexible folded tongues spanning the face and shoulder boards.
for k,(u,w0) in enumerate([(-49,6.61),(-34,5.73)]):
    route=[(15.52,12.64),(20.07,13.45),(24.6,13.34),(26.14,12.38),(27.11,10.61),(28.33,8.68),(30.39,7.61)]
    profile=[(-z,h) for h,z in route]+[(-z+.21,h) for h,z in route[::-1]]
    plate(g,copper,profile,u,w0,.047,axis='X')
    for j in range(9):
        wire(g,foil,[(u+w0*(j-4)/9.6,h,z+.023) for h,z in route],.074)
g=inside('LowerHarness','幕框下沿电源线',(0,-10,0),(3,-38,24))
for i,m in enumerate([red,blk]):
    wire(g,m,[(-38,-19+i,13.53),(-35,-16+i,12.82),(-29,-16+i,13.6),(-24,-26+i,13.62),(-21,-34.1+i*.81,13.23),(25,-34.1+i*.81,13.23),(29,-30+i,12.91),(34,-30+i,12.61)],.35)
g=unit('SyncSocket','同步插座',(13,0,0),(41,34,0))
p=node('SyncPanel',g,(80,26,0))
ring(p,anod,80.33,27.16,-.24,3.36,2.32,1.12,'X')
lathe(p,satin,80.25,27.16,-.24,[(3.37,0),(3.53,.69),(3.3,1.04),(2.64,1.04),(2.19,.7),(2.19,.02)],axis='X')
disk(p,jet,80.43,27.16,-.24,2.22,.27,'X')
ring(p,steel,80.82,27.16,-.24,1.54,1.26,.67,'X')
disk(p,brass,80.94,27.16,-.24,.61,.78,'X',.17)
disk(p,ink,80.58,18.61,-5.11,1.23,.58,'X')
screw(p,80.87,18.61,-5.11,'X',1,1.08)
p.rotation_euler.y=-.096
p.location.x-=.31
# A3. Fig. 2–4, folded optical rangefinder; separate frame and magnifier carriers.
g=inside('FinderHousing','测距取景器基座',(0,14,0),(0,31,-1))
plate(g,anod,rect(27,.6,96,30,1.08),19.63,.72,.13,
      [[(31,-13.96),(48,-13.96),(48,-8.66),(74,-8.66),(74,11.4),(41,11.4),(41,1.83),(31,1.83)]],'Y')
for u in [-20,25,72]:
    box(g,anod,u,26.92,3.27 if u==72 else -1,1.44,12.16,19.46 if u==72 else 28,.3)
for v in [-10.25,-7.48]:
    disk(g,steel,53.6,20.83,v,.42,41.29,'X',.075)
    for u in [33.25,73.74]:box(g,anod,u,20.41,v,1.31,2.29,2.13,.21)
# Curved slot for the follower at the end of the bell crank.
slot=arc(48.5,.25,11.67,.76,pi-.76,40)+arc(48.5,.25,9.68,pi-.76,.76,40)
plate(g,cast,rect(49,.3,48,28.87,2.6),33.01,.83,.14,
      [slot,rect(35,11.94,14,1.25,.61),rect(62,-9.87,13.83,1.31,.64),
       circle(48.5,.25,1.06),circle(30,-6,1.03),circle(66,3,1.03)],'Y')
for u in [-18,17]:
    for v in [-9,9]:disk(g,anod,u,26,v,1.25,15,'Y',.21)
for u in [33,69]:
    box(g,anod,u,26.95,4,1.47,11.89,8,.35)
for i,(u,v,w,h) in enumerate([(-9,12,10,8),(12,6,16,8),(52,11,25,11),(54,-12,16,9)]):
    g=inside('VF'+str(i),['测距物镜','亮框聚光镜','取景物镜','目镜光组'][i],(0,14,(-1 if v<0 else 1)*12),((u-25)*.75,38,(-1 if v<0 else 1)*38))
    plate(g,ink,rect(u,26,w+3,h+3,1.4),v,3,.26,[rect(u,26,w,h,.8)])
    plate(g,violet if i!=1 else glass,rect(u,26,w,h,.7),v,2,.54)
    plate(g,glass,rect(u,26,w-.92,h-.77,.6),v+1.23,.55,.21)
for i,(u,v,a,w) in enumerate([(-9,0,-.79,11),(10,0,.79,10),(54,0,-.79,23)]):
    g=inside('Prism'+str(i),['测距反射镜','亮框合像镜','分光棱镜'][i],(0,14,0),(-16+i*19,42,2))
    p=node('Mirror'+str(i),g,(u,26,v))
    box(p,glass if i else satin,u,26,v,w,10,1.41,.23)
    box(p,steel,u,20.6,v,w+1.7,1,2,.24)
    p.rotation_euler.z=-a
g=inside('FinderFrame','变幅亮框片',(0,14,0),(0,36,-18))
for i in range(2):
    f=node('FrameMask'+str(i),g,(11,26,-8-i))
    plate(f,ink,rect(11,26,21,12,1),-8-i,.36,.06,[rect(11,26,17-i*2,6.3,.28)])
    plate(f,ivory,rect(11,26,17.4-i*2,6.68,.25),-7.75-i,.08,holes=[rect(11,26,17-i*2,6.3,.2)])
g=inside('Condenser','取景器聚光及切换透镜',(0,14,0),(18,33,-14))
for a in [7,12,18]:
    lathe(g,glass,a,25.9,.3,[(0,-2.6),(2.5,-2.35),(4.9,-1.12),(4.9,1.09),(2.5,2.3),(0,2.56)],40,'X')
# G3. Two framed lenses on one carriage. The centre spacing fixes the stroke.
p=node('Magnifier',g,(40.5,26,-8.63))
for u in [40.5,54]:
    plate(p,anod,rect(u,26,13.38,10.28,.71),-8.63,2.34,.18,[rect(u,26,10.39,7.65,.61)])
    plate(p,glass,rect(u,26,10.38,7.61,.58),-8.57,1.55,.32)
    for a in [-1,1]:
        for b in [-1,1]:disk(p,rim,u+a*5.63,26+b*4.23,-9.86,.39,.29,b=.07,n=18)
box(p,rim,47.25,20.99,-8.63,26.94,.53,2.67,.13)
plate(p,steel,rect(41.75,9.59,3.94,6.24,1.44),31.69,.62,.095,[rect(41.75,9.59,1.79,4.69,.86)],'Y')
g=inside('FinderSwitch','取景器倍率切换拨臂与回簧',(0,24,0),(9,62,0))
for u,v in [(30,6),(48.5,-.25),(66,-3)]:
    disk(g,steel,u,34.17,v,.93,2.67,'Y',.08)
    ring(g,brass,u,33.59,v,1.84,.96,.31,'Y')
    screw(g,u,35.56,v,'Y',r=1.2)
# Slotted crank with a pin running in the carriage's longitudinal guide.
p=node('FinderArm1',g,(48.5,34,-.25))
plate(p,satin,[(38.42,-3.33),(40.21,-5.21),(48.3,-3.04),(51.31,-.79),(50.29,1.72),
               (46.77,4.81),(43.01,9.61),(41.44,10.07),(40.07,8.7),(42.92,2.36),(39.41,.16)],
      34.04,.53,.087,[circle(48.5,.25,1.06),circle(41.75,8.5,.83),rect(41.62,-2.56,3.55,1.31,.62)],'Y')
disk(p,steel,41.75,33.01,-8.5,.76,4.09,'Y',.09)
ring(p,brass,41.75,34.53,-8.5,1.59,.79,.48,'Y')
for i,(a,b,c,d) in enumerate([(30,-6,41,-2),(66,3,52,1.24)]):
    q=node('FinderArm'+str(i*2),g,(a,34.85,-b))
    plate(q,land,[(a-1.37,b-1.77),(c-1.01,d-1.51),(c+1.21,d+.97),(a+1.34,b+1.93)],
          34.85,.46,.08,axis='Y')
    disk(q,brass,c,35.19,-d,1.35,.31,'Y',.07)
    disk(q,steel,c,35.42,-d,.71,.21,'Y',.051)
ring(g,land,48.5,34.77,-.25,1.93,1,.84,'Y')
wire(g,steel,[(53.21,34.39,6.74),(54.89,34.39,6.74)]+
     [(56.06+1.22*cos(i*pi/9),33.76+i*.024,5.83+1.22*sin(i*pi/9)) for i in range(54)]+[(57.65,35.14,3.25),(59.11,35.14,3.25)],.132)
for u,v in [(53.21,6.74),(59.11,3.25)]:disk(g,steel,u,34.47,v,.66,2.06,'Y',.14)
g=unit('Format','画幅切换旋钮',(0,52,-15),(0,89,-41))
pivot=node('FormatDial',g,(19,26,-20),'format')
disk(pivot,anod,19,26,-21.22,5.79,5.38,b=.32,n=96)
# G1. Manual fig. 28b: rear thumb tab at five o'clock in panorama.
lock=node('FormatLock',pivot,(19,26,-24.03))
disk(lock,satin,19,26,-24.03,3.53,.71,b=.24)
ring(pivot,rim,19,26,-23.78,4.03,3.61,.39)
plate(pivot,anod,arc(19,26,7.04,3.84,4.54,24)+arc(19,26,5.32,4.54,3.84,24),-21.24,3.62,.22)
for j in range(7):
    a=3.89+j*.1
    wire(pivot,rim,[(19+7.01*cos(a),26+7.01*sin(a),t) for t in [-22.91,-19.56]],.131)
for a in [0,pi/3]:
    disk(pivot,ivory,19+4.76*cos(a),26+4.76*sin(a),-23.94,.46,.17)
text(pivot,'P',19,31.82,-21.22,2.05,3.12,ivory,'Y',pi)
disk(trim,ivory,26.73,26,-22.21,.49,.13)

# Fig. 7–9. Each mask translates 14.5 mm. The two curtains are separate decks.
g=inside('FilmGate','65 × 24 片门',(0,0,-14),(0,0,-64))
# Photo 6. The inner rails span both cheeks. The outboard pair ends before the drum.
plate(g,rim,rect(0,-9,101,48,1.13),-13.3,1.36,.21,[rect(x,y,65,24,.18)])
for u,w in [(-39,22.4),(44,12.18)]:
    plate(g,cast,rect(u,y,w,24.67,.42),-14.05,.21,.07)
    edge=u+(-1 if u<0 else 1)*(w/2-3.82)
    plate(g,ink,rect(edge,y,7.43,21.47,1.88),-14.19,.16,.057)
    plate(g,rim,rect(edge,y,7.01,21.06,1.68),-14.27,.14,.044)
for i in [-1,1]:
    h=y+i*12.91
    plate(g,satin,[(-49.7,h-.77),(49.6,h-.77),(49.6,h+.77),(-48.66,h+.77),(-49.7,h+.14)],-14.29,.58,.134)
    h=y+i*17.84
    plate(g,jet,rect(.6,h-i*2.52,96.9,3.18,.37),-14.04,.17,.058)
    plate(g,satin,rect(5.1,h,78.12,.89,.42),-14.27,.54,.11)
    box(g,satin,48.12,h,-14.27,3.64,.89,.54,.1)
    disk(g,ink,45.57,h,-14.21,1.49,.57,b=.12)
    disk(g,ti,45.57,h,-14.47,1.09,.35,b=.12)
    screw(g,-47.4,h,-14.04,'Z',-1,1.26)
plate(g,ink,rect(1,-30.21,38,5.74,2.07),-14.06,.28,.1,[rect(1,-30.21,35,4.39,1.63)])
plate(g,dark,rect(1,-30.21,34.58,4.07,1.72),-14.16,.42,.15)
for u in [-13.47,15.47]:
    ring(g,blk,u,-30.21,-14.38,1.39,.84,.22,n=28)
    disk(g,rim,u,-30.21,-14.42,.82,.31,b=.14)
g=inside('PerforationSensor','片孔反射检测器',(0,0,-22),(27,15,-79))
box(g,green,31,6.55,-13.72,6.1,3.01,.28,.12)
box(g,ink,31,6.55,-14.15,4,2.75,.58,.21)
for u in [30.4,31.7]:disk(g,blue,u,6.55,-14.46,.49,.27)
g=inside('ShutterFrame','快门框架与侧面控制座',(0,0,-5),(-10,0,-17))
# Fig. 8. The left-hand control seat is deeper than the blade cassette.
frame=[(-44,-27.8),(-40,-27.8),(-37,-30.5),(41.5,-30.5),(44,-28),(44,10.1),
       (41.6,12.5),(-36,12.5),(-37.9,10.6),(-44,10.6)]
mounts=[(-42.1,8.3),(-42.1,-25.6),(29.9,-28.2),(29.9,10.2)]
plate(g,anod,frame,-5,1.65,.16,[rect(x,y,67,25,.39),rect(-38.48,-9,5.31,23.86,1.35)]+[circle(a,h,.84,24) for a,h in mounts])
for a,h in mounts:
    ring(g,land,a,h,-4.05,1.49,.83,.37,n=32)
    screw(g,a,h,-3.79,r=1.14)
for sign in [-1,1]:
    h=y+sign*16.46
    plate(g,cast,rect(x,h,75.4,5.64,1.27),-4.03,.42,.083,
          [rect(x+u,h,w,2.28,1.09) for u,w in [(-22,19),(0,16),(19,14)]])
    box(g,jet,x,y+sign*12.92,-4.16,67.91,.73,.52,.095)
    for a in [-30.81,40.81]:
        ring(g,steel,a,h,-3.72,1.52,.71,.3,n=32)
        screw(g,a,h,-3.51,r=.92)
# Return flange meets the charge bracket at its side, clear of the blade path.
plate(g,cast,rect(-38.6,-9,6.43,32.1,1.63),-2.93,2.61,.15,
      [rect(-38.6,-9,3.23,17.23,1.41),circle(-38.6,3.28,1.05),circle(-38.6,-21.28,1.05)])
plate(g,rim,rect(-3.1,-9.31,11.4,34.74,1.08),-35.91,.92,.14,
      [rect(-2.87,-4.23,6.23,14.81,1.42),circle(-6.9,-13.64,1.97),circle(-6.9,-21.37,1.94)],'X')
for h in [-21.28,3.28]:
    ring(g,brass,-38.6,h,-1.52,1.62,.87,.42)
    disk(g,steel,-38.6,h,-.8,.79,2.17,b=.12)
    plate(g,steel,rect(-35.85,h,8.06,2.25,1.1),-.86,.46,.066,[circle(-38.6,h,.84),circle(-33.23,h,.63)])
    ring(g,land,-38.6,h,.07,1.22,.71,.27)
    disk(g,brass,-33.23,h,-2.18,.59,4.14,b=.12)
for i in [0,1]:
    g=inside('Blind'+str(i),['先幕组件','后幕组件'][i],(0,0,-7-3*i),(-4,0,-28-i*14))
    for j in range(4):
        b=node('Blind%dBlade%d'%(i,j),g,(x,y+(j-1.5)*6.1,-7-i*1.41-j*.23))
        h=y+(j-1.5)*6.1
        plate(b,opal if not i else dark,rect(x,h,71,6.69,.53),-7-i*1.41-j*.23,.16,.05)
        if i:
            # Blade laps and the riveted ends ride with the rear curtain.
            box(b,ink,x,h-3.22,-8.519-j*.23,65,.127,.045)
            plate(b,rim,rect(-25.81,h,2.83,5.96,1.24),-8.54-j*.23,.11,.036)
            for v in [-1.47,1.47]:disk(b,steel,-25.81,h+v,-8.62-j*.23,.41,.09,b=.033,n=20)
        for s in [-1,1]:disk(b,steel,x+s*34,h,-7.1-i*1.41-j*.23,.62,.26)
    for a in [-1,1]:
        u=x+a*35.7
        plate(g,anod,[(u-1,-20),(u+1,-20),(u+2,3),(u,3)],-7.94-i*1.41,.39,.09)
for s in [-1,1]:
    g=inside('MaskSide'+str(s),'画幅遮片',(0,0,-12),(s*23,0,-50))
    p=node('MaskPivot'+str(s),g,(x+s*40,y,-11))
    box(p,jet,x+s*40,y,-11,15,25,.47,.12)
    for a in [-1,1]:
        box(p,steel,x+s*32,y+a*13,-11,22,1.34,.64,.11)
        plate(p,rim,rect(x+s*32,y+a*14.26,3.26,4.57,1.1),-11,.43,.085)
        disk(p,land,x+s*32,y+a*15.45,-11.91,.55,1.83,b=.07,n=24)
    plate(p,rim,rect(x+s*43.25,y-12.97,3.94,5.14,1.18),-11.1,.37,.063,
          [rect(x+s*43.25,y-13.45,1.74,3.01,.84)])
    g=inside('FormatLink'+str(s),'画幅切换侧臂',(0,0,-12),(s*43,0,-58))
    p=node('FormatArm'+str(s),g,(x+s*36,y+14,-10.26))
    u=x+s*36
    # Oblique slotted link. Its lower pin sweeps between the two mask positions.
    def arm(u0,v):
        return (u+s*(7.25*v/27+u0),y+14-v)
    plate(p,satin,[arm(a,b) for a,b in rect(0,13.5,3.04,30.18,1.42)],-10.26,.44,.069,
          [[arm(a,b) for a,b in rect(0,13.5,1.24,17.9,.59)],circle(u,y+14,.73),circle(u+s*7.25,y-13,.74)])
    for a,b in [(u,y+14),(u+s*7.25,y-13)]:
        disk(p,steel,a,b,-11.18,.68,2.37,b=.08)
        ring(p,brass,a,b,-12.14,1.14,.68,.31,n=32)
g=inside('FormatRails','上下导槽及联动叉',(0,0,-13),(0,11,-71))
for a in [-1,1]:
    h=y+a*15.45
    plate(g,steel,rect(x,h,81,3.64,1.2),-12.3,.39,.08,[rect(x+s*24,h,20,1.42,.69) for s in [-1,1]])
    for s in [-1,1]:screw(g,x+s*38.55,h,-12.52,'Z',-1,.88)
# The back selector drives the fork above the film rails. Leave clearance
# around the eccentric throughout its quarter-turn (Fig. 7, estimated stroke).
plate(g,rim,[(15,5),(22,5),(22,17),(24,19),(24,29),(14,29),(14,19),(15,17)],-12.16,.53,.091,
      [rect(19,24.2,7.36,6.89,1.45),rect(18.5,12,3.4,9.67,1.51)])
p=node('FormatCam',g,(19,26,-14.37))
disk(p,cast,19,26,-14.37,4.19,2.37,b=.22)
disk(p,steel,19,26,-16.8,1.87,3.21,b=.19)
disk(p,brass,19,23.82,-12.46,.82,2.11,b=.17)
ring(p,land,19,26,-13.11,1.73,.98,.25)
for i,(u,v) in enumerate([(-63,0),(63,-1)]):
    g=inside('FilmWell'+str(i),['收片仓','暗盒仓'][i],((-1 if not i else 1)*13,0,0),((-1 if not i else 1)*38,0,-26))
    shape=arc(u,v,14,0,pi,28)+arc(u,v,13,pi,0,28)
    plate(g,blk,[(a,-b+(1.65 if not i else 0)) for a,b in shape],-9,46,.19,axis='Y')
    for h in [-32,14]:
        ring(g,anod,u,h,v,13.5,8 if not i else 4.2,1.29,'Y')
        ring(g,cast,u,h+(-1 if h<0 else 1)*1.43,v,12.93,11.78,1.64,'Y')
    for sign in [-1,1]:
        box(g,rim,u+sign*13.54,-9,v,1.12,45.88,3.68,.28)
    if i:
        # Folded saddle and hold-down tabs on the front of the cassette well.
        plate(g,cast,rect(62.2,-9,17.9,40.6,1.34),14.08,.64,.15,[rect(62.2,-9,13.14,32.14,1.34)])
        for a in [-1,1]:
            box(g,steel,62.2+a*8.49,-9,11.21,.69,39.31,5.81,.15)
            box(g,land,62.2,-9+a*17.87,14.49,14.48,.71,.42,.11)
            for u0 in [55.56,68.84]:screw(g,u0,-9+a*18.68,14.45,r=1.04)
        disk(g,anod,u,-32.9,v,5.66,1.9,'Y',.36)
        disk(g,steel,u,-31.72,v,3.45,1.52,'Y',.29)
    else:
        plate(g,anod,rect(-62.91,-30.17,25.93,7.19,.77),-13.56,1.06,.21)
        text(g,'FILM TIP',-65.88,-29.35,-14.16,10.49,1.77,mint,'B')
        box(g,mint,-72.07,-29.75,-14.16,.43,5.98,.12)
        box(g,mint,-70.99,-27.59,-14.16,2.47,.38,.12)
g=inside('DXContacts','胶卷 DX 弹性触点',(14,0,-10),(55,0,-55))
plate(g,ink,rect(54.67,-9,3.96,36.76,1.23),-5.97,6.48,.45)
for j in range(6):
    h=-23.22+j*5.68
    wire(g,brass,[(49.2,h,-3),(53.6,h,-7.66),(54.68,h,-8.84),(54.68,h,-9.71)],.38)
    disk(g,blk,54.68,h,-9.25,1.86,1.29,b=.27)
    lathe(g,satin,54.68,h,-9.82,[(0,0),(1.18,0),(1.16,-.53),(.96,-.99),(.61,-1.29),(0,-1.43)],28)
g=inside('Takeup','预卷收片筒',(-16,0,-19),(-69,0,-45))
p=node('Drum',g,(-63,-9,0))
ring(p,anod,-63,-9,0,9.9,7.8,43,'Y')
for h in [-28.97,10.97]:ring(p,rubber,-63,h,0,10.14,9.84,1.23,'Y')
plate(p,ink,rect(-58.37,-20.34,2.41,10.79,.61),-8.99,.69,.12)
disk(p,satin,-58.37,-20.34,-9.71,.62,9.59,'Y',.11)
for h in [-23.61,-17.07]:disk(p,chrome,-58.37,h,-9.71,.93,2.51,'Y',.17)
# F2: hub and mating output dog. The exact coupling inside the drum is estimated.
ring(p,cast,-63,-4.61,0,7.85,3.6,1.54,'Y')
plate(p,anod,circle(-63,0,4.06),-4.96,1.02,.09,[rect(-63,0,4.52,2.14,.45)],'Y')
for h in [-29.79,11.74]:
    ring(p,steel,-63,h,0,9.95,7.61,.66,'Y')
pitch=.39
def wheel(p,m,u,h,n,depth,bore,axis='X',cx=-6.9,phase=0):
    r=pitch*n/2
    teeth=[]
    # Rounded root, narrowed flanks and tip relief. With even 22/12 counts
    # the black wheel has a gap at six o'clock and the white one a tooth at twelve.
    for j in range(n):
        for a,d in [(-.5,-1.23),(-.38,-1.23),(-.31,-1.04),(-.273,-.38),(-.221,0),(-.104,.91),(.104,.91),(.221,0),(.273,-.38),(.31,-1.04),(.38,-1.23)]:
            b=phase+(a+j)*tau/n
            teeth.append((cx+(r+d*pitch)*cos(b),h+(r+d*pitch)*sin(b)))
    plate(p,m,teeth,u,depth,.022,[circle(cx,h,bore,42)],axis)
    p["visualTeeth"]=list(p.get("visualTeeth",[]))+[n]
# G2. The fork and black gears lift out on their common stamped plate.
# In the top plane the second radial coordinate is -Z. The white idler stays behind.
g=inside('RewindFork','回卷叉与双齿轮托板（参照二代）',(0,9,-8),(59,22,-47))
p=node('ForkShaft',g,(63,12,-1))
ax=tau/17
ix=63-26.5*pitch*cos(ax)
iz=1+26.5*pitch*sin(ax)
wx=ix-17*pitch
gy=18.02
cover=node('ForkPlate0',g,(63,19.4,-1))
outlineFork=[(51.03,8.37),(50.26,7.53),(50.26,-1.38),(51.41,-2.93),(54.1,-5.46),(59.13,-8.01),
             (66.19,-8.01),(68.3,-7.18)]+arc(63,1,9.52,-.88,1.11,30)+[(66.3,10.03),(52.44,10.03)]
seats=[(52.02,-.18),(66.65,8.41),(68.91,-5.97)]
ring(ch,cast,63,15.76,-1,12.86,5.24,2.05,'Y')
ring(ch,land,63,16.76,-1,5.45,4.81,.26,'Y')
for u,v in seats:
    ring(ch,cast,u,17.87,-v,1.12,.63,2.49,'Y',36)
plate(cover,satin,outlineFork,19.42,.55,.105,[circle(u,v,.79,24) for u,v in seats],'Y')
for u,v in seats:
    ring(cover,steel,u,19.72,-v,1.53,.72,.22,'Y',32)
    screw(cover,u,19.91,-v,'Y',r=1.29)
disk(cover,steel,63,19.7,-1,1.46,.15,'Y',.06)
disk(cover,cast,63,19.8,-1,.51,.12,'Y',.04)
# The small gear has a gap toward the white idler, a tooth toward the fork.
wheel(p,ink,gy,1,36,1.99,5.68,'Y',63,pi-ax-pi/36)
ring(p,anod,63,gy+.29,-1,5.93,2.04,1.19,'Y')
ring(p,rim,63,gy,-1,6.29,5.67,2.03,'Y')
for a in [0,pi]:
    plate(p,blk,arc(63,1,4.81,a+.14,a+pi-.14,27)+arc(63,1,4.05,a+pi-.14,a+.14,27),
          17.21,1.64,.089,axis='Y')
lathe(p,anod,63,12,-1,[(0,-2.14),(3.11,-2.14),(3.73,.59),(3.78,2.86),(4.02,3.14),
      (4.02,4.76),(3.75,5.31),(2.09,5.63),(2.09,6.98),(0,6.98)],64,'Y')
for side in [-1,1]:
    # The two tapered dogs engage the slot in the 35 mm cassette spindle.
    plate(p,rim,[(63+side*a,h) for a,h in [(1.08,10.22),(1.08,5.61),(1.92,5.61),(3.15,8.73),(3.15,10.22)]],-1,3.88,.29)
    box(p,anod,63+side*1.55,7.74,-1,.83,4.19,4.03,.22)
q=node('ForkPinion',g,(ix,gy,-iz))
wheel(q,rim,gy,iz,17,2.02,2.13,'Y',ix)
ring(q,anod,ix,gy+.26,-iz,2.43,.79,1.46,'Y')
disk(g,steel,ix,18.06,-iz,.76,3.12,'Y',.077)
ring(q,steel,ix,17.3,-iz,1.51,.82,.41,'Y')
for j in range(4):
    a=j*pi/2+.37
    disk(q,rim,ix+2.22*cos(a),17.23,-iz+2.22*sin(a),.31,.49,'Y',.05,n=16)
plate(q,land,arc(ix,iz,1.49,.69,5.58,35)+arc(ix,iz,.76,5.58,.69,35),16.9,.28,.049,axis='Y')
g=inside('RewindIdler','回卷过渡轮及轴座（参照二代）',(0,4,-4),(58,3,-52))
disk(g,steel,wx,17.82,-iz,.87,3.32,'Y',.09)
ring(g,cast,wx,16.93,-iz,1.93,.91,.27,'Y')
q=node('ForkIdler',g,(wx,gy,-iz))
wheel(q,ivory,gy,iz,17,1.9,.93,'Y',wx)
ring(g,satin,wx,19.09,-iz,1.83,.76,.29,'Y')
screw(g,wx,19.34,-iz,'Y',r=1.15)
# B2: separate spool motor and horizontal shutter charging unit (Fig. 1).
g=inside('Motor0','过片马达与收片筒联轴端',(0,-32,0),(-99,-129,209))
disk(g,steel,-63,-20,0,7.24,20,'Y',.61)
for a in [-1,1]:disk(g,anod,-63,-20+a*10,0,5,.94,'Y',.2)
ring(g,land,-63,-10,0,7.03,5.02,.51,'Y')
ring(g,cast,-63,-9.37,0,3.16,1.39,1.03,'Y')
ring(g,brass,-63,-8.84,0,1.91,1.22,.29,'Y')
for h in [-29.67,-10.94]:ring(g,rim,-63,h,0,7.29,7.06,.29,'Y')
plate(g,cast,rect(-63,0,19.53,13.19,3.3),-31.03,.64,.14,[circle(-63,0,3.62),circle(-70.95,0,.87),circle(-55.05,0,.87)],'Y')
for a in [-1,1]:
    screw(g,-63+a*7.95,-30.84,0,'Y',r=1.27)
    box(g,brass,-62+a,-30.87,1.18,.96,.88,2.9,.1)
    plate(g,rim,rect(-1,-11.83,2.58,1.13,.43),-63+a*7.2,.14,.046,axis='X')
p=node('MotorShaft0',g,(-63,-20,0))
disk(p,brass,-63,-8,0,1.18,5,'Y',.11)
box(p,land,-63,-5.46,0,4.2,1.42,1.84,.15)
for j,m in enumerate([red,blk]):
    wire(g,m,[(-63+j*2,-30.3,0),(-63+j*2,-32,5),(-63+j*2,-33.2,8),(-57+j*2,-33.2,11),(-56+j*2,-27,11),(-56+j*2,-23,13.2)],.24)
g=inside('Motor1','快门上弦马达及支架',(0,-35,0),(-53,-100,176))
lathe(g,steel,-14.95,-28,6.9,[(0,-10.64),(4.71,-10.64),(5.08,-10.47),(5.17,-10.21),(5.17,10.07),(4.93,10.4),(0,10.4)],64,'X')
for a in [-25.83,-4.07]:
    disk(g,anod,a,-28,6.9,5.26,.79,'X',.13)
    ring(g,satin,a,-28,6.9,1.99,.99,1.82,'X')
    ring(g,land,a,-28,6.9,5.04,4.54,.97,'X')
for a in [-24.9,-5.17]:ring(g,rim,a,-28,6.9,5.22,5.04,.26,'X')
for h in [-29.17,-26.83]:
    box(g,brass,-3.36,h,9.27,1.12,.82,2.01,.14)
    disk(g,satin,-2.73,h,9.41,.46,.49,'X',.14)
plate(g,cast,rect(-6.9,-28.33,12.69,12.78,1.6),-27.18,.84,.16,[circle(-6.9,-28,2.3)],'X')
plate(g,steel,rect(-22.27,-6.9,10.62,12.66,1.07),-33.93,.58,.081,
      [circle(-19.05,i,.91) for i in [-2.41,-11.39]],'Y')
for v in [2.41,11.39]:
    screw(g,-19.05,-33.56,v,'Y',r=1.31)
    plate(g,cast,[(-27.45,-34.14),(-22.14,-34.14),(-27.45,-30.26)],v,.62,.1)
for h in [-31.58,-24.42]:
    screw(g,-27.71,h,3.34,'X',-1,1.02)
p=node('MotorShaft1',g,(-14.95,-28,6.9))
disk(p,brass,-26.82,-28,6.9,.76,3.47,'X',.09)
ring(p,steel,-28.12,-28,6.9,1.53,.77,1.03,'X')
for j,m in enumerate([red,blk]):
    wire(g,m,[(-3.65,-27+j*1.64,8.4),(-2.68,-27+j*1.64,10.1),(-2.68,-34.1+j*.81,13.2)],.25)
# F2. Only the exposed pair and the rim of the larger white wheel are documented.
# Pitch, tooth counts and axial fit are constrained illustration parameters.
g=inside('ChargeDrive','快门上弦轮组与轴架（局部拟合）',(-6,-19,0),(-80,-118,181))
for i,u in enumerate([-34.68,-29.26]):
    side=1 if i else -1
    cover=node('ChargePlate'+str(i),g,(u,-22.2,6.9))
    outlineX=[(-12.26,-33.54),(-12.26,-26.72),(-10.93,-24.87),(-10.93,-18.18),(-9.84,-16.16),(-9.84,-12.03),(-8.8,-10.99),(-5,-10.99),(-3.96,-12.03),(-3.96,-16.16),(-2.76,-18.18),(-2.76,-24.87),(-1.54,-26.72),(-1.54,-33.54)]
    slots=[rect(z,-21.48,1.33,6.35,.61) for z in [-9.47,-4.33]]
    plate(cover,cast if i else rim,outlineX,u,.61,.081,
          slots+[circle(-6.9,h,.87) for h in [-28,-21.37]]+[circle(-6.9,-13.64,1.87),rect(-6.9,-31.71,6.3,1.07,.49)],'X')
    for h in [-28,-21.37]:
        ring(cover,brass,u+side*.32,h,6.9,1.52,.79,.48,'X')
        ring(cover,land,u+side*.57,h,6.9,1.11,.79,.13,'X')
    for v in [2.84,10.96]:
        screw(cover,u+side*.34,-32.34,v,'X',side,.81)
    ring(cover,steel,u+side*.37,-13.64,6.9,2.21,1.86,.2,'X')
box(g,anod,-32,-33.31,6.9,5.99,.62,10.3,.13)
for h in [-28,-21.37]:
    disk(g,satin,-32,h,6.9,.77,6.86,'X',.075)
    ring(g,steel,-35.26,h,6.9,1.05,.71,.17,'X')
p=node('ChargeBlack',g,(-31.65,-21.37,6.9))
wheel(p,anod,-31.65,-21.37,22,1.47,2.87)
ring(p,rim,-31.68,-21.37,6.9,3.46,2.77,1.87,'X')
ring(p,ink,-33.39,-21.37,6.9,3.76,3.06,1.64,'X')
ring(p,anod,-32.86,-21.37,6.9,3.17,.81,.66,'X')
ring(p,rim,-32.21,-21.37,6.9,1.56,.8,3.96,'X')
for i in range(4):
    a=i*pi/2+.51
    plate(p,rim,[(-6.9+r*cos(a)-t*sin(a),-21.37+r*sin(a)+t*cos(a))
         for r,t in [(1.38,-.39),(3.17,-.27),(3.17,.27),(1.38,.39)]],-31.72,1.64,.065,axis='X')
for u in [-34.2,-30.17]:ring(p,brass,u,-21.37,6.9,1.25,.8,.21,'X')
p=node('ChargeWhite',g,(-31.65,-28,6.9))
wheel(p,ivory,-31.83,-28,12,2.16,.81)
wheel(p,opal,-30.23,-28,23,.71,3.24)
ring(p,ivory,-30.21,-28,6.9,3.49,.81,.39,'X')
ring(p,ivory,-33.55,-28,6.9,1.67,.81,1.32,'X')
ring(p,steel,-30.15,-28,6.9,1.24,.8,.94,'X')
disk(g,steel,-32.02,-13.64,6.9,1.82,6.86,'X',.12)
for u in [-34.12,-29.85]:ring(g,land,u,-13.64,6.9,2.42,1.81,.24,'X')
wire(g,satin,[(-33.87,-17.93,4.01),(-33.87,-13.64,4.79)]+
     [(-33.87+j*.033,-13.64+2.11*sin(j*pi/12),6.9-2.11*cos(j*pi/12)) for j in range(115)]+[(-30.1,-15.75,10.44),(-29.44,-15.75,10.44)],.207)

# A1. Back, hinged on the grip side. All children share the same pin in use.
for i,(name,title) in enumerate([('Rear','机背外壳'),('Pressure','压片板'),('BackWindow','片种观察窗'),('Display','背部液晶及按键'),('DoorGuide','压片板弹片')]):
    g=unit(name,title,(0,0,[-58,-32,-61,-69,-44][i]),[(15,0,-149),(0,0,-91),(56,0,-164),(15,0,-178),(0,0,-118)][i])
    p=node('Hinge' if not i else name+'Pivot',g,(-76,-10,-17),'door')
    if i==0:
        plate(p,rubber,rect(0,-10,155,49,4),-18.9,4.26,.8,[rect(62,-8,6.3,20,1.85),rect(1,-8,32,28,2.6)])
        plate(p,anod,rect(0,-10,148,46,3),-16.5,.68,.17,[rect(62,-8,6.3,20,1.85)])
        # The leather on the cassette end turns over a narrow return on the door.
        plate(p,coat,rect(14.23,-10,10.73,49.03,1.76),78.98,3.9,.62,axis='X')
        plate(p,rubber,rect(14.91,-10,7.42,44.83,1.39),80.89,2.28,.79,axis='X')
        # Moulded ramp into the thumb rest and the back display surround.
        for rings in [
            [((-57.7,-10,37.6,47.5,4.2),-20.93),((-59,-10,34,46.4,4),-22.01),((-61.2,-10,27.9,44.5,4.3),-24),((-62.2,-10,24.6,43,4.8),-24.895)],
            [((1,-8,53,40.8,2.9),-20.99),((1,-8,49,37,2.8),-21.41),((1,-8,41,32.2,2.6),-22.9),((1,-8,37,29.46,2.23),-23.23)]]:
            pts=[];fs=[]
            for k,((cx,cy,w,h,r),z) in enumerate(rings):
                contour=rect(cx,cy,w,h,r)
                n=len(contour)
                for u,v in contour:
                    if cx<0 and u>cx:u-=max(0,2-v)*.32
                    pts.append((u,v,z))
                if k:
                    for i in range(n):
                        a=(k-1)*n+i;b=(k-1)*n+(i+1)%n
                        fs.append((a,b,b+n,a+n))
            if cx<0:fs.append(tuple(range(3*n,4*n)))
            make(p,rubber,pts,fs)
        plate(p,rim,rect(0,-10,149.6,47.71,2.54),-16.12,.24,.08,[rect(0,-10,146.4,45.05,1.38)])
        # Folded spring clip, its free roller, and the flex at the hinge line.
        plate(p,satin,[(-50.66,-13.92),(-47.7,-13.92),(-47.7,-11.37),(-41.15,-11.37),(-41.15,-14.57),
                       (-38.31,-14.57),(-38.31,-4.58),(-50.66,-4.58)],-15.55,.32,.092)
        box(p,steel,-45.51,-8.6,-15.79,9.66,5.84,.61,.13)
        for v in [-12.9,-6.18]:
            disk(p,steel,-39.68,v,-15.36,.77,.21,b=.09)
            box(p,satin,-51.01,v,-14.41,2.04,.74,2.56,.24)
        disk(p,satin,-51.59,-9.58,-13.32,.87,6.47,'Y',.12)
        plate(p,copper,rect(-74.37,1.29,1.69,7.54,.28),-15.89,.34,.07)
        for u in [-74.82,-74.32,-73.82]:box(p,foil,u,1.29,-15.66,.14,6.99,.12)
        text(p,'For processing of films with full panorama (24x65mm) images,',6,-30,-16.11,70,1.48,ivory)
        text(p,'please read the XPan Instruction Manual.',6,-32,-16.11,51,1.41,ivory)
    if i==1:
        plate(p,anod,rect(4,-9,83,38,1.6),-14.99,.66,.22)
        for u in [-17,25]:
            for h in [-24,6]:ring(p,rim,u,h,-14.56,1.97,1.08,.28,n=28)
        # Shallow pressure plate dimples, grouped in one surface mesh.
        pts=[];fs=[]
        for j in range(21):
            for k in range(49):
                u=-35.1+k*1.63;v=-25.7+j*1.67
                if any((u-a)**2+(v-b)**2<4.45 for a in [-17,25] for b in [-24,6]):continue
                i=len(pts)
                pts.extend([(a,b,-14.647) for a,b in circle(u,v,.215,8)])
                fs.append(tuple(range(i,i+8)))
        make(p,blk,pts,fs)
        for a in [-17,25]:
            for h in [-24,6]:screw(p,a,h,-14.67)
    if i==2:
        plate(p,ink,rect(62,-8,8,22,1.8),-19,4.56,.27,[rect(62,-8,5.24,19,1.4)])
        plate(p,glass,rect(62,-8,5.22,19,1.34),-20.3,.7,.16)
    if i==3:
        plate(p,rubber,rect(1,-8,37.09,29.5,2.2),-22.15,2.27,.41,[rect(1,-8,35,27,1.09)])
        plate(p,anod,rect(1,-8,34.88,26.94,1.2),-20.28,6.21,.61,[rect(1,-4.56,27,15.2,1)])
        box(p,lcd,1,-4.56,-22,27,15.2,1)
        for u,s in [(11,'AEB'),(-1,'☼'),(-11,'o<<')]:
            text(p,s,u,-14.54,-23.46,4.35 if u!=-1 else 2.41,1.85,ivory,'B')
            plate(p,blk,rect(u,-17.42,7.94 if u!=-11 else 2.79,2.99,1.44),-23.42,.29,.11)
            key=node('RearKey'+str(u),p,(u,-17.42,-23.54),'light' if u==-1 else None)
            plate(key,rim,rect(u,-17.42,6.21 if u!=-11 else 1.49,1.64,.8),-23.74,.99,.36)
    if i==4:
        for u in [-17,25]:wire(p,steel,[(u,t,v) for t,v in [(-25,-15.6),(-20,-15.98),(-7,-15.98),(5,-15.6)]],.17)
g=unit('HingePin','后盖铰轴',(-12,0,-20),(-46,0,-68))
disk(g,blk,-76,-10,-17,1.83,49.43,'Y',.23)
disk(g,coat,-76,-10,-17,1.97,41.1,'Y',.24)
for v in [-31.02,11.02]:ring(g,steel,-76,v,-17,1.85,1.47,.61,'Y')
g=unit('LatchRail','开背锁扣',(12,0,-20),(47,0,-74))
p=node('Latch',g,(81,-4,-5),'door');p['stroke']=3
# Inset slide, fixed dark pocket and two retaining screws on the cassette side.
plate(g,rim,rect(.74,-10.37,12.64,49.74,.46),81.12,.89,.14,[rect(.92,-20.19,8.72,18.02,.65)],'X')
plate(g,jet,rect(.92,-20.19,8.72,18.02,.62),81.08,.28,.09,axis='X')
for h in [5.61,-31.86]:screw(g,81.61,h,-.82,'X',1,1.34)
plate(p,rim,rect(.92,-15.19,7.15,7.06,.64),81.65,.89,.16,[rect(.92,-15.19,4.71,4.52,.31)],'X')
plate(p,cast,[(-2.82,-25.46),(-2.82,-18.19),(-.96,-18.19),(-.96,-15.23),(2.8,-15.23),(2.8,-18.19),(4.66,-18.19),(4.66,-25.46)],82.05,1.73,.34,axis='X')
label=text(p,'OPEN',82.94,-20.59,-.92,5.86,1.49,ink)
label.rotation_euler=(Matrix.Rotation(pi/2,3,'Z')@Matrix.Rotation(pi/2,3,'X')).to_euler()
wire(p,blk,[(82.94,h,-.92-z) for z,h in [(-1.66,-22.16),(0,-24.16),(1.66,-22.16),(-1.66,-22.16)]],.06)
# A4. Optical meridians digitised on the 3300 px high Hasselblad sheets.
# Each pair (axis, rim) gives the horizontal pixel of one surface. Adjacent
# glasses in a cemented group reuse exactly the same sampled interface.
sections={
 30: (389,[(201,220,212,252,96),(256,254,271,285,72),(275,287,303,298,66),(306,318,323,329,56),(346,344,369,361,41),(369,361,377,375,36),(407,408,445,428,41),(447,430,460,461,51),(472,469,493,479,61),(493,479,504,499,71)],[(1,),(2,),(3,),(4,),(5,6),(7,),(8,),(9,10)]),
 45: (330,[(201,221,213,249,92),(227,251,255,263,73),(269,265,283,300,65),(283,300,314,311,54),(358,365,399,393,49),(408,418,425,418,57),(425,418,445,430,63),(456,431,467,449,76)],[(1,),(2,),(3,4),(5,),(6,7),(8,)]),
 90: (347,[(133,161,161,172,112),(162,191,193,203,94),(204,204,218,237,87),(253,253,286,268,59),(286,268,300,297,59),(306,306,330,319,59),(431,434,468,450,73),(468,450,486,486,78),(519,497,534,524,92)],[(1,),(2,),(3,),(4,5),(6,),(7,8),(9,)])
}
def barrel_text(g,s,r,z,h,angle=0,m=ivory):
    width=sum(.304 if c in '1.I ' else .82 for c in s)*h
    cursor=-width/2
    for c in s:
        span=(.304 if c in '1.I ' else .82)*h
        a=angle+(cursor+span*.5)/r
        cursor+=span
        if c==' ':continue
        o=text(g,c,x-r*sin(a),y+r*cos(a),z-(h*.37 if c=='.' else 0),span*.8,h*(.22 if c=='.' else 1),m)
        o.rotation_euler=(Matrix.Rotation(-a,3,'Y')@Matrix.Rotation(pi,3,'Z')).to_euler()
def face_text(g,s,r,z,a,h,below=False):
    for i,c in enumerate(s):
        b=a+(-1 if below else 1)*(i-(len(s)-1)*.5)*h*1.01/r
        text(g,c,x+r*sin(b),y+r*cos(b),z,h*(.38 if c in '1./' else .72),h*(.23 if c=='.' else 1),ivory,angle=-b+(pi if below else 0))
def lens(f,rad,length,back,axial):
    front=seat+length
    mid=32.32 if f==30 else 29.4
    throat=29 if f==30 else 24.5
    aperture,els,groups=sections[f]
    first=els[0][0]
    def pos(px):return front-4.5-(px-first)*axial
    def group(tag,title,station,layer):
        g=unit('L'+str(f)+tag,str(f)+' mm · '+title,(0,0,layer),(0,0,station))
        g['focal']=f;g['lensStation']=float(station)
        g.location.x={30:-134,45:0,90:124}[f]
        return g
    g=group('Mount','镜尾与卡爪',78,42)
    ring(g,satin,x,y,seat-back/2,21.99,20.04,back)
    ring(g,anod,x,y,seat-back/2,18.57,16,back-.08)
    for j in range(3):
        ring(g,jet,x,y,seat-back+.32+j*.51,16.06,15.41-j*.45,.38)
    ring(g,rim,x,y,seat-back+.28,17.97,17.62,.29)
    ring(g,satin,x,y,seat+.77,26.31,18.5,1.4)
    for a in [30,150,270]:
        plate(g,satin,arc(x,y,23.75,radians(a-13),radians(a+13),16)+arc(x,y,21.94,radians(a+13),radians(a-13),16),19.25,1.32,.08)
        screw(g,x+24.66*cos(radians(a)),y+24.66*sin(radians(a)),seat+.07,'Z',-1,1.12)
    for a in [-.73,2.48]:
        disk(g,ink,x+24.73*cos(a),y+24.73*sin(a),seat+.05,1.08,.13)
    # Coupled brass cam with a ramp facing the body's upper roller.
    g=group('Cam','测距联动凸轮与校准垫片',92,46)
    rows=[]
    for j in range(73):
        a=.012+j*(tau-.024)/72
        rise={30:.42,45:.69,90:1.27}[f]*(1-sin(a))
        rows.append([(x+r*cos(a),y+r*sin(a),h) for r,h in
                     [(18.58,seat-back+.42+rise),(19.98,seat-back+.42+rise),(19.98,seat-.12),(18.58,seat-.12)]])
    loft(g,brass,rows)
    ring(g,steel,x,y,seat-.07,20,18.55,.12)
    for a in [0,pi]:
        screw(g,x+19.27*cos(a),y,seat-.01,r=.49)
    g=group('Index','安装环与景深尺',106,50)
    ring(g,anod,x,y,seat+4.04,29.72,21,5.23)
    ribs(g,anod,x,y,seat+4,29.693,4.7,104,depth=.31,gap=.84)
    ring(g,anod,x,y,seat+9.08,29.5,20,4.82)
    ring(g,rim,x,y,seat+6.71,29.68,24,.18)
    barrel_text(g,'MADE IN JAPAN',29.74,seat+4.18,1.42,pi,steel)
    depth=['22','16','|','16','22'] if f==90 else ['22','16','11','5.6','|','5.6','11','16','22']
    for i,s in enumerate(depth):
        k=i-len(depth)//2
        a=k*{30:.161,45:.121,90:.116}[f]
        barrel_text(g,s,29.55,seat+8.52,1.55,a,red if not k else ivory)
        wire(g,red if not k else ivory,[(x-29.56*sin(t),y+29.56*cos(t),seat+h) for h,t in [(9.56,a),(10.2,a*.86),(11.32,a*.86)]],.151 if not k else .077)
    barrel_text(g,'R',29.57,seat+10.41,1.41,.055,red)
    # Alignment dot on the cylindrical grip, not behind the mounting ring.
    a=1.088
    dot=node('MountDot'+str(f),g,(x-29.76*sin(a),y+29.76*cos(a),seat+4.07))
    disk(dot,red,x-29.76*sin(a),y+29.76*cos(a),seat+4.07,1.12,.38,b=.11)
    dot.rotation_euler=(Matrix.Rotation(-a,3,'Y')@Matrix.Rotation(-pi/2,3,'X')).to_euler()
    g=group('Focus','对焦环及双排距离尺',128,57)
    focus=node('Focus'+str(f),g,(x,y,seat),'focus')
    end=front-{90:22.9,45:10.42,30:13.3}[f]
    ring(focus,anod,x,y,seat+14.53,29.43,20.49,5.82)
    ring(focus,rim,x,y,seat+17.79,29.57,20.6,.64)
    ring(focus,anod,x,y,(seat+18.13+end)/2,mid-.5,20.59,end-seat-18.13)
    ring(focus,rubber,x,y,(seat+18.13+end)/2,mid,mid-.57,end-seat-18.31)
    ribs(focus,rubber,x,y,(seat+18.13+end)/2,mid-.05,end-seat-18.85,92,depth=.54)
    positions=[('0.7',''),('0.8','2.5'),('','3'),('1','3.5'),('1.2','4'),('1.5','5'),('2','6'),('','8'),('3','12'),('5',''),('10','30'),('∞','∞'),('m','ft')]
    for (s,ft),a in zip(positions,[-1.41,-1.218,-1.08,-.922,-.761,-.591,-.465,-.381,-.287,-.193,-.103,0,.13]):
        if f==90:
            if a<-.93:continue
            a*=1.54
        if s:barrel_text(focus,s,29.5,seat+13.11,1.61,a)
        if ft:barrel_text(focus,ft,29.5,seat+15.81,1.42,a,orange)
    # Coupled inner and outer helicoids. The lead is illustrative. Terminate
    # both ends square and run the flanks out before the end of each sleeve.
    pitch={30:1.13,45:1.31,90:1.64}[f]
    starts={30:5,45:6,90:8}[f]
    for inner in [False,True]:
        g=group('Helix' if inner else 'Nut','内调焦螺旋筒' if inner else '外调焦螺母与止挡',174 if inner else 154,69 if inner else 62)
        if inner:g['lead']=pitch*starts
        if not inner:g=node('Nut'+str(f),g,(x,y,seat))
        z0,z1=seat+2.03,seat+19.44
        rows=[]
        n=112
        for j in range(145):
            t=j/144
            z=z0+(z1-z0)*t
            row=[]
            for i in range(n):
                a=tau*i/n
                phase=abs(((z-z0)/pitch+starts*i/n)%1-.5)
                tooth=max(0,min(1,(.4-phase)*3.4))*min(1,18*t,18*(1-t))
                r=19.14+.62*tooth+(.0 if inner else .13)
                row.append((x+r*cos(a),y+r*sin(a),z))
            rows.append(row)
        # Connect the thread to a smooth cylinder along the bore.
        fixed=18.68 if inner else 20.41
        rows += [[(x+fixed*cos(i*tau/n),y+fixed*sin(i*tau/n),h) for i in range(n)] for h in (z1,z0)]
        pts=[p for row in rows for p in row]
        faces=[]
        for j in range(len(rows)):
            for i in range(n):
                a=j*n+i;b=j*n+(i+1)%n
                faces.append((a,b,(b+n)%len(pts),(a+n)%len(pts)))
        make(g,brass if inner else rim,pts,faces)
        for a in [0,pi]:
            screw(g,x+(18.92 if inner else 20.07)*cos(a),y,z1,r=.22)
    g=group('Keys','直进导向套与止转键',195,73)
    for a in [0,pi]:
        plate(g,anod,arc(x,y,18.6,a+.061,a+pi-.061,48)+arc(x,y,18.13,a+pi-.061,a+.061,48),seat+10.2,17.42,.07)
        box(g,brass,x+18.31*cos(a),y,seat+8.5,.6,1.96,12,.14)
        box(g,steel,x+18.24*cos(a),y,seat+2.61,1.07,1.92,1.89,.13)
        screw(g,x+18.24*cos(a),y,seat+3.59,r=.46)
    ring(g,rim,x,y,seat+1.83,18.64,17.78,.62)
    # Rear and front lens cells meet at the diaphragm. Keep the optical
    # axis and the cemented pairs from the three separate factory profiles.
    irisZ=pos(aperture)
    split=irisZ+1.28
    rear=group('RearCell','后组镜室与压圈',221,79)
    g=group('Tube','前组镜室与消光阶梯',355,134)
    for cell,a,b in [(rear,seat+1.54,split),(g,split+.04,front-4.14)]:
        lathe(cell,anod,x,y,a,[(16.8,0),(17.9,0),(18.06,.19),(18.06,b-a-.22),(17.86,b-a),(16.8,b-a)])
        for t in [.5,1.09,1.68]:
            ring(cell,rim,x,y,a+t,18.12,17.94,.21)
        for a0 in [0,tau/3,2*tau/3]:
            screw(cell,x+17.35*cos(a0),y+17.35*sin(a0),b,r=.42)
    ring(rear,jet,x,y,seat+.78,18.48,15.38,1.47)
    ring(g,anod,x,y,(end+front-7.44)/2,mid-.53,18.12,front-7.44-end)
    # Follow the glass edge rather than leaving the elements floating in a tube.
    # Seat shapes are envelopes; no prescription or thread pitch is implied.
    scale={30:.145,45:.138,90:.119}[f]
    for ids in groups:
        start,end_px=els[ids[0]-1][1],els[ids[-1]-1][3]
        # Limit each radial shoulder by the adjacent edge, including menisci.
        if ids[0]>1:start=max(start,els[ids[0]-2][3])
        if ids[-1]<len(els):end_px=min(end_px,els[ids[-1]][1])
        a,b=pos(start),pos(end_px)
        outer=max(el[-1] for el in els if min(el[:2])<=end_px and max(el[2:4])>=start)*scale
        if a-b>.11:
            cell=rear if a<=split else g
            lathe(cell,jet,x,y,b,[(outer+.065,.04),(16.82,.04),(16.82,a-b-.04),(outer+.25,a-b-.04),(outer+.065,max(.05,a-b-.22))])
            if a-b>.55:
                ring(cell,rim,x,y,a-.19,16.67,outer+.32,.17)
    if f==90:
        for j in range(6):ring(rear,jet,x,y,irisZ-2.2-j*1.37,16.84,11.7+j*.48,.52)
    if f==30:ring(g,anod,x,y,end+1.83,32.4,mid-.6,3.65)
    if f==90:ring(g,anod,x,y,front-15.05,29.08,28.86,14.86)
    g=group('Retainer','前组锁环与双孔压圈',378,140)
    ring(g,anod,x,y,front-5.78,throat-.1,18.12,3.3)
    for j in range(4):ring(g,rim,x,y,front-4.36-j*.48,16.85,16.43,.29)
    plate(g,jet,circle(x,y,throat-.2,96),front-4.18,.28,.04,
          [circle(x,y,15.55,80)]+[circle(x+i*(throat-1.51),y,.72,18) for i in [-1,1]])
    g=group('Stop','光圈调节环',334,127)
    dial=node('Stop'+str(f),g,(x,y,seat),'aperture')
    r=rad-(.268 if f==30 else .62)
    ring(dial,anod,x,y,front-5.28,r,throat,4.28)
    ribs(dial,anod,x,y,front-5.28,r-.04,3.75,154,depth=.31,gap=.84)
    for i,s in enumerate(['4','5.6','8','11','16','22']):
        if not i and f==30:continue
        barrel_text(dial,s,r+.075,front-5.26,1.96,(i-3)*.236)
    g=group('Name','前铭圈与滤镜螺纹',388,147)
    ring(g,anod,x,y,front-1.5,r-.58,throat,3)
    ring(g,anod,x,y,front-3.5,throat,16.02 if f!=90 else 15,1.23)
    wire(g,rim,[(x+(throat-.1)*cos(i*tau/100),y+(throat-.1)*sin(i*tau/100),front-.27-i*.0075) for i in range(346)],.151)
    ring(g,rim,x,y,front-.23,r-.27,r-.81,.38)
    ring(g,ink,x,y,front-3.49,16.24,(14.82 if f==30 else 13.75),1.33)
    disk(g,red,x,y+r-.55,front-1.44,.67,.28,'Y',.086)
    barrel_text(g,'I',r-.48,front-1.44,1.74,0,red)
    face_text(g,'HASSELBLAD',throat-3.58,front-2.85,pi,2.03,True)
    face_text(g,('5.6/30 ASPHERICAL' if f==30 else '4/'+str(f)),throat-3.66,front-2.85,.66 if f==30 else .97,1.85)
    stopIndex=sum(1 for groupIds in groups if els[groupIds[0]-1][0]<aperture)
    step=83/(len(groups)+2)
    for index,ids in enumerate(groups):
        order=len(groups)-index+3*(index<stopIndex)
        g=group('Optic'+str(index+1),'第%d组 · '%(index+1)+'/'.join(map(str,ids))+' 号镜片',242+(order-1)*step,86+order*3.51)
        for i in ids:
            a,b,c,d,r=els[i-1]
            s=scale
            def surface(start,end,radius):
                return [(radius*s*t/18,pos(start+(end-start)*(t/18)**2)) for t in range(19)]
            ra=rb=r
            if i!=ids[-1]:rb=min(r,els[i][-1])
            if i!=ids[0]:ra=min(r,els[i-2][-1])
            profile=surface(a,b,ra)+([(s*r,pos(b))] if ra<r else [])+([(s*r,pos(d))] if rb<r else [])+surface(c,d,rb)[::-1]
            z=(pos(a)+pos(c))/2
            p=node('Glass%d_%d'%(f,i),g,(x,y,z))
            p['radius']=s*r;p['element']=i
            p['section']=[round(t,5) for rad,h in profile for t in (h,rad)]
            lathe(p,lensmat,x,y,z,[(rad,h-z) for rad,h in profile],80)
    # Slotted actuator, blade pivots and fixed cover on separate stations.
    z=irisZ
    station=242+(len(groups)-stopIndex)*step
    g=group('IrisSeat','光阑基座与枢轴孔',station,100)
    holes=[circle(x,y,10.48,80)]
    for i in range(9):
        a=i*tau/9
        holes.append(circle(x+12*cos(a),y+12*sin(a),.47,16))
    plate(g,rim,circle(x,y,16.71,96),z-.68,.61,.068,holes)
    ring(g,jet,x,y,z-1.08,16.67,10.83,.17)
    g=group('Iris','九叶光阑与随动销',station+step,104)
    drive=group('Actuator','光阑作动环与导槽',station+2*step,108)
    carrier=node('Actuator'+str(f),drive,(x,y,z))
    slots=[circle(x,y,10.19,80)]
    for i in range(9):
        a=i*tau/9
        p=node('Blade%d_%d'%(f,i),g,(x+12*cos(a),y+12*sin(a),z))
        def local(u,v):return (x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a))
        # A single tangent edge per blade bounds the nonagon seen through the 45.
        shape=[local(u,v) for u,v in [(7.33,-1.06),(9.72,-1.74),(12.24,-1.21),
            (13.34,-.71),(13.93,.55),(13.66,3.73),(12.48,6.34),(10.37,8.57),
            (7.24,10.21),(3.01,11.15),(-.49,11.36),(-3.11,10.65),(-3.95,9.6),(-2.99,6.68)]]
        dz=(i-4)*.054
        plate(p,ink,shape,z+dz,.048,.018)
        disk(p,satin,*local(12,0),z+(dz-.85)/2,.41,.85+dz,n=20)
        disk(p,brass,*local(12.41,4.18),z+(dz+1.06)/2,.47,1.06-dz,n=20)
        # Rounded slots accept the crank pins outside the clear bore.
        path=[local(12.41+u,4.18+v) for u,v in rect(0,0,3.96,1.37,.66)]
        slots.append(path)
    plate(carrier,steel,circle(x,y,16.66,96),z+.76,.53,.07,slots)
    ring(carrier,jet,x,y,z+1.12,16.74,15.76,.19)
    # Bell crank on the driven ring. Remaining concealed linkage is unknown.
    plate(carrier,brass,arc(x,y,15.93,-.21,.21,16)+arc(x,y,14.81,.21,-.21,16),z+1.138,.19,.038)
    disk(carrier,satin,x+15.33,y,z+1.29,.43,.32,b=.055)
    for a in [0,tau/3,2*tau/3]:
        screw(carrier,x+16.12*cos(a),y+16.12*sin(a),z+1.21,r=.37)

lens(45,30,40,7,.147)
lens(30,33,45.5,7.5,.152)
lens(90,30,66,7,.159)

# A4. Detachable 30 mm finder with offset shoe foot and dual front windows.
g=unit('WideFinder','30 mm 专用外置取景器',(0,78,0),(20,138,-18))
g['accessory']=30
g.location.x=-165;g.location.z=5
box(g,anod,3,39.33,-10,11.9,.79,13,.21)
box(g,anod,3,41.36,-10,9,4.01,12,.32)
plate(g,anod,rect(31,3,82,31,3.1),45,5.6,.65,axis='Y')
disk(g,anod,5,52,-3,8.35,8.68,'Y',.55)
ribs(g,rim,5,52,-3,8.31,6.78,68,'Y')
plate(g,coat,rect(55,68.3,40,41,3.8),11,6,.86,[rect(55,78,36.8,16.4,2),rect(55,58.35,35.4,13.1,2)])
for v,m,h in [(78,opal,16),(58.35,violet,12.8)]:
    plate(g,m,rect(55,v,36.5 if v==78 else 35.16,h,1.89),11,2,.56)
    plate(g,glass,rect(55,v,35,h-.67,1.7),12.4,.44,.18)
plate(g,coat,rect(55,59,40,22.62,2.44),-7.12,30,1.2)
plate(g,coat,[(35,-8),(75,-8),(75,0)]+arc(55,14,10,0,pi,24)+[(35,0)],78.87,18.9,1.13,axis='Y')
ring(g,anod,55,58,-24,10,7,4)
disk(g,violet,55,58,-24,7,2,b=.8)
disk(g,rim,55,88.42,-15,3.25,.58,'Y',.2)
disk(g,ink,55,88.72,-15,2,.16,'Y')
text(g,'30mm',55,88.36,3,14,3.25,ivory,'Y',pi)
text(g,'for XPAN',55,88.36,-3,12,2.11,ivory,'Y',pi)
export('XPan')
