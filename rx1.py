"""Sony DSC-RX1, original black body. Blender 4.5, python -B rx1.py.
See specs/RX1-references.md. Front view in mm, +Z points towards the subject.
"""
from math import acos
from camera_mesh import *

root.name='RX1'
x,y=7.5,0
body=finish('Magnesium','202124',.65,.39)
anod=finish('Anodized','18191c',.7,.32)
rim=finish('Machined','323338',.72,.28)
jet=finish('Baffle','08080a',.14,.61)
orange=finish('Cinnabar','bf471b',.8,.28)
turned=finish('TurnedDial','393939',.72,.42)
button=finish('SatinSilver','bebdbc',.91,.34)
cobalt=finish('ZeissBlue','1234be',.18,.24)
aqua=finish('Auto','0ca99e',.21,.38)
pcb=finish('Board','096284',.27,.4)
bronze=finish('HeatSink','d88c62',.8,.35)
filterGlass=finish('LowPass','5d97a6',.42,.15,.24)
sensor=finish('Exmor','31315c',.62,.11)
panel=finish('Panel','111216',.18,.19)
def unit(name,title,layer,end,core=False):
    g=part(name,title,*end)
    g['layer']=[float(t) for t in layer]
    if core:g['internal']=True
    return g

# A board and its fitted devices move as one. Retain the manufacturing
# names and sources in Blender, without making them selectable stations.
separate=set("""SensorPCB SensorTail0 SensorTail1 JackBracket JackHousing BackupCell
BatteryContact BayBrace0 BayBrace1 CardBoard CardTail PowerTail BottomStay
ButtonBase HotshoeBoard MicFlex ShoeFrame StrobeBoard FlashStay FlashTray
Hook LowerArm UpperArm StrobeLid Xenon FlashWindow StrobeFlex RearPCB
WheelPlate ShoeCover FlashAxle FlashSpring""".split())
def detail(parent,name,title,delta,ref,core=True):
    if name not in separate:
        g=node(name,parent)
        g['component']=title
        g['source']=ref
        return g
    # Preserve the assembly's first-stage motion. Only separate on BREAK.
    g=unit(name,title,parent['layer'],[a+b for a,b in zip(parent['explode'],delta)],core)
    g['assembly']=parent.name
    g['source']=ref
    return g

def coil(g,u,v,z,r,length,turns,axis='X',gauge=.12):
    pts=[]
    for i in range(turns*14+1):
        t=i*tau/14
        a,b,c=orient((r*cos(t),r*sin(t),length*(i/(turns*14)-.5)),axis)
        pts.append((u+a,v+b,z+c))
    wire(g,steel,pts,gauge)

def optic(name,title,station):
    g=unit(name,title,(0,0,42),(0,0,station))
    g['lensStation']=float(station)
    return g

def top(g,m,u,z,w,d,h,t,b=.08,r=.5,holes=()):
    plate(g,m,rect(u,-z,w,d,r),h,t,b,holes,'Y')

# E2 003/005, E4 204. The return flattens on both sides of the body.
shell=unit('Fascia','前壳、顶板与侧壁',(0,0,0),(0,0,0))
def bend(i,inset=0):
    t=i*pi/24
    return (43+(13.65-inset)*sin(t),-7-(6-inset)*cos(t))
def outline(inset=0):
    front=[bend(i,inset) for i in range(13)]
    return front+[(56.65-inset,7-inset),(54,10-inset),(49,12-inset),(-49,12-inset),(-54,10-inset),(-56.65+inset,7-inset)]+[(-u,v) for u,v in reversed(front)]
# A single folded wall. The front and both returns share vertices, so
# neither the front nor the inside has an end cap at the tangent line.
def cut(ob,cutter):
    mod=ob.modifiers.new('Opening','BOOLEAN')
    mod.object=cutter;mod.operation='DIFFERENCE'
    bpy.context.view_layer.objects.active=ob
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter,do_unlink=True)

def wrap(inset):
    side=[bend(i/3,inset) for i in range(37)]+[(56.65-inset,7)]
    return [(-u,v) for u,v in reversed(side)]+side
wall=plate(shell,body,wrap(0)+wrap(1.16)[::-1],.25,62.5,axis='Y')
for u,v,r in [(x,0,26),(-22.5,22.6,1.96),(47.6,-18.6,4.15)]:
    cut(wall,disk(shell,blk,u,v,12,r,10,n=128 if r>20 else 64))
cut(wall,box(shell,blk,56,-9.95,-1.6,4,38.4,15.35,.42))
# Rebuild the two elliptical surface normals along the trimmed bore.
# Preserve the actual normals of the through walls and cut edges.
me=wall.data
normals=[]
for face in me.polygons:
    face.use_smooth=True
    for index in face.vertices:
        u,v,_=me.vertices[index].co
        n=face.normal
        if abs(u)>43 and v<=-7:
            for inset,sign in [(0,1),(1.16,-1)]:
                a,b=13.65-inset,6-inset
                if abs(((abs(u)-43)/a)**2+((v+7)/b)**2-1)>.002:continue
                normal=Vector(((abs(u)-43)/a**2*(1 if u>0 else -1),(v+7)/b**2,0)).normalized()*sign
                if normal.dot(n)>.97:n=normal
        normals.append(tuple(n))
me.normals_split_custom_set(normals)
for sign in [-1,1]:
    # Eyelets have an open cross bore and a bright ferrule.
    disk(shell,chrome,sign*57.2,19.6,3,3.35,1.6,'X',.13)
    plate(shell,steel,[(sign*u,19.6+v) for u,v in [(57.9,-3.4),(60.9,-2.6),(62.15,-1.8),(62.6,0),(62.15,1.8),(60.9,2.6),(57.9,3.4)]],3,2.6,.18,[circle(sign*60,19.6,1.42)])
# Upper plane. Rounded cutouts for flash, shoe, microphones and controls.
plate(shell,body,outline(),32.1,1.2,.14,[rect(40.4,-2.1,26.7,16.6,2.55),rect(x,.9,21,17,1),
    circle(-15,-.1,8.4),circle(-32.8,-4.8,5.9),circle(-47.1,-8,2.38),
    circle(-47,4.4,7.32),circle(-7.6,-9.8,1.28),circle(22.6,-9.8,1.28)],'Y')
grip=unit('Grip','包边握皮',(-12,0,4),(-65,5,40))
plate(grip,rubber,[(-43.33,-31.3),(-32.6,-31.3),(-32.6,9.5)]+arc(-38.6,9.5,6,0,pi/2,14)[1:]+[(-43.33,15.5)],13.46,1.08,.08)
outside=[bend(i,-1) for i in range(13)]+[(57.65,6.7)]
inside=[(56.61,6.7)]+[bend(i,.04) for i in range(12,-1,-1)]
plate(grip,rubber,[(-u,v) for u,v in outside+inside],-7.9,46.8,.12,axis='Y')
rear=unit('Rear','后盖与屏幕外框',(0,0,-66),(0,8,-110))
plate(rear,body,rect(.73,.2,109.04,63.6,2),-11.8,2.1,.25,[rect(13.6,-3.3,74.7,56.1,1.2),circle(-36.5,-10.1,9.4),rect(-31,26.17,13,4.1,.3)]+[circle(u,v,3.72) for u,v in [(-29.7,16.2),(-29.7,5.4),(-29.7,-25.6),(-43.5,-25.6)]])
for sign in [-1,1]:
    plate(rear,body,[(sign*u,v) for u,v in [(56.65,7),(56.65,8),(55.3,10.8),(51.5,12.8),(50,12.8),(50,10.7),(53,10.7),(55.5,7)]],.2,63.5,.12,axis='Y')
display=unit('Display','LCD901 固定液晶屏',(0,0,-66),(8,4,-131))
plate(display,rim,rect(13.6,-3.3,74.5,55.9,1.55),-12.72,4.9,.28)
plate(display,panel,rect(13.6,-3.3,73.4,54.7,1.24),-15.26,.28,.09)
base=unit('Base','底板与扬声器孔',(0,-65,0),(0,-93,0))
# Rounded rim under the end plates, relieved along the LCD and card door.
for sign in [-1,1]:
    plate(base,body,[(sign*u,v) for u,v in [(48.8,11.25),(54,9.45),(55.97,6.62),(55.97,9.13),(54.1,11.57),(50.1,12.65),(48.8,12.65)]],-31.64,1.65,.14,axis='Y')
doorShape=[(-53,-7),(-47,-10.95),(-15,-10.95),(-15,-7.4),(-10,-7.4),(-10,5.3),(-53,5.3)]
vents=[circle(32+i*1.54,3+j*1.52,.48,16) for i in range(-1,2) for j in range(-1,2)]
plate(base,anod,outline(.35),-31.85,1.7,.13,[doorShape,circle(x,0,4.12)]+vents,'Y')
door=unit('BatteryDoor','电池与存储卡仓盖',(0,-65,0),(-49,-96,-12))
hinge=node('BatteryHinge',door,(-10.5,-31.8,0),'battery')
top(base,jet,-31,-5.54,42,1.08,-31.43,.68)
plate(hinge,body,[(-52.72,-6.9),(-46.8,-10.71),(-15.3,-10.71),(-15.3,-7.1),(-10.28,-7.1),(-10.28,5.04),(-52.72,5.04)],-31.79,1.77,.16,axis='Y')
bay=unit('BatteryCradle','电池与卡槽托架',(0,0,0),(-62,0,-6),True)
top(bay,blk,-34,3.8,35,15, -3,54,.16,1,[rect(-34,-5,31,9.9,.8),rect(-34,1.95,25.2,2.7,.38)])
cell=unit('Battery','NP-BX1 锂电池',(0,-48,0),(-39,-67,48),True)
top(cell,ink,-34,5,30,9.3,-8,44,.32,1)
card=unit('MemoryCard','SD 存储卡',(0,-48,0),(-71,-68,-26),True)
box(card,cobalt,-34,-13.5,-1.95,24,32,2.1,.35)
flash=unit('FlashModule','内置闪光灯头框架',(0,32,0),(44,65,0),True)
head=node('FlashHead',flash,(40.4,32,2.1),'flash')

# 455 lamp carrier. The front lens sits in a through-opening.
plate(head,anod,rect(40.4,28.88,24.05,5.6,.54),8.81,.75,.12,[rect(40.4,29.07,15.85,3.32,.28)])
top(head,anod,40.4,3.86,24.1,10.12,26.27,.56,.09,1.35)
for sign in (-1,1):box(head,anod,40.4+sign*11.62,28.91,3.81,.86,5.23,9.68,.24)
box(head,anod,40.4,28.95,-.91,23.26,5,.56,.18)
box(head,rim,40.4,27.4,9.16,23.46,.13,.1)


for name,title,u,v,r in [('ModeDial','模式转盘',-15,.1,9.16),('Compensation','曝光补偿转盘',-47,-4.4,8.3)]:
    g=unit(name,title,(0,18,0),(-17 if u==-15 else -42,53,0))
    p=node(name+'Pivot',g,(u,0,v),'dial' if u==-15 else 'ev')
    if name=='ModeDial':
        disk(p,anod,u,34.45,v,r,3.55,'Y',.19,96)
        disk(p,turned,u,36.21,v,9.04,.2,'Y',.061,112)
    else:
        disk(p,rim,u,33.37,v,8.16,2.96,'Y',.11,120)
        disk(p,turned,u,34.84,v,8.31,.19,'Y',.065,120)
    disk(p,jet,u,31,v,r-1.1,3.6,'Y',.2)
release=unit('ReleaseKey','快门键与电源拨杆',(0,18,0),(-32,72,14))
power=node('PowerLever',release,(-32.8,0,4.8),'power')
# E7 5168/5170. The front paddle and rear witness mark turn together.
# The default pose is ON. The legends remain on the top plate.
ring(release,jet,-32.8,32.73,4.8,7.05,5.6,.19,'Y',112)
lathe(power,anod,-32.8,0,4.8,[
    (4.21,31.88),(5.69,31.88),(5.69,32.83),(6.81,32.83),
    (6.92,32.97),(6.92,33.84),(6.8,33.96),(5.86,33.96),
    (5.72,34.14),(5.72,35.36),(5.61,35.47),(4.21,35.47)],128,'Y')
lathe(power,rim,-32.8,0,4.8,[(4.35,35.43),(5.58,35.43),(5.58,35.53),(4.35,35.53)],112,'Y')
ring(power,jet,-32.8,34.62,4.8,4.42,4.06,1.56,'Y',112)
plate(power,anod,[(-32.8+u,-4.8-v) for u,v in [
    (-4.88,4.62),(-3.39,8.14),(-2.79,8.67),(2.79,8.67),(3.39,8.14),
    (4.88,4.62),(4.01,3.98),(-4.01,3.98)]],34.06,2.38,.19,axis='Y')
for j in [-1,0,1]:
    top(power,rim,-32.8+1.66*j,13.59,.97,.61,34.17,2.02,.077,.17)
# The witness is on the flat outer ledge, clear of the release button.
angle=radians(28)
wire(power,ivory,[(-32.8+r*sin(angle),33.99,4.8-r*cos(angle)) for r in [6.02,6.38,6.73]],.29)
for r in [6.02,6.73]:disk(power,ivory,-32.8+r*sin(angle),33.99,4.8-r*cos(angle),.285,.07,'Y',.026)
key=node('Shutter',release,ctrl='shutter')
lathe(key,button,-32.8,0,4.8,[(1.8,32.8),(3.72,32.8),(3.72,35.1),
    (3.94,35.24),(3.94,36.44),(3.88,36.59),(3.82,36.68),
    (1.91,36.68),(1.8,36.49)],128,'Y')
ring(key,chrome,-32.8,36.56,4.8,3.93,3.85,.07,'Y',112)
disk(key,jet,-32.8,32.82,4.8,1.79,.13,'Y')
coil(key,-32.8,34.72,4.8,1.73,3.36,7,'Y',.126)
shoe=unit('Shoe','多接口热靴',(0,18,0),(0,53,-25))
# E11 04 / 06. Open at the rear, with rounded sheet returns on both sides.
top(shoe,jet,x,-.55,21.86,21.72,33.18,1.05,.13,1.31)
top(shoe,rim,x,-.42,21.31,21.47,33.81,.36,.079,1.1)
top(shoe,anod,x,-.46,20.96,21.06,34.14,.37,.062,1.04,
    [circle(x,3,3.45,80),rect(x,-2.68,2.21,3.51,1.09),
     rect(x-4.9,6.26,2.18,1.88,.87),rect(x+4.9,6.26,2.18,1.88,.87)])
disk(shoe,jet,x,34.04,-3,3.42,.13,'Y',n=84)
disk(shoe,steel,x,34.19,-3,2.18,.22,'Y',.066,n=80)
# One U-shaped upper flange. Its inner corners are rolled into the bridge.
rail=[(-9.6,10.4),(-6.81,10.4),(-6.62,10.17),(-6.62,-5.46)]
rail+=arc(-6.07,-5.46,.55,pi,1.5*pi,8)[1:]+arc(6.07,-5.46,.55,1.5*pi,2*pi,8)
rail+=[(6.62,10.17),(6.81,10.4),(9.6,10.4),(9.6,-8.86),(-9.6,-8.86)]
plate(shoe,anod,[(x+u,v) for u,v in rail],36.64,.64,.105,axis='Y')
for sign in [-1,1]:
    lip=arc(9.56,35.86,1.1,0,pi/2,14)+arc(9.56,35.86,.46,pi/2,0,14)
    lip+=[(10.02,34.19),(10.66,34.19)]
    plate(shoe,anod,[(x+sign*u,v) for u,v in lip],-.77,19.26,.043)
    for u,w in [(4.53,2.46),(7.15,2.42)]:
        top(shoe,rim,x+sign*u,-10.69,w,1.18,34.42,.54,.08,.18)
plate(shoe,body,[(x+u,h) for u,h in [(-10.56,33.92),(10.56,33.92),(10.56,35.69),
    (10.42,36.13),(9.55,36.87),(-9.55,36.87),(-10.42,36.13),(-10.56,35.69)]],9.4,1.4,.137)
top(shoe,rim,x,10.11,19.04,.28,36.29,.65,.076,.13)
cap=detail(shoe,'ShoeCover','热靴保护盖',(0,17,-19),'E4 1 / E7 5168',False)
top(cap,blk,x,-2.58,16.18,16.08,35.44,1.25,.16,.67)
top(cap,anod,x,-2.65,12.84,15.87,36.64,1.15,.17,.58)
top(cap,jet,x,-6.84,8.96,.58,37.23,.1,.044,.23)
box(cap,body,x,35.85,-11.22,17.61,2.23,1.06,.25)
for i in [-1,0,1]:box(cap,jet,x+i*.92,35.81,-11.77,.58,1.32,.17,.061)
# Thin bevels end with hard tangents so light does not roll across the entire band.
def barrel(g,m,z,r,ri,d):
    h=d/2
    return lathe(g,m,x,y,z,[(ri,-h),(r-.16,-h),(r,-h+.11),(r,h-.11),(r-.16,h),(ri,h)],160)
# E1/E2/E6. The engraved rings and the focus collar turn independently.
mount=optic('LensMount','朱色固定镜座',49)
# Recessed rear step, anodised band, narrow separation and stepped black collar.
barrel(mount,jet,13.41,29.69,25.6,.85)
lathe(mount,orange,x,y,0,[(25.81,13.79),(30.08,13.79),(30.34,13.96),
    (30.34,16.84),(30.16,17.01),(25.81,17.01)],192)
barrel(mount,jet,17.08,29.98,24.5,.22)
barrel(mount,rim,17.78,30.22,24.5,1.18)
barrel(mount,anod,19.23,30.6,24.5,1.72)
seat=barrel(mount,anod,8,25.7,22.2,10.6)
# The folded tail exits through the rear edge of the mount.
slot=box(mount,jet,x+23.9,0,7.5,6.4,16.8,12.2)
mod=seat.modifiers.new('Flex passage','BOOLEAN')
mod.object=slot;mod.operation='DIFFERENCE'
bpy.context.view_layer.objects.active=seat
bpy.ops.object.modifier_apply(modifier=mod.name)
bpy.data.objects.remove(slot,do_unlink=True)
ap=optic('ApertureRing','光圈调节环',130)
stop=node('StopDial',ap,(x,y,0),'aperture')
barrel(stop,anod,24,31,24.7,7.55)
fixed=optic('Barrel','固定标尺段',160)
barrel(fixed,anod,31.25,30.98,24.7,6.88)
macro=optic('MacroRing','微距切换环',193)
micro=node('MacroDial',macro,(x,y,0),'macro')
barrel(micro,body,37.45,31.28,24.7,5.35)
focus=optic('Focus','手动对焦环',231)
collar=node('FocusRing',focus,(x,y,0),'focus')
barrel(collar,anod,45.86,30.75,25.6,11.36)
ring(collar,steel,x,y,51.7,30.59,29.79,.48,n=160)
nameplate=optic('NameRing','前铭圈与 49 mm 滤镜螺纹',256)
lathe(nameplate,anod,x,y,0,[(15.1,48.1),(25.5,48.1),(25.5,51.91),(29.8,51.96),(29.45,53.2),(28.1,54.2),(25.4,54.2),(24.4,53.45),(24.4,51.6),(22.3,51.6),(21.1,50.6),(16.1,50.6),(15.1,49.75)],160)
# Nominal figure pixel positions in E6 at 990 px wide, +u towards the imager.
# Fit the shared fourth/fifth surface once. Endpoints are (axial, radial).
def curve(c,e,r):
    return [(c,0),(c,r*.34),(c+(e-c)*.32,r*.69),(e,r)]
join=curve(451,459,61)
for i,(front,back,station) in enumerate([
    (curve(306,309,84),curve(315.5,324,84),245),
    (curve(356,352,58),curve(363,363,58),182),
    (curve(367,372,58),curve(388,384,58),172),
    (curve(445,436,61),join,119),
    (join,curve(474,467,61),109),
    (curve(480,486,84),curve(512,500,84),68),
    (curve(593,561,92),curve(600,604,116),28),
    (curve(608,623,126),curve(628,628,126),12)]):
    g=optic('Element'+str(i),'镜片 %d · 第 %d 组'%(i+1,i+1-(i>=4)),station)
    glass_element(g,i,x,y,296+54.2/.171,.171,front,back,[(561,116)] if i==6 else (),[0] if i in [2,4,6] else ())
    g['group']=i+1-(i>=4)

# Lettering and grip cuts. Each knurl band is a single corrugated shell.
def flutes(g,u,v,z,r,d,n,axis='Z',depth=.24,skip=0):
    pts=[];faces=[]
    for i in range(n):
        a=i*tau/n
        if skip and cos(a-pi/2)>cos(skip):continue
        k=len(pts)
        for t in (-d/2,d/2):
            for j,h in [(-.45,-.06),(-.2,depth),(.2,depth),(.45,-.06)]:
                b=a+j*tau/n
                dx,dy,dz=orient(((r+h)*cos(b),(r+h)*sin(b),t),axis)
                pts.append((u+dx,v+dy,z+dz))
        faces += [tuple(k+i for i in f) for f in [(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]]
    make(g,anod,pts,faces)
def band(g,s,r,z,h,width,angle=0):
    # Advance each glyph on the cylinder. Keep the common baseline and
    # distinguish ink width from the space allocated to each character.
    widths={'I':.19,'L':.67,'E':.73,'F':.7,'M':1.04,'m':1.04,'1':.38,
            ' ': .36,',':.17,'-':.4,'R':.88,'O':.96,'G':.94,'A':.92}
    spans=[widths.get(c,.68 if c.isdigit() else .84) for c in s]
    scale=width/(sum(spans)+.135*(len(s)-1))
    along=-width/2
    for c,w in zip(s,spans):
        a=angle+(along+w*scale/2)/r
        along+=(w+.135)*scale
        if c==' ':continue
        height=h*{'m':.76,',':.37,'-':.14}.get(c,1)
        baseline=z+{'m':-.12,',':-.489,'-':-.075}.get(c,0)*h
        ob=text(g,c,x-r*sin(a),r*cos(a),baseline,w*scale,height,ivory)
        ob.rotation_euler=(Matrix.Rotation(-a,3,'Y')@Matrix.Rotation(pi,3,'Z')).to_euler()
def logo(g,u,v,z,w,h,side='Z'):
    # Slab serifs and expanded oval O, traced in local front coordinates.
    def pt(a,b):
        return u+(1 if side=='Z' else -1)*(a-.5)*w,v+(b-.5)*h
    def mark(points):plate(g,ivory,[pt(a,b) for a,b in points],z,.021)
    plate(g,ivory,[pt(.379+.125*cos(a*tau/52),.5+.51*sin(a*tau/52)) for a in range(52)],z,.021,holes=[[pt(.379+.074*cos(a*tau/52),.5+.393*sin(a*tau/52)) for a in range(52)]])
    mark([(.52,0),(.52,.12),(.55,.12),(.55,.88),(.52,.88),(.52,1),(.606,1),(.726,.31),(.726,.88),(.695,.88),(.695,1),(.782,1),(.782,.88),(.75,.88),(.75,0),(.711,0),(.574,.78),(.574,.12),(.604,.12),(.604,0)])
    mark([(.785,1),(.9,1),(.9,.88),(.874,.88),(.923,.563),(.962,.88),(.939,.88),(.939,1),(1.017,1),(1.017,.88),(.995,.88),(.935,.46),(.935,.12),(.964,.12),(.964,0),(.853,0),(.853,.12),(.885,.12),(.885,.46),(.812,.88),(.785,.88)])
    mark([(.01,0),(.01,.36),(.033,.36),(.049,.219),(.083,.13),(.144,.105),(.178,.134),(.191,.208),(.184,.282),(.155,.334),(.063,.446),(.022,.541),(.007,.67),(.012,.805),(.028,.902),(.057,.977),(.105,1.015),(.157,.986),(.191,.922),(.2,1),(.218,1),(.218,.68),(.195,.68),(.175,.812),(.135,.887),(.091,.895),(.061,.85),(.053,.77),(.066,.708),(.158,.594),(.207,.51),(.23,.384),(.231,.237),(.214,.108),(.187,.025),(.145,-.011),(.085,.01),(.038,.084),(.03,0)])
logo(shell,38.4,27.15,13.105,16.3,2.86)
text(shell,'RX1',-32.7,26.8,13.11,9.17,4.07,ivory)
assist=unit('Assist','对焦辅助灯',(0,0,10),(-39,22,39),True)
ring(assist,rim,-22.5,22.6,12.8,2,1.38,1)
disk(assist,lamp,-22.5,22.6,12.75,1.37,.68,b=.22)
ring(assist,steel,-22.5,22.6,13.09,.88,.66,.08)
disk(assist,glass,-22.5,22.6,13.24,1.43,.26,b=.11)
fm=unit('FocusMode','对焦模式选择器',(0,0,13),(42,-12,31))
dial=node('FocusModePivot',fm,(47.6,-18.6,0),'af')
# E11 05, 07, 10: a continuous machined face extends over the thumb tab.
u,v=47.6,-18.6
disk(dial,jet,u,v,11.57,3.99,3.11,b=.105,n=80)
# The non-rotating seat meets the curved shell but presents a flat shoulder.
pts=[];faces=[]
for j in range(112):
    a=tau*j/112
    for r,level in [(4.12,0),(5.92,0),(5.92,.28),(5.38,1),(4.12,1)]:
        dx=r*cos(a)
        skin=7+6*sqrt(1-(max(0,u+dx-43)/13.65)**2)
        pts.append((u+dx,v+r*sin(a),skin-.012+(13.094-skin)*level))
    for k in range(5):
        m=j*5+k;n=j*5+(k+1)%5
        faces.append((m,n,(n+5)%560,(m+5)%560))
make(fm,anod,pts,faces)
# Join the circular portion and wider outer arc with two tangents.
# Flutes are recessed in the side wall below the uninterrupted face bevel.
r,tip=5.93,6.62
lo,hi=-.79,.27
tangent=acos(r/tip)
rimPath=[(a,r,0) for a in [hi+tangent+(tau+lo-hi-2*tangent)*j/116 for j in range(117)]]
for j in range(121):
    a=lo+(hi-lo)*j/120
    groove=max(0,cos(tau*(j-10)/20))**2
    rimPath.append((a,tip,.25*groove))
pts=[];faces=[]
N=len(rimPath)
for z,inset,cutDepth in [(13.13,.135,0),(13.24,.012,.75),(13.35,0,1),
                         (15.01,0,1),(15.17,.011,0),(15.28,.117,0)]:
    for a,radius,depth in rimPath:
        rr=radius-inset-depth*cutDepth
        pts.append((u+rr*cos(a),v+rr*sin(a),z))
    row=len(pts)-N
    if row:
        for j in range(N):
            m=row+j;n=row+(j+1)%N
            faces.append((m-N,n-N,n,m))
faces.extend([tuple(range(N)),tuple(range(row,row+N))])
lever=make(dial,turned,pts,faces)
for face in lever.data.polygons:
    if len(face.vertices)==N:face.use_smooth=False
# The paint ends flush at the perimeter, with a rounded inboard end.
pointer=.225
stripe=arc(3.85,0,.435,pi/2,1.5*pi,18)+[(5.79,-.435),(5.79,.435)]
plate(dial,ivory,[(u-d*cos(pointer)+t*sin(pointer),v+d*sin(pointer)+t*cos(pointer))
                  for d,t in stripe],15.34,.035)
for s,dx,dy,w in [('AF',-8.02,1.83,2.96),('DMF',-9.33,-2.03,4.98),('MF',-6.68,-5.76,3.31)]:
    text(shell,s,u+dx,v+dy,13.12,w,2.08,ivory)
for u in [-7.6,22.6]:
    ring(shell,rim,u,32.57,9.8,1.47,1.1,.32,'Y')
    disk(shell,jet,u,31.75,9.8,1.25,.44,'Y')
    for j in [-.6,-.2,.2,.6]:box(shell,dark,u+j,32,9.8,.11,.22,1.5)
custom=node('CustomKey',shell,ctrl='iso')
disk(custom,body,-47.1,32.9,8,2.31,1.34,'Y',.15)
text(custom,'C',-47.1,33.68,8,1.44,1.6,ivory,'Y',pi)
ring(shell,ivory,24.3,32.72,-6.3,1.03,.87,.036,'Y')
box(shell,ivory,24.3,32.73,-6.3,4,.034,.14)
spring=detail(shoe,'ShoeSpring','热靴压紧簧片',(0,10,-6),'E4 9')
for side in [-1,1]:
    wire(spring,steel,[(x+side*7.6,34.57+k,z) for k,z in [(0,-9),(.22,-6),(.22,-4),(0,-2),(.28,3),(0,5.5)]],.13)
    box(shoe,blk,x+side*6.42,34.58,-2.3,.6,.45,10.2,.09)
wire(spring,steel,[(x-7.6,34.57,5.5),(x+7.6,34.57,5.5)],.13)
shoePins=detail(shoe,'ShoeSocket','多接口热靴前端插座',(0,6,8),'E4 154 / E8 CN052')
box(shoePins,jet,x,35.17,7.64,17.12,1.86,2.01,.15)
for i in range(21):box(shoePins,brass,x+(i-10)*.58,35.34,6.29,.31,.52,.86,.068)
# Applied legends read from the rear. ON follows the arc; OFF sits level.
for label,a,w in [('ON',angle,3.05),('OFF',0,4.02)]:
    text(shell,label,-32.8+8.56*sin(a),32.8,4.8-8.56*cos(a),w,1.67,ivory,'Y',pi-a)
mode=bpy.data.objects['ModeDialPivot']
ev=bpy.data.objects['CompensationPivot']
# Diamond milling on the mode dial.
pts=[];faces=[]
for i in range(48):
    for j in range(3):
        k=len(pts)
        for a,h,r in [(0,0,9.1),(1,0,9.1),(1,1,9.1),(0,1,9.1),(.5,.5,9.65)]:
            t=(i+a)*tau/48
            pts.append((-15+r*cos(t),32.71+(j+h)*1.12,.1-r*sin(t)))
        faces.extend([(k+l,k+(l+1)%4,k+4) for l in range(4)])
make(mode,body,pts,faces)
flutes(ev,-47,33.47,-4.4,8.14,2.66,64,'Y',.24)
box(shell,ivory,-4.83,32.76,.1,1.48,.065,.41)
top(shell,ivory,-37.55,-4.4,1.82,.67,32.78,.094,.037,.33)
for i,s in enumerate(['P','A','S','M','1','2','3','MOV','PAN','SCN','AUTO']):
    a=i*tau/11
    def dialMark(u,v,h=36.41):
        return -15+(6.68-u)*cos(a)-v*sin(a),h,.1+(6.68-u)*sin(a)+v*cos(a)
    if i in [7,8]:
        curve=[(-1.55,-1.12),(1.55,-1.12),(1.55,1.12),(-1.55,1.12),(-1.55,-1.12)] if i==7 else [(-1.85,-.92),(0,-.61),(1.85,-.92),(1.85,.92),(0,.61),(-1.85,.92),(-1.85,-.92)]
        wire(mode,ivory,[dialMark(*v) for v in curve],.106)
        if i==7:
            for u in [-1.12,1.12]:
                wire(mode,ivory,[dialMark(u,v) for v in [-1.13,1.13]],.09)
                for v in [-.56,0,.56]:wire(mode,ivory,[dialMark(u+k,v) for k in [-.43,.43]],.085)
    elif i==10:
        plate(mode,aqua,[(u,-z) for u,_,z in [dialMark(k,v) for k,v in [(-2.8,-1.04),(2.8,-1.04),(2.8,1.04),(-2.8,1.04)]]],36.39,.07,axis='Y')
        text(mode,s,*dialMark(0,0,36.46),4.92,1.4,jet,'Y',pi-a)
    else:
        text(mode,s,*dialMark(0,0),.93 if s=='1' else 2 if len(s)==1 else 3.53,2.25 if len(s)==1 else 1.3,ivory,'Y',pi-a)
wire(mode,ivory,[(-15+8.42*cos(t*tau/110),36.39,.1+8.42*sin(t*tau/110)) for t in range(35,66)],.092)
# 19 click stops. Outer signs and minor strokes share a pitch circle.
for i in range(-9,10):
    a=i*radians(16)
    def evPoint(r,t=0):
        return -47+r*cos(a)-t*sin(a),35.018,-4.4+r*sin(a)+t*cos(a)
    if i%3:
        wire(ev,steel,[evPoint(r) for r in [6.9,7.8]],.109)
        continue
    if not i:disk(ev,ivory,*evPoint(7.38),.395,.07,'Y',.025)
    else:
        wire(ev,ivory,[evPoint(r) for r in [6.66,8.01]],.124)
        if i>0:wire(ev,ivory,[evPoint(7.33,t) for t in [-.67,.67]],.124)
    text(ev,str(abs(i//3)),*evPoint(5.21),1.01 if abs(i)==3 else 1.46,1.94,ivory,'Y',pi-a)
# E2 005 seen from the rear. Indicator remains stationary between the rings.
flutes(collar,x,y,45.97,30.71,10.1,236,depth=.36)
flutes(micro,x,y,37.4,31.22,4.53,152,depth=.36,skip=.89)
flutes(stop,x,y,24,30.96,6.39,146,depth=.65,skip=.84)
for g,z,r in [(collar,41,30.82),(fixed,27.84,31.06),(fixed,34.46,31.1),(micro,39.86,31.26),(mount,20.06,30.76)]:
    ring(g,jet,x,y,z,r,r-.45,.27,n=144)
band(mount,'35mm FULL-FRAME CMOS IMAGE SENSOR',30.444,15.42,1.29,39.1)
for i,label in enumerate(['2','2,8','4','5,6','8','11','16','22']):
    a=(3-i)*.185
    band(stop,label,31.1,23.88,2.07,{'2,8':4.19,'5,6':4.19,'11':1.92,'16':2.42,'22':2.84}.get(label,1.31),a)
for i in range(22):
    a=(9-i)*.185/3
    wire(stop,ivory,[(x-31.08*sin(a),31.08*cos(a),z) for z in (27.72,25.85 if i%3==0 else 26.7)],.077)
for t in [28.95,33.64]:box(fixed,ivory,x,31.05,t,.34,.065,2.03)
band(micro,'0,3m-',31.4,37.75,1.91,7.05,-.058)
wire(micro,ivory,[(x-3.66+1.38*cos(t*tau/42),sqrt(31.41**2-(-3.66+1.38*cos(t*tau/42))**2),37.71+.55*sin(2*t*tau/42)) for t in range(43)],.11)
band(micro,'0,2m-0,35m',31.4,37.75,1.91,15.16,-.57)
for a in [0,-.57]:wire(micro,ivory,[(x-31.36*sin(a),31.36*cos(a),z) for z in (34.89,36.35)],.12)
disk(fixed,jet,x,-31.11,31.5,1.2,.25,'Y',.1)
# Enamel ZEISS badge on the right tangent.
plate(fixed,cobalt,rect(-31.3,0,5,6.6,.25),x+31.09,.39,.09,axis='X')
badge=text(fixed,'ZEISS',x+31.32,0,31.3,4.6,1.47,ivory)
badge.rotation_euler=(Matrix.Rotation(pi/2,3,'Z')@badge.rotation_euler.to_matrix()).to_euler()
for r,h in [(27.6,54.2),(26.2,54.19),(23.71,51.58),(22.53,51.58)]:
    lathe(nameplate,anod,x,y,h,[(r-.36,0),(r+.36,0),(r+.36,.04),(r-.36,.04)],152)
for i in range(5):ring(nameplate,jet,x,y,51.78+i*.39,24.6,24.18,.17,n=132)
lathe(nameplate,rim,x,y,50.64,[(16.21,-.045),(21.13,-.045),(21.13,.045),(16.21,.045)],160)
for r,z in [(16.19,50.7),(21.28,50.88),(22.65,51.73),(23.16,51.74),(27.84,54.19)]:
    ring(nameplate,jet,x,y,z,r,r-.23,.26,n=160)
def legend(s,mid,width,r=18.45,h=2.38,m=ivory):
    weights=[.46 if c in 'il ' else .63 if c=='/' else 1 for c in s]
    a=radians(mid-width/2)
    for c,k in zip(s,weights):
        step=radians(width)*k/sum(weights);a+=step/2
        if c!=' ':
            hh=h if c.isupper() or c.isdigit() or c in 'l/φ' else h*.75
            rr=r+(hh-h)*.5
            text(nameplate,c,x+rr*sin(a),rr*cos(a),50.792,step*r*(.28 if c=='l' else .49 if c=='i' else .74),hh,m,'Z',-a)
        a+=step/2
legend('Carl Zeiss',0,56)
legend('Sonnar 2/35',121,69)
legend('φ49',-94,22)
legend('T',204,7,18.45,2.36,red)
for a in range(3):
    wire(nameplate,red,[(x+18.72*sin(radians(210))+k*cos(a*pi/3),18.72*cos(radians(210))+k*sin(a*pi/3),50.76) for k in [-1.02,1.02]],.106)
# E3 16, E4 LCD901 and control block 314. The rear thumb pad wraps the outside corner.
logo(display,13.6,-26.48,-15.439,12.1,2.04,'B')
plate(rear,anod,rect(-31,26.17,13.94,4.93,.68),-11.89,1.29,.1,[rect(-31,26.17,12.93,4.05,.26)])
text(rear,'Cyber-shot   DSC-RX1',5.8,27.6,-12.91,25.8,1.74,rim,'B')
pad=unit('ThumbPad','后握皮与录像键',(0,0,-66),(-48,13,-113))
# E11 06/13. The top of the grip rises into a bevel facing the side.
# Vary the section along the thumb rest; the inner edge clears the wheel.
pts=[];faces=[]
levels=[(-30.45,48.3,0),(-29.5,48.3,.05),(-27,48.3,.1),(-12,48.3,.13),
        (-8,48.1,.14),(-5,47.5,.19),(-2,46.3,.26),(1,44.35,.36),
        (4,41.82,.46),(6,40.36,.57),(8,39.52,.71),(10,39.35,.88),
        (12,39.35,1),(20,39.35,1),(22.4,39.35,.97),(23.12,39.35,.91),(23.55,39.35,.78),(23.77,39.35,.57)]
for i,(h,left,k) in enumerate(levels):
    profile=[(left,12.9),(left,14.04),(left+.34,14.46),
        (left+(50-left)*.65,14.62+k*2.69),(50.28,14.71+k*3.24),
        (51.52,14.58+k*3.48),(52.1,14.44+k*3.41),
        (52.52,14.34+k*3.03),(56.48,11.35+k*.74),(56.95,10.54+k*.38),
        (57.04,9.51),(56.71,8.55),(56.2,8.39),(54.71,11.36),(52.13,12.9)]
    n=len(profile)
    for u,d in profile:
        # Roll both exposed ends into the shoulder, not a square cutoff.
        rounding=max(0,(h-22.4)/1.37,(-h-28.3)/2.15)**2
        pts.append((-u+rounding*max(0,u-52)*.47,h,-d))
    if i:
        for j in range(n):
            a=i*n+j;b=i*n+(j+1)%n
            faces.append((a-n,b-n,b,a))
faces.extend([tuple(range(n)),tuple(range(len(pts)-n,len(pts)))])
rest=make(pad,rubber,pts,faces)
movie=node('MovieButton',pad,ctrl='movie')
# Rotate the recess and all button surfaces onto the same local normal.
def tilt(ob):
    ob.data.transform(Matrix.Translation(xyz((-54.5,16,-14.73)))@Matrix.Rotation(radians(53),4,'Z'))
    return ob
cut(rest,tilt(disk(pad,jet,0,0,0,2.91,8,n=72)))
bevel=rest.modifiers.new('Soft rubber edge','BEVEL')
bevel.width=.21;bevel.segments=4;bevel.limit_method='ANGLE';bevel.angle_limit=.65
tilt(disk(movie,jet,0,0,.87,2.86,1.61,b=.11,n=80))
tilt(ring(movie,anod,0,0,-.08,2.88,2.32,.44,n=80))
tilt(disk(movie,button,0,0,-.28,2.17,.52,b=.16,n=80))
tilt(disk(movie,red,0,0,-.556,.94,.04,b=.018,n=64))
btn=unit('RearKeys','背面控制轮与功能键',(0,0,-66),(-42,-18,-139))
for u,v,s,ctrl in [(-29.7,16.2,'AEL','ael'),(-29.7,5.4,'Fn','mode'),(-29.7,-25.6,'MENU','menu'),(-43.5,-25.6,'','delete')]:
    g=node(ctrl+'Key',btn,ctrl=ctrl)
    ring(g,anod,u,v,-12.41,4.11,3.29,1.68)
    disk(g,body,u,v,-13.53,3.5,2.07,b=.39,n=52)
    if s:text(g,s,u,v,-14.59,{'AEL':4.6,'Fn':2.92,'MENU':5.07}[s],1.62,ivory,'B')
    else:
        wire(g,ivory,[(u+i,v+j,-14.6) for i,j in [(-1.3,1),(-1,-1.5),(1,-1.5),(1.3,1),(-1.3,1)]],.13)
        box(g,ivory,u,v+1.62,-14.63,3.28,.24,.06)
        for i in [-1,1]:box(g,ivory,u+i*.34,v-.2,-14.63,.16,1.63,.06)
text(rear,'DISP',-36.5,1.55,-12.94,5.9,1.68,ivory,'B')
ring(rear,ivory,-34,20.55,-12.92,1.4,1.16,.045)
wire(rear,ivory,[(-34.91,19.63,-12.91),(-35.6,18.74,-12.91)],.17)
for i in range(3):
    for j in range(3):box(rear,ivory if (i+j)%2==0 else jet,-33.3-i,9.5+j*.81,-12.95,1,.81,.05)
wheel=node('ControlWheel',btn,(-36.5,-10.1,0),'selector')
disk(wheel,jet,-36.5,-10.1,-11.57,9.59,.44,b=.1,n=80)
ring(wheel,body,-36.5,-10.1,-13.1,9.17,4,2.74)
flutes(wheel,-36.5,-10.1,-13.76,8.89,1.92,40,depth=.52)
for r in [4.4,5.48,7.89,8.6]:ring(wheel,rim,-36.5,-10.1,-14.48,r,r-.16,.11)
disk(node('Ok',btn,ctrl='ok'),steel,-36.5,-10.1,-14.25,3.72,1.67,b=.32)
play=node('Playback',btn,ctrl='play')
plate(play,anod,rect(-15.4,27.9,10.15,6.1,3),-13.4,1.81,.29)
plate(play,rim,rect(-15.4,27.9,7.4,3.55,1.5),-14.6,.7,.23)
plate(play,ivory,rect(-15.4,27.9,3.7,2.94,.1),-14.99,.041,holes=[rect(-15.4,27.9,3.28,2.51,.08)])
plate(play,ivory,[(-15,26.93),(-16.54,27.9),(-15,28.87)],-14.99,.045)
flashKey=node('FlashRelease',btn,ctrl='flash')
plate(flashKey,jet,rect(32.2,27.86,7.35,4.8,2.35),-12.9,.6,.08)
disk(flashKey,rim,33.5,27.86,-13.53,2.5,1.44,b=.25)
plate(flashKey,ivory,[(33.8,29.7),(34.38,27.5),(33.49,27.5),(33.88,26.14),(32.34,28.17),(33.35,28.17),(32.99,29.7)],-14.29,.07)
ctrl=unit('ControlDial','后指令拨轮',(0,16,0),(-21,37,-36),True)
d=node('RearDial',ctrl,(-31,0,-9.2),'speed')
disk(d,anod,-31,26.17,-9.2,6.51,3.62,'Y',.19,72)
flutes(d,-31,26.17,-9.2,6.42,3.39,60,'Y',.39)
# E4 bottom 251–260. Thumb latch slides towards the centre.
lock=node('Latch',hinge,(-46,-32.7,7),'battery')
plate(hinge,jet,rect(-45.8,-6.1,9.31,7.5,1.5),-32.71,.42,.1,axis='Y')
top(lock,rim,-46.7,6.1,3.6,6.75,-33.11,.71,.14,.61)
for u in [-1,0,1]:box(lock,body,-46.7+u,-33.49,6.1,.32,.23,4.88,.09)


text(hinge,'SD',-30,-32.75,-1,5.9,2.6,rim,'D')
for v in [0,2]:box(hinge,rim,-15.4,-32.78,v,3,.28,.61,.11)
socket=unit('TripodSocket','三脚架螺座',(0,-65,0),(3,-72,13),True)
disk(socket,jet,x,-28.55,0,3.61,.32,'Y')
ring(socket,steel,x,-30.68,0,4,3,4.14,'Y')
for i in range(7):ring(socket,chrome,x,-32.52+i*.59,0,3.07,2.7,.32,'Y')
for v in [-9,-6,6,9]:top(base,jet,x,v,21,.92,-32.79,.28,.092,.45)
for v in [-3,0,3]:
    for u in [-10.4,10.4]:top(base,jet,x+u,v,9.2,.95,-32.79,.28,.09,.46)
for u,z in [(-38,-8.5),(-6,-7.5),(-6,7.5),(21,7.5),(46,0),(46,-7.5)]:screw(base,u,-32.73,z,'Y',-1,1.52)
top(base,body,35.6,-4.47,17.6,6.86,-32.72,.08,.02)
text(base,'SONY   DSC-RX1',35.6,-32.87,-5.3,15,1.44,ivory,'D')
text(base,'3.6 V    MADE IN JAPAN',35.6,-32.87,-2.95,14.1,.86,ivory,'D')
# E4 401–407. Jack door and hinge sit beyond the forward shell return.
ports=unit('JackCover','侧接口盖与铰轴',(16,0,0),(67,-6,0))
plate(ports,jet,rect(1.7,-9.95,16,38.9,1.5),56.65,.55,.13,axis='X')
plate(ports,body,rect(1.7,-9.95,15.42,38.29,1.24),57,.54,.12,axis='X')
plate(ports,anod,rect(-3.2,-9.95,1.1,15,.53),57.26,.35,.08,axis='X')
screw(shell,56.68,13,2.4,'X',1,1.18)

# Lens cell. Black stepped seats terminate outside the corresponding clear radius.
front=optic('FrontCell','前镜组压圈与消光筒',210)
lathe(front,jet,x,y,0,[(15.95,44.81),(15.95,47.92),(15,47.92),(15,48.8),(14.55,48.8),(14.55,44.35),(10.39,44.35),(10.39,44.81)],128)
# E9: four fasteners under the name ring. The open sides clear both drives.
for i in range(4):
    a=pi/4+i*pi/2
    u,v=x+20*cos(a),20*sin(a)
    plate(front,anod,[(x+t*cos(a)-b*sin(a),t*sin(a)+b*cos(a)) for t,b in [(15,-2.45),(21,-2.45),(22,-1.45),(22,1.45),(21,2.45),(15,2.45)]],46,2.15,.12)
    screw(front,u,v,47.1,r=1.21)
    disk(front,rim,u,v,37.6,1.88,14.7,b=.14)
    ring(front,steel,u,v,30.28,1.76,1.1,.63)
for z,r in [(44.47,11.2),(44.47,12.3),(44.47,13.6),(48.97,14.85)]:
    ring(front,anod,x,y,z,r,r-.28,.35,n=100)
middle=optic('RearCell','中后组阶梯支座',90)
lathe(middle,jet,x,y,0,[(21.98,6),(21.98,10.3),(15.52,10.3),(15.52,29.9),(11.12,29.9),(11.12,23.65),(14.75,23.65),(14.75,10.1),(20.4,10.1),(20.4,6)],112)
for name,title,n,z,station in [('Aperture','九叶圆形光圈',9,36.1,150),('Leaf','镜间快门（示意）',5,32.7,141)]:
    g=optic(name,title,station)
    ring(g,anod,x,y,z,15.88,11,2.58,n=120)
    ring(g,steel,x,y,z+1.31,15.74,15.26,.17,n=96)
    ring(g,jet,x,y,z+1.38,15.21,10.62,.17,n=96)
    for i in range(n):
        a=tau*i/n
        def xy(u,v):return x+u*cos(a)-v*sin(a),u*sin(a)+v*cos(a)
        u,v=xy(14.3,0)
        p=node(('Iris' if n==9 else 'Petal')+str(i),g,(u,v,z))
        disk(g,steel,u,v,z+1.53,.51,.22,b=.06,n=20)
        # Offset leaves in depth, keeping the central opening concentric.
        blade=[(14.9,-.9),(15.25,2),(10,11.33),(5,12.76),(-1.5,12.45),(-3.8,10.56),(-2.85,8.95),(1.3,8.74),(6,7.22),(10.6,3.36),(13.5,-.85)]
        plate(p,dark if i%2 else rim,[xy(a,b) for a,b in blade],z+(i-n/2)*.095,.069)
        disk(p,anod,u,v,z,.49,.98,n=20)
# E4 55–66 / E5 DSC2447. The imager's component side faces the rear LCD.
frame=unit('Chassis','镜后法兰与感光器定位框',(0,0,0),(0,0,-19),True)
plate(frame,steel,rect(x,0,54,51.2,6.25),-.46,3.8,.22,[circle(x,y,22.24,100)])
ring(frame,anod,x,0,-2.48,23.71,22.13,.46,n=128)
for i in range(4):
    u=x+(-21.6 if i<2 else 21.6);v=(-18.8 if i%2 else 18.8)
    screw(frame,u,v,-2.44,sign=-1,r=1.32)
low=unit('LowPass','光学低通滤镜和遮光框',(0,0,-10),(0,0,-34),True)
plate(low,ink,rect(x,0,43,31,2),-3.28,.79,.08,[rect(x,0,36.2,24.3,.55)])
box(low,filterGlass,x,0,-3.22,36.27,24.38,.59,.13)
chip=unit('Imager','IC005 Exmor CMOS 与定位背板',(0,0,-21),(0,0,-51),True)
plate(chip,rim,rect(x,0,50,43,1.7),-5.32,1.12,.15)
box(chip,jet,x,0,-4.6,41,30,.4,.12)
box(chip,brass,x,0,-4.32,37.23,25.27,.19,.05)
box(chip,sensor,x,0,-4.1,35.8,23.9,.26,.09)
# CD-1001. The board is not the sensor package. Two separate tails leave
# the edge nearest the main board, and a third socket faces the lens flex.
cd=detail(chip,'SensorPCB','CD-1001 感光与镜头驱动板',(0,0,-6),'E4 55 / E5 2447')
plate(cd,jade,[(x+u,v) for u,v in [(-21,-16),(-21,17),(-10,17),(-10,18),(10,18),(10,17),(21,17),(21,-17),(10,-17),(10,-16),(-10,-16),(-10,-17),(-19,-17)]],-6.21,.66,.08)
def socketRow(g,u,v,z,length,count):
    box(g,ivory,u,v,z,2.46,length,.68,.08)
    box(g,ink,u,v,z-.38,.64,length-.66,.23)
    for i in range(count):
        box(g,brass,u+1.02,v+(i-(count-1)/2)*(length-.67)/count,z-.37,.47,.12,.16)

def package(g,u,v,z,w,h,face=-1):
    box(g,ink,u,v,z,w,h,.62,.085)
    disk(g,steel,u+w*.33,v+h*.32,z+face*.318,min(.21,w*.07),.025,n=12)
    if g.name in ('CDIC0','SignalDSP','CDIC1','CDIC2'):
        # IC104 and IC801 use array contacts, IC102/103 have 2 x 3 pads.
        n,m=(3,2) if w<3 else (10,10) if w<6 else (13,13)
        for i in range(n):
            for j in range(m):
                disk(g,steel,u+w*((i+.5)/n-.5),v+h*((j+.5)/m-.5),z-face*.34,.126,.11,n=8)
        return
    for sign in [-1,1]:
        for i in range(int(h/.58)):
            box(g,steel,u+sign*(w*.5-.03),v-h*.5+.33+i*.58,z-face*.19,.39,.18,.17)

def smd(g,u,v,z,n,dx,dy):
    for i in range(n):
        a=u+dx*i;b=v+dy*i
        box(g,steel,a,b,z,.64,1.05,.25)
        box(g,brass if i%3 else ink,a,b,z,.67,.64,.32)
        disk(g,brass,a+.47,b+.37,z+.11,.11,.18,n=10)

# Developed strip with continuous bends in the X/Z plane, exposed tail
# and parallel traces. Endpoints land on the connector centre lines.
def ribbonXZ(g,path,v,width,n):
    pts=[];faces=[]
    for i,(u,z) in enumerate(path):
        a,b=path[max(0,i-1)];c,d=path[min(i+1,len(path)-1)]
        k=.066/max(.001,sqrt((d-b)**2+(c-a)**2))
        for m,l in [(-1,-1),(1,-1),(1,1),(-1,1)]:
            pts.append((u+m*k*(b-d),v+l*width/2,z+m*k*(c-a)))
        if i:
            for j in range(4):
                t=i*4+j;f=i*4+(j+1)%4
                faces.append((t-4,f-4,f,t))
    faces.extend([(0,1,2,3),(-4+len(pts),-3+len(pts),-2+len(pts),-1+len(pts))])
    make(g,copper,pts,faces)
    for i in range(n):
        yy=v+width*((i+.5)/n-.5)*.91
        if g.name=='LensFlex':
            # Use the outside normal at every bend so copper follows the fold.
            trace=[]
            for j,(u,z) in enumerate(path):
                a,b=path[max(0,j-1)];c,d=path[min(j+1,len(path)-1)]
                k=.084/max(.001,sqrt((d-b)**2+(c-a)**2))
                if path[-1][1]>path[0][1]:k=-k
                trace.append((u+k*(b-d),yy,z+k*(c-a)))
            wire(g,foil,trace,.047)
        else:wire(g,foil,[(u,yy,z-.065) for u,z in path],.038)
        for u,z in [path[0],path[-1]]:box(g,brass,u,yy,z-.08,.87,.16,.052)

for i,(dx,v,h,pins,title) in enumerate([(18.4,0,20.8,40,'镜头软板插座'),(-17.2,6.85,14,61,'CN201 图像信号插座'),(-17.2,-10,8.76,40,'CN202 驱动接口')]):
    g=detail(cd,'SensorSocket'+str(i),title,((i-1)*6,0,-9),'E5 2447 / E8 CD-1001')
    socketRow(g,x+dx,v,-6.86,h,pins)
for i,(name,u,v,w,h) in enumerate([('IC104 光圈及快门驱动',10.75,8.44,5.42,5.32),('IC102 对焦驱动 A 相',8.66,1.4,2.35,2.35),('IC103 对焦驱动 B 相',12.25,1.4,2.35,2.35),('IC901 感光板稳压器',-9.83,12.6,2.41,2.37),('IC902 感光板稳压器',-8.92,-7.84,2.2,2.24),('IC903 感光板稳压器',-11.91,3.6,2.18,2.22),('IC904 感光板稳压器',-8.77,3.6,2.18,2.22)]):
    g=detail(cd,'CDIC'+str(i),name,(10 if u>0 else -9,(i%3-1)*4,-15-i%2*5),'E8 CD-1001 / E5 2447')
    package(g,x+u,v,-6.88,w,h)
for u,v,n in [(7,14,9),(7,12,9),(7,-10,9),(7,-12,8),(7,-14,9),(7,-6,7),(7,-4,6),(-15,15.44,8),(-15,-14,8),(-15,-12,7),(-14,-4.5,6),(-14,-2.3,6),(-14,6.17,6),(-15,11,3)]:
    smd(cd,x+u,v,-6.72,n,1.04,0)
for s in [-1,1]:
    for j in range(8):
        wire(cd,brass,[(x+s*u,v-j*.33,-6.562) for u,v in [(6,3),(10,5.2),(14,5.2),(16,7.2)]],.029)
    for j in range(18):disk(cd,brass,x+s*20.29,15-j*1.74,-6.559,.17,.046,n=10)

seal=detail(low,'SensorSeal','低通滤镜周边密封垫',(0,0,-6),'E4 57')
plate(seal,rubber,rect(x,0,42.4,29.5,.9),-3.8,.19,.028,[rect(x,0,36.24,24.43,.44)])
g=detail(frame,'LightMask','法兰内侧遮光垫',(0,0,-7),'E4 66')
plate(g,jet,rect(x,0,44.2,33.01,1.15),-2.76,.13,.023,[rect(x,0,40.62,28.76,.57)])
g=detail(frame,'Shims','感光器三点校准垫片组',(0,0,7),'E4 54')
for a,b in [(-21.6,18.8),(-21.6,-18.8),(21.6,18.8)]:
    plate(g,brass,[(x+a+u,b+v) for u,v in [(-1.9,-2),(-1.9,2),(1.96,2),(1.96,1),(-.65,1),(-.65,-1),(1.96,-1),(1.96,-2)]],-2.68,.14,.02)
for i,(v,w,v2) in enumerate([(6.85,12.74,-6.18),(-10,7.69,-6.19)]):
    g=detail(cd,'SensorTail'+str(i),['CN-1010 图像传输排线','CN-1011 驱动控制排线'][i],(-24,0,-10),'E4 '+str(58+i)+' / E8 4-1')
    ribbonXZ(g,[(-9.8,-7.36),(-12,-7.36),(-15,-7.75),(-19,-7.75),(-22.8,v2),(-24.3,v2)],v,w,19 if not i else 13)
# E5/E9/E10: flexible PCB, folded back into the CD-1001 connector.
flexLens=optic('LensFlex','镜头柔性 PCB 与折返排线',91)
flexLens['explode']=[0.,57.,91.]
flexLens['source']='E5 2449 / E9 142410, 142698–9 / E10'
ribbonXZ(flexLens,[(x+23.4,22),(x+23.4,16),(x+21.6,13.8),(x+21.6,11.4),(x+22.32,10.3),(x+22.32,4.6),(29.7,3.9),(33.32,3.45),(34.1,2.54),(34.1,-5.4),(33.6,-7.39),(26,-7.39)],0,16.12,24)
g=detail(flexLens,'TailInsulator','镜头排线隔离护片',(0,0,0),'E4 68 / E5 2447')
plate(g,steel,rect(30.4,0,6.8,17,.67),-7.68,.21,.043)
strap=unit('HeatStrip','感光板铜质压片',(0,0,-28),(0,-8,-67),True)
plate(strap,bronze,[(x+a,b) for a,b in [(-11,22),(11,22),(11,17),(5,17),(5,-14),(11,-14),(11,-22),(-11,-22),(-11,-14),(-5,-14),(-5,17),(-11,17)]],-7.47,.55,.1,[rect(x,10.5,3.16,8,1.5),rect(x,-6,3.16,12,1.5)])
for v in [20,-20]:box(strap,bronze,x,v,-6.67,19,2.4,1.07,.13)
shield=unit('Shield','主框架与屏蔽片',(0,0,-42),(0,0,-86),True)
plate(shield,steel,rect(1.3,.5,93,47,2.54),-8.72,.66,.1,[rect(-36.5,-10.1,19.4,20,1),rect(-33,15,7,6,.5)])
plate(shield,bronze,rect(9,.2,59.4,47.5,.86),-9.18,.25,.09)
for v in [-22.4,23.4]:box(shield,steel,8,v,-7.07,60,.67,3.44,.09)
# Battery bay, edge board, control flex and LCD ribbon.
main=unit('PCB','SY-1001 主板',(0,0,-13),(-82,4,-38),True)
# E5 DSC2449. Rear view: blue, notched power/logic board to the right.
plate(main,pcb,[(-48.5,-21),(-48.5,20),(-45,20),(-45,24),(-40,24),(-40,22),(-28,22),(-28,25),(-23,25),(-23,18),(-22,18),(-22,-22),(-28,-22),(-28,-25),(-34,-25),(-34,-22),(-45,-22),(-45,-21)],-4.68,.93,.074,[circle(u,v,1.09) for u,v in [(-42.42,21),(-25.46,22),(-31,-22)]])
for u,v in [(-42.42,21),(-25.46,22),(-31,-22)]:
    ring(main,brass,u,v,-5.19,2.06,1.11,.15)
    screw(main,u,v,-5.32,sign=-1,r=.94)
for i,(u,v,h,n,label) in enumerate([(-46.5,2,23,60,'CN704 后部控制座'),(-24.37,6.85,15,61,'CN401 信号座'),(-24.37,-10,9.68,40,'CN402 控制座'),(-42,-17,7.17,16,'液晶排线插座')]):
    g=detail(main,'BoardSocket'+str(i),label,(-7 if i==0 else 7,0,-11),'E5 2449 / E8 SY-1001')
    socketRow(g,u,v,-5.5,h,n)
# Opposite face of the main board, BGA contact pattern is illustrative.
cpu=detail(main,'Processor','IC202 图像处理器及主控',(0,1,17),'E8 SY-1001 3–5/9')
box(cpu,ink,-35,5,-3.69,14.3,14.3,.75,.14)
box(cpu,dark,-35,5,-3.26,12,12,.18,.067)
disk(cpu,ivory,-29.11,10.92,-3.29,.3,.09,n=16)
for i in range(17):
    for j in range(17):
        if 3<i<13 and 3<j<13:continue
        disk(cpu,brass,-41.4+i*.8,-1.4+j*.8,-4.14,.18,.16,n=8)
for i,(u,v,w,h,name) in enumerate([(-36,13,4.62,4.2,'IC051 接口控制'),(-41.61,11.64,3.27,3.81,'IC052 供电选择器'),(-38,-10.4,4.39,4,'IC203 音频处理器'),(-32.28,-9.82,3.25,3.2,'IC751 反相器'),(-32.61,14.3,1.59,2.6,'IC755 接口电平转换'),(-39.64,-4.27,3.13,3.14,'L002 功率电感'),(-34.5,-4.27,3.18,3.14,'L008 功率电感')]):
    g=detail(main,'PowerIC'+str(i),name,((i%3-1)*9,6-i*2,-18-i%2*8),'E8 SY-1001 / E5 2449')
    if i<5:package(g,u,v,-5.5,w,h)
    else:
        box(g,steel,u,v,-5.31,w+.58,h-.55,.24,.07)
        box(g,dark,u,v,-5.8,w,h,.98,.29)
        disk(g,ink,u+.23,v-.19,-6.31,.85,.055,n=18)
# Additional functional packages on the reverse side. E8 4-1, 4-2
# establish the board and signal path, not measured package dimensions.
for i,(name,label,u,v,w,h) in enumerate([
    ('SignalDSP','IC801 图像信号处理',-34,-10.14,9.24,9.46),
    ('Converter','IC001 DC/DC 电源控制',-43.17,-8.74,5.39,5.72),
    ('VideoTX','IC752 视频发送器',-25.31,-6.84,3.96,3.57),
    ('MasterClock','X001 主时钟晶振',-39.4,16.63,4.33,2.75),
    ('SystemClock','X206 系统晶振',-32.49,16.81,3.22,2.78),
    ('ShoeSwitch','Q051 取景器与闪灯切换',-26.43,15.18,2.42,2.34),
    ('HDMIDDC','Q206 HDMI 总线电平转换',-26.84,-14.36,2.08,2.47),
    ('HDMICEC','Q207 HDMI 控制线电平转换',-26.84,-17.95,2.08,2.46),
    ('JackDetect','Q701 外接麦克风检测',-43.4,-16.78,2.88,2.6)]):
    g=detail(main,name,label,((i%3-1)*9,4*(i//3-1),21+8*(i%3)),'E8 4-1 / 4-2')
    if 'Clock' in name:
        box(g,ink,u,v,-4.07,w,h,.27,.1)
        plate(g,chrome,rect(u,v,w-.32,h-.34,.77),-3.67,.55,.09)
        disk(g,ink,u+.67,v,-3.37,.18,.053,n=12)
    else:package(g,u,v,-3.87,w,h,1)
for i,(name,label,u,v,w,h) in enumerate([
    ('Accel','SE302 三轴加速度传感器',-3.1,9.22,2.91,2.94),
    ('Temp','TH201 感光板测温元件',-4.4,-6.78,1.18,1.66)]):
    g=detail(cd,name,label,(-12,9-i*16,-22),'E8 4-1')
    package(g,u,v,-6.88,w,h)
g=detail(main,'BoardPad','主板导热垫',(-1,0,-13),'E4 53 / E5 2449')
box(g,ivory,-36,4.7,-5.62,9.47,5.31,.82,.15)
for u,v,n in [(-43,18.28,14),(-43,16.6,12),(-43,8.51,12),(-43,.35,14),(-42,-1.43,12),(-38,-14.88,10),(-38,-17.1,10),(-38,-18.8,8),(-31,3.36,4),(-31,5.56,4),(-31,7.8,4),(-31,10.1,4)]:
    smd(main,u,v,-5.34,n,1.03,0)
for j in range(12):
    wire(main,brass,[(-45,-7+j*.33,-5.156),(-41,-7+j*.33,-5.156),(-37,-11+j*.33,-5.156),(-31,-11+j*.33,-5.156),(-26,-16+j*.33,-5.156)],.033)
    disk(main,brass,-27.22,-1+j*1.31,-5.2,.16,.11,n=10)
for u,v in [(-44.1,-12.1),(-38.4,-20),(-31.3,20),(-29.3,-5.6)]:
    for i in range(4):disk(main,brass,u+i*.81,v,-5.22,.31,.09,n=16)
cardBoard=detail(bay,'CardBoard','SY-1002 存储卡电路板',(-20,0,6),'E4 357 / E8 4-1')
plate(cardBoard,jade,[(-49,-24),(-49,17),(-45,17),(-45,20),(-25,20),(-25,16),(-19,16),(-19,-23),(-25,-23),(-25,-26),(-45,-26),(-45,-24)],-.33,.53,.06)
for i in range(8):
    wire(main,brass,[(-25.74,11.4-.33*i,-5.17),(-29.2,11.4-.33*i,-5.17),(-31.8,14-.33*i,-5.17),(-35.1,14-.33*i,-5.17)],.037)
    wire(main,brass,[(-45.28,9.94-.3*i,-5.17),(-43.34,9.94-.3*i,-5.17),(-40.32,12.96-.3*i,-5.17)],.036)
    wire(main,brass,[(-25.71,-11.7+.3*i,-5.17),(-28.21,-11.7+.3*i,-5.17),(-31.18,-8.73+.3*i,-5.17)],.036)
g=detail(cardBoard,'CardCage','SD / Memory Stick 卡槽屏蔽笼',(0,-13,-17),'E4 357 / E8 SY-1002')
plate(g,steel,rect(-34,-14,24.7,29.3,1),-3.22,.2,.044,[rect(-34,-16,13.5,14,1)]+[rect(-34+i,-4,2.46,5,.3) for i in (-8,-4,0,4,8)])
for i in [-1,1]:box(g,steel,-34+i*12.26,-14,-1.92,.28,29,2.58,.07)
g=detail(cardBoard,'CardContacts','存储卡读写簧片座',(-16,6,-12),'E8 SY-1002')
box(g,ink,-34,3,-2,23,5,2,.3)
for i in range(9):
    u=-43.7+2.38*i
    wire(g,brass,[(u,4.9,-1),(u,2.17,-2.76),(u,-.55,-3.05)],.24)
g=detail(bay,'CardTail','CN-1012 存储卡板软排',(-14,22,-13),'E4 355 / E8 CN705')
ribbonXZ(g,[(-44.7,-.67),(-50.47,-.74),(-51.43,-1.42),(-51.43,-4.71),(-50.65,-5.7),(-46.41,-5.94)],10.74,9.41,18)
g=detail(bay,'BatteryContact','BT901 电池触点座',(0,14,6),'E4 BT901')
top(g,jet,-34,5,26,6,16.41,3.6,.21)
for u in [-44,-34,-24]:
    wire(g,brass,[(u,16.11,3.4),(u,14.45,4.27),(u,14.29,5.8),(u,15.81,6.71)],.27)
g=detail(bay,'PowerTail','BT-2000 电池软板',(-7,20,-1),'E4 356 / E8 BT-2000')
top(g,copper,-35,4,22,6,18.34,.2)
box(g,copper,-35,19.92,1.14,22,3.25,.21)
top(g,copper,-35,-1.96,22,6.4,21.46,.2)
for i in range(3):
    u=-43+8*i
    wire(g,brass,[(u,18.47,6),(u,18.47,1.25),(u,21.59,1.25),(u,21.59,-5.1)],.17)
g=detail(bay,'BatteryCatch','电池止退拨爪',(6,-12,4),'E4 353')
box(g,cobalt,-16.84,-29.8,5,3,2,5,.43)
disk(g,steel,-16.91,-25.1,5,.8,8,'Y')
g=detail(bay,'CatchSpring','电池止退扭簧',(15,-14,4),'E4 354')
coil(g,-16.91,-23,5,1.07,2,5,'Y',.16)
g=detail(bay,'CellSpring','电池推出锥簧',(-6,11,19),'E4 352')
wire(g,steel,[(-39+(2.5+.013*i)*cos(i*.31),14.32+i*.042,5+(2.5+.013*i)*sin(i*.31)) for i in range(95)],.16)
for i in [0,1]:
    g=detail(bay,'BayBrace'+str(i),('仓体上部定位架','仓体折边支撑框')[i],(-17-i*12,0,-24-i*9),'E4 '+str(359+i))
    plate(g,steel,rect(-35,10-i*20,33,22,1.3),-3.81,.21,.045,[rect(-35,10-i*20,29,17.52,.69)])
    box(g,steel,-51.43,10-i*20,-.93,.27,19.8,5.68,.05)
ribbon=unit('DisplayRibbon','液晶屏宽排线',(0,0,-57),(-23,-9,-101),True)
ribbonXZ(ribbon,[(-19,-10.28),(-23,-9.68),(-39.48,-9.68),(-41,-9.1),(-42,-7.15),(-42,-6.04)],-15.41,7.2,17)
# Rear control switch block, LCD perimeter gasket and playback rocker.
keys=detail(btn,'RearPCB','后盖按键电路板',(0,0,34),'E4 304',False)
plate(keys,pcb,[(-49,-29),(-25,-29),(-25,19),(-29,19),(-29,22),(-49,22)],-10.64,.52,.1,[circle(-36.5,-10.1,3)])
for u,v in [(-29.7,16.2),(-29.7,5.4),(-29.7,-25.6),(-43.5,-25.6),(-44,17)]:
    disk(keys,brass,u,v,-11.01,2.56,.23,b=.06)
    ring(keys,steel,u,v,-11.16,2.26,1.67,.19)
g=detail(cardBoard,'ClockRTC','X101 实时时钟晶振',(-18,11,12),'E8 4-1')
box(g,ink,-29,10,-.79,3.6,2.4,.31,.09)
plate(g,chrome,rect(-29,10,3.4,2.2,.56),-1.25,.61,.11)
g=detail(cardBoard,'CardDetect','卡插入检测开关',(-12,-8,-19),'E8 4-1')
box(g,blk,-21.5,2,-1.45,2.2,4.9,1.6,.17)
wire(g,brass,[(-21.8,3.6,-2.4),(-21.8,1.52,-2.4),(-22.5,.21,-2.4)],.23)
g=detail(cardBoard,'CardLed','D001 存储卡读写灯',(-10,-18,-21),'E8 4-1')
box(g,ivory,-22.24,-22.14,-1.44,2.5,1.71,1.49,.18)
box(g,lamp,-22.24,-22.14,-2.28,1.39,1.15,.35,.11)
for i in range(5):smd(keys,-46,4+2*i,-10.97,6,1.22,0)
g=detail(keys,'KeyFlex','后盖按键连接排线',(18,0,8),'E4 304 / E8 CN704',False)
ribbonXZ(g,[(-48, -10.45),(-50.3,-9.89),(-50.41,-6.51),(-49.66,-6),(-46.5,-6)],-1.73,6.14,11)
g=detail(btn,'WheelPlate','控制轮承载板',(-14,3,17),'E4 314',False)
plate(g,rim,rect(-36.5,-8.56,22,42,1.33),-11.19,.34,.06,[circle(-36.5,-10.1,9.37)]+[circle(a,b,3.41) for a,b in [(-29.7,5.4),(-29.7,-25.6),(-43.5,-25.6)]])
g=detail(btn,'RearEncoder','后轮分段触点盘',(0,-10,24),'E4 314 / E8 JOGDIAL',False)
ring(g,copper,-36.5,-10.1,-11.26,8.55,3.66,.27)
for i in range(24):
    a=i*tau/24
    wire(g,brass,[(-36.5+r*cos(a),-10.1+r*sin(a),-11.44) for r in (5,7.91)],.17)
g=detail(rear,'PlayPivot','回放按键支板',(-3,14,9),'E4 318',False)
plate(g,steel,rect(-15.4,27.9,12.6,4.62,.51),-10.46,.38,.08,[circle(-19.81,28,.66),circle(-11,28,.66)])
box(g,brass,-15.4,28,-10.23,3.6,2.78,.21,.05)
g=detail(rear,'StrobeSlide','闪光释放滑轨',(0,13,11),'E4 320',False)
plate(g,steel,rect(32.2,27.86,12,5,.52),-10.45,.39,.08,[rect(32.2,27.86,6.23,2.8,1.3)])
box(g,rim,33.5,27.86,-9.53,1.67,2.13,2.21,.1)
g=detail(display,'DisplaySeal','屏幕周边缓冲圈',(0,0,11),'E4 315',False)
plate(g,rubber,rect(13.6,-3.3,75.11,56.6,1.31),-11.02,.4,.06,[rect(13.6,-3.3,74,55.51,.89)])
g=detail(pad,'MovieCarrier','录像键内侧托架',(-13,3,26),'E4 309',False)
plate(g,steel,rect(-52.06,16,5.91,9,1),-10.47,.45,.08,[circle(-52.55,16,1.92)])
g=detail(pad,'RearGripBacking','后握皮衬片',(-22,0,-8),'E4 313',False)
plate(g,anod,[(-53.35,-28),(-49,-30),(-49,-7),(-40,10),(-40,23),(-53.35,23)],-12.99,.29,.06,[circle(-51.1,16,1.94)])
upper=unit('ControlFlex','顶控开关软板',(0,8,0),(1,28,7),True)
plate(upper,copper,[(-51,-10),(-28,-10),(-28,-6),(-20,-6),(-20,-9),(-9,-9),(-6,-6),(-6,9),(-44,9),(-51,7)],29.4,.31,.054,axis='Y')
for i in range(8):box(upper,foil,-26,29.59,-4.1+i*.49,31,.065,.12)
for i,(u,v,r,title) in enumerate([(-47,-4.4,6.2,'补偿盘触点'),(-32.8,4.8,4.53,'快门两段触点'),(-15,.1,7.77,'模式盘编码触点')]):
    g=detail(upper,'Encoder'+str(i),title,(i*7-8,10,10),'E4 164 / E8 4-2')
    ring(g,steel,u,30.18,v,r,1.65,1.15,'Y')
    disk(g,brass,u,30.87,v,1.5,1,'Y',.12)
    ring(g,brass,u,30.81,v,r-.7,r-1.2,.13,'Y')
    for j in range(16):
        a=j*tau/16
        wire(g,brass,[(u+k*cos(a),30.85,v+k*sin(a)) for k in [r-1.55,r-2.65]],.17)
    if i!=1:
        det=detail(upper,'Detent'+str(i),['补偿盘定位簧珠','','模式盘定位簧珠'][i],(0,16,-13),'E4 157–158 / 162–163')
        coil(det,u+3,31,v,.63,1.71,5,'Y')
        disk(det,chrome,u+3,32.15,v,.64,1.15,'Y',.47)
g=detail(upper,'ButtonBase','顶控开关底板',(0,-8,0),'E4 165')
top(g,steel,-28,1,45,17,28.81,.59,.1,1.18,[circle(-15,0,5),circle(-32.8,-4.8,3),rect(-44,3,7,6,.4)])
g=detail(upper,'HotshoeBoard','II-2001 热靴及闪灯控制软板',(13,4,-12),'E4 154 / E8 II-2001')
top(g,copper,6,-1,25.3,15,30.82,.21,.06)
top(g,copper,-13.33,-7.6,18.2,3,30.82,.21,.06)
box(g,copper,-21,26.69,-7.6,7,8.4,.2)
ribbonXZ(g,[(-21, -7.6),(-23,-7.6),(-25,-6.31),(-27,-5.91)],21.71,2.27,5)
for j in range(10):box(g,foil,5,30.97,-6+j*.83,23,.085,.17)
g=detail(upper,'ShoeFrame','热靴下承板',(17,-6,-11),'E4 170')
top(g,steel,8,-1,32.4,17,30.31,.64,.12,1.07,[rect(x,1,18,12,1.04),circle(21.22,-1,1.48)])
g=detail(upper,'ShoeStay','热靴前支架',(19,-12,-3),'E4 171')
top(g,rim,x,8,23.2,4.7,29.67,.58,.06,.45,[rect(x,-8,15,2,.23)])
for sign in (-1,1):box(g,steel,x+sign*10.68,28.03,8,.61,3.19,4,.08)
mic=detail(upper,'MicFlex','MIC-2000 立体声麦克风软板',(13,-2,24),'E4 173 / E8 MIC-2000')
plate(mic,copper,[(-9,-10),(-7,-11),(-5,-11),(-5,-7),(20,-7),(20,-11),(24,-11),(24,-6),(12,-6),(12,-2),(9,-2),(9,-6),(-9,-6)],28.91,.19,.04,axis='Y')
for i,u in enumerate([-7.6,22.6]):
    g=detail(mic,'Mic'+str(i),['MIC001 右声道拾音器','MIC002 左声道拾音器'][i],(i*7-3,12,1),'E4 172 / E8 MIC-2000')
    disk(g,steel,u,30.17,9.8,1.96,2.1,'Y',.16)
    ring(g,rubber,u,31.24,9.8,2.04,1.06,.64,'Y')
    for a in range(6):disk(g,jet,u+.53*cos(a*tau/6),31.27,9.8+.53*sin(a*tau/6),.14,.15,'Y',n=10)
g=detail(assist,'AssistCup','辅助灯导光套',(7,6,-8),'E4 205')
ring(g,blk,-22.5,22.6,10.22,2.32,1.54,3.39)
g=detail(fm,'FocusContact','对焦切换底座及开关',(7,0,-10),'E4 201–203')
plate(g,steel,rect(47.6,-18.6,10,10,2.3),9.34,.42,.064,[circle(47.6,-18.6,2.63)])
ring(g,copper,47.6,-18.6,9.74,4.08,1.72,.32)
dial['stops']=[0.,.44,.937]
for a in dial['stops']:
    disk(g,brass,47.6-3*cos(a-pointer),-18.6-3*sin(a-pointer),9.94,.54,.22)
jk=unit('JackBoard','JK-1002 软板与侧面接口',(7,0,0),(34,0,-24),True)
plate(jk,copper,rect(1,-9.6,13.42,39,1.06),49.1,.37,.072,axis='X')
for i,(v,w,name) in enumerate([(2,6.72,'Micro USB 接口'),(-7,7.47,'Micro HDMI 接口')]):
    g=detail(jk,'Jack'+str(i),name,(13,4-i*6,0),'E4 407 / E3 18')
    plate(g,steel,rect(0,v,w,3.8,.7),52.2,5.1,.12,[rect(0,v,w-1,2.9,.52)],'X')
    box(g,blk,52.41,v,0,3.4,.73,w-1.28)
    for j in range(5 if i==0 else 10):box(g,brass,52.83,v+.38,j*(.96 if not i else .52)-2.28,3.4,.12,.22)
g=detail(jk,'MicJack','3.5 mm 麦克风插座',(15,-5,4),'E4 407 / E3 18')
ring(g,jet,52.37,-20,0,3.4,1.84,5.86,'X')
ring(g,steel,55.2,-20,0,2.6,1.81,.49,'X')
g=detail(jk,'JackHousing','接口绝缘框架',(7,0,-19),'E4 405')
plate(g,blk,rect(1,-9.6,14.3,39.8,1),54.31,1.27,.12,[rect(0,2,7.32,4.52,.6),rect(0,-7,8.23,4.6,.6),circle(0,-20,3.76)],'X')
for v in [7,-2,-13,-26]:box(g,blk,51.73,v,-1,5,.74,13.66,.13)
g=detail(jk,'JackBracket','接口侧边定位架',(-9,0,-12),'E4 408')
plate(g,steel,[(-5,8),(-5,-25),(-2,-25),(-2,-15),(1,-15),(1,-12),(-2,-12),(-2,-4),(1,-4),(1,-1),(-2,-1),(-2,8)],48.42,.36,.066,axis='X')
g=detail(ports,'JackPin','接口盖铰轴',(10,0,-8),'E4 403',False)
disk(g,steel,55.72,-9.81,-8.31,.56,37.87,'Y',.12)
g=detail(ports,'JackSpring','接口盖回位簧',(13,0,-16),'E4 402',False)
coil(g,55.72,-9.81,-8.31,.92,3.84,7,'Y',.18)
for a in [-1,1]:wire(g,steel,[(55.72,-9.81+a*1.94,-7.4),(55.72,-9.81+a*4,-5.13)],.16)
g=detail(ports,'JackInner','接口盖内框',(-12,0,-4),'E4 404',False)
plate(g,anod,rect(1.7,-9.95,15.38,38.11,1.2),56.08,.57,.09,[rect(1.7,v,11.4,8.1,.8) for v in (1,-9,-20)],'X')
g=detail(jk,'ChargeLamp','D002 充电指示灯',(15,9,-6),'E8 4-2')
box(g,ivory,50.16,5.69,-4.01,1.74,1.7,2.74,.16)
disk(g,lamp,51.31,5.69,-4.01,.63,.86,'X',.19)
g=detail(jk,'BackupCell','BT900 后备锂电池',(-8,-5,12),'E4 BT900')
disk(g,steel,48.17,-19,-1,4.73,1.28,'X',.19)
disk(g,chrome,47.43,-19,-1,4.12,.29,'X',.13)
box(g,brass,47.23,-17.32,-1,.19,6,1.86,.043)
flex=unit('JackFlex','接口至主板下行排线',(0,-14,0),(29,-45,-34),True)
ribbonXZ(flex,[(49,-4.8),(48,-6.58),(34.51,-6.58),(32,-7.21),(-19,-7.21),(-24,-5.87)],-25.8,5.72,11)
box(flex,copper,48.98,-23.7,-4.81,.21,8.31,4.14)
spk=unit('Speaker','SP901 扬声器',(0,-21,0),(48,-48,6),True)
disk(spk,anod,32,-29.7,-3,5.65,2.43,'Y',.27)
ring(spk,steel,32,-30.92,-3,5.2,4.36,.31,'Y')
for i in range(8):disk(spk,blk,32+3*cos(i*pi/4),-31,-3+3*sin(i*pi/4),.54,.2,'Y')
for j in [0,1]:wire(spk,[red,blk][j],[(35,-28.7,-3+j),(40,-29.1,-3+j),(46,-29,-3+j),(48.81,-27,-3+j)],.21)
# E4 451–469. ST-1002 folds up at the side of the lamp cradle.
caps=unit('Capacitor','C901 / C902 闪光储能电容组',(12,0,0),(56,3,32),True)
for i,(z,r) in enumerate([(5.39,4.48),(-3.37,3.96)]):
    g=caps if not i else detail(caps,'CapacitorB','C902 闪光储能电容',(13,0,-16),'E4 C902')
    disk(g,blk,40.4,-3.6,z,r,36,'Y',.28)
    for h in [-21.6,14.4]:disk(g,steel,40.4,h,z,r-.41,.32,'Y')
    for h in [-18,-15.5]:ring(g,ivory,40.4,h,z,r+.05,r-.24,.55,'Y')
    for s in [-1,1]:disk(g,steel,40.4+s*1.9,15.12,z,.34,1.52,'Y')
strobe=g=detail(caps,'StrobeBoard','ST-1002 闪光驱动软板',(6,13,-4),'E4 465 / E8 ST-1002')
top(g,copper,40.4,1,13.22,18,15.78,.25,.065,1)
plate(g,copper,[(-8,15.77),(-8,22),(-6,22),(-6,25),(-3,25),(-3,19),(7,19),(7,15.77)],46.94,.23,.042,axis='X')
for i in range(6):
    wire(g,foil,[(34.4+i*.49,15.94,-7.5),(34.4+i*.49,15.94,1),(39+i*.49,15.94,6),(46,15.94,6)],.066)
for u in (-1,1):
    for z in [-3.37,5.39]:ring(g,brass,40.4+u*1.9,15.95,z,.86,.38,.16,'Y')
g=detail(strobe,'Transformer','T401 闪光充电变压器',(1,24,7),'E8 ST-1002')
top(g,ink,42,4.16,6.65,6.12,17.56,3.12,.25)
for j in range(9):top(g,bronze,42,2.76+j*.37,6.95,.18,17.57,3.38,.068)
top(g,rim,42,4.16,3.7,6.91,19.33,.23)
g=detail(strobe,'FlashIC','IC401 充电控制器',(-5,21,-3),'E8 ST-1002')
top(g,blk,37.55,-3,3.61,4.12,16.36,.84,.13)
for i in range(7):top(g,steel,37.55,-4.82+i*.57,4.52,.22,16.18,.27,.03)
g=detail(strobe,'FlashSwitch','Q401 闪光开关管',(9,23,-11),'E8 ST-1002')
top(g,steel,43,-3,4.67,5.64,16.1,.23,.04)
top(g,ink,43,-3,4.3,4.6,16.72,1.12,.18)
g=detail(strobe,'Rectifier','D401 闪光充电整流器',(-4,20,10),'E8 4-2')
box(g,steel,36.9,16.17,3.89,2.46,.35,5.47,.12)
box(g,ink,36.9,16.85,3.89,2.79,1.34,3.7,.19)
box(g,ivory,36.9,17.56,5.13,2.53,.09,.36)
g=detail(caps,'FlashStay','储能板折边支架',(0,4,-22),'E4 466')
top(g,steel,40.4,1,13.56,18.2,15.1,.34,.052,.85,[circle(40.4,-5.39,3.41),circle(40.4,3.37,3.14)])
box(g,steel,40.4,19,-7.96,13.56,8,.34,.08)
tray=detail(flash,'FlashTray','闪光灯收纳槽',(-9,-18,0),'E4 459')
top(tray,blk,40.4,2,26.47,16.49,20.14,.71,.11,2.2,[rect(41,-2,12,9,1)])
for s in [-1,1]:
    box(tray,anod,40.4+s*12.82,25.66,2,.68,11.43,13.11,.17)
    box(tray,jet,40.4,25.66,2+s*7.86,23.71,11.43,.68,.19)
    top(tray,anod,40.4+s*12.44,2,1.33,13,31.21,.53,.08)
g=detail(tray,'LockGuide','弹闪锁钩支座',(-23,-10,-13),'E4 463')
top(g,steel,31,-7.7,7.38,4.23,24.6,.53,.1,.53,[rect(31,7.7,4,2,.43)])
for u in [27.6,34.4]:box(g,steel,u,26,-7.7,.49,3.3,4,.07)
hook=g=detail(flash,'Hook','释放锁钩',(-23,2,-13),'E4 462')
plate(g,jet,[(28,25),(34.13,25),(34.13,26.44),(30,26.44),(30,28),(31.5,28),(31.5,28.86),(28,28.86)],-6.92,1.58,.11)
g=detail(hook,'HookSpring','锁钩复位弹簧',(-13,5,-18),'E4 461')
coil(g,32.6,26.92,-7.4,.65,3.51,8)
g=detail(tray,'PopupSensor','SE401 弹起检测器',(0,-21,-15),'E8 4-2')
box(g,jet,46.61,23.59,7.39,1.96,2.85,2.35,.19)
box(g,chrome,46.61,25.07,7.39,.86,.38,1.22,.09)

def lampPart(name,title,delta,ref):
    g=detail(flash,name,title,delta,ref)
    return node(name+'Slide',g,(40.4,32,2.1),'flash')
g=lampPart('StrobeLid','弹闪顶盖',(0,16,0),'E4 451')
top(g,body,40.4,2.1,26.32,16.24,32.06,1.26,.17,2.45)
g=lampPart('Xenon','闪光灯管和反光罩',(0,1,16),'E4 454')
plate(g,chrome,[(-8.32,27.43),(-5.4,27.71),(-4.25,28.43),(-4.25,29.67),(-5.4,30.4),(-8.32,30.74),(-8.32,30.97),(-5.3,30.59),(-4,29.83),(-4,28.3),(-5.3,27.51),(-8.32,27.2)],40.4,15.53,.05,axis='X')
disk(g,bulb,40.4,29.07,6.91,1.09,14.3,'X',.13)
for s in [-1,1]:disk(g,steel,40.4+s*7.03,29.07,6.91,.93,1.15,'X',.08)
g=lampPart('FlashWindow','菲涅尔闪光窗',(0,1,26),'E4 457 / E7 5183')
plate(g,rim,rect(40.4,29.07,15.79,3.29,.25),8.68,.56,.07,[rect(40.4,29.07,15.03,2.98,.11)])
box(g,glass,40.4,29.07,8.67,15.04,3.02,.37,.1)
for j in range(8):disk(g,glass,40.4,27.78+.368*j,8.94,.18,15,'X',n=10)
for s in [-1,1]:
    for k in range(3):box(g,steel,40.4+s*(6.79+k*.27),29.07,9.08,.059,2.91,.065)
g=lampPart('StrobeFlex','FL-2000 灯头软板',(0,3,-12),'E4 452 / E8 FL-2000')
plate(g,copper,[(31,27.4),(38,27.4),(38,26.6),(44,26.6),(44,27.4),(50,27.4),(50,31.11),(31,31.11)],-.42,.22,.05)
for i in range(4):wire(g,foil,[(31.41,28+i*.67,-.28),(48,28+i*.67,-.28)],.08)
g=head  # E4 453, insulator travels with the head
top(g,jet,40.4,2.76,19.9,5.23,31.19,.26,.043)
box(g,rubber,40.4,28.93,.04,19.9,4.73,.24,.05)
# Both links have fixed centre distance; the offset pivots fold below
# the reflector. Each exploded part has a pivot on its real hinge axis.
by,bz,hy,hz,R=30.05,-4.22,25.1,5.05,8.13
dy,dz=hy-by,hz-bz
q=-sqrt(R*R/(dy*dy+dz*dz)-.25)
ey,ez=(by+hy)/2+dz*q,(bz+hz)/2-dy*q
box(head,anod,43.36,25.93,hz,14,.64,2.31,.16)
def arm(g,u,y1,z1,y2,z2,w,r,a=0,b=1):
    t=atan2(y2-y1,z1-z2)
    def pt(f):return -z1+(z1-z2)*f,y1+(y2-y1)*f
    path=arc(*pt(a),r,t+pi/2,t+pi*1.5,8)+arc(*pt(b),r,t-pi/2,t+pi/2,8)
    plate(g,anod,path,u,w,.14,axis='X')
for i,(name,title,yy,zz) in enumerate([('LowerArm','弹闪下摆臂',by,bz),('UpperArm','弹闪上摆臂',hy,hz)]):
    g=detail(flash,name,title,(14+i*13,-12+i*16,0),'E4 455 / E7 5183')
    link=node(('FlashLower','FlashUpper')[i],g,(43.1,yy,zz))
    for u in [37.1-i*1.13,49.16+i*1.08]:
        arm(link,u,yy,zz,ey,ez,.89,1.03)
        ring(link,rim,u,yy,zz,1.2,.54,1.14,'X')
    arm(link,43.1,yy,zz,ey,ez,12.71 if i else 11.81,.87,.2 if i else .24,.76)
    arm(link,43.1,yy,zz,ey,ez,10.63,.42,.82,.89)
    # Short flexible legs follow each arm, leaving service slack at the pin.
    for u in (38.5,38.93):
        wire(link,jet,[(u,yy+(ey-yy)*k,zz+(ez-zz)*k) for k in (0,.28,.73,1)],.18)
    if i:
        disk(link,body,43.1,yy,zz,1.02,14.57,'X',.1)
        disk(link,chrome,43.1,yy,zz,.54,15,'X',.09)
    else:
        for u in [35.98,50.25]:
            box(tray,anod,u,yy,zz,1.02,2.58,2.66,.35)
            disk(link,steel,u,yy,zz,.57,2.8,'X',.09)
g=detail(flash,'FlashAxle','支臂贯穿铰轴',(40,-10,0),'E4 458')
pin=node('Knee',g,(43.1,ey,ez))
disk(pin,steel,43.1,ey,ez,.65,15.59,'X',.1)
for u in (35.44,50.76):disk(pin,rim,u,ey,ez,.98,.39,'X',.11)
g=detail(flash,'FlashSpring','弹起扭簧',(28,-21,10),'E4 460')
spring=node('KneeSpring',g,(43.1,ey,ez))
coil(spring,43.1,ey,ez,.92,8.6,19,'X',.155)
for u in (38.81,47.39):wire(spring,steel,[(u,ey+.94,ez),(u,ey+1.03,ez-1.6),(u,ey+1.76,ez-2.11)],.17)
for u in [-44,-34,-24]:
    box(cell,brass,u,14.12,5,3.15,.32,2.8)
top(cell,anod,-34,5,29.7,9,-29.91,.58,.16,.87)
text(cell,'NP-BX1',-34,-30.28,5,11.4,2,ivory,'D')

for i in range(9):box(card,brass,-43.7+2.38*i,-.26,-3.04,1.69,4.55,.11)
# Door hardware follows the same hinge, including when fully open.
g=detail(door,'DoorInner','仓盖内衬板',(0,14,-7),'E4 253',False)
lid=node('LinerPivot',g,(-10.5,-31.8,0),'battery')
top(lid,steel,-31,1.82,30,5.2,-30.79,.3,.08)
for j in range(3):top(lid,jet,-20-j*9,1.82,5.44,3.52,-30.56,.21,.04)
g=detail(door,'DoorPin','电池仓铰轴',(10,0,15),'E4 260',False)
disk(g,steel,-10.65,-31.68,1.1,.87,12,'Z',.13)
g=detail(door,'DoorSpring','仓盖铰链簧',(11,-9,1),'E4 254',False)
coil(g,-10.65,-31.68,1.1,1.12,3.44,8,'Z',.15)
g=detail(door,'LockSpring','仓锁推簧',(0,-13,3),'E4 255',False)
l=node('LockSpringPivot',g,(-10.5,-31.8,0),'battery')
coil(l,-42.4,-31.71,6.51,.57,4.5,10)
g=detail(base,'BottomStay','三脚架座内补强板',(0,12,0),'E4 251')
top(g,steel,7.5,0,33,16,-30.56,.41,.067,1.3,[circle(7.5,0,4.16),rect(-4,3,4,4,.86),rect(19,-2,6,7,1.1)])
# E8 6-3 and E9 142410, 142697–9. Two stepper/screw drives.
# Pitch, stroke, hidden guides and assignment of 2G/3G are inferred.
for i,s in enumerate([1,-1]):
    u,v=x-i*4,s*(19.65-i*.47)
    zc=[43.36,40.37][i]
    g=optic('FocusMotor'+str(i),'%dG 步进马达、丝杆与导向架'%(i+2),177)
    g['explode']=[0.,s*37.,177.]
    g['source']='E8 6-3 / E9 · inferred'
    # Crimped metal can with slotted rear cap and output bearing.
    disk(g,steel,u,v,21.64,3.42,7.66,b=.21)
    for z in [18.1,23.7,25.12]:ring(g,rim,u,v,z,3.51,3.32,.32)
    disk(g,chrome,u,v,17.75,3.13,.21,b=.075)
    box(g,ink,u,v,17.62,1.87,1.11,.08,.035)
    disk(g,anod,u,v,25.69,2.86,.51,b=.08)
    disk(g,brass,u,v,26.23,1.41,.73,b=.07)
    shaft=node('LeadScrew'+str(i),g,(u,v,35.8))
    disk(shaft,rim,u,v,35.8,.61,19.1)
    coil(shaft,u,v,35.6,.69,18.1,15,'Z',.134)
    disk(g,steel,u-3.02,v,35.8,.69,19.4,b=.07)
    # Bearing bridges, folded side flanges and cover retained by two screws.
    cover=node('DriveCover'+str(i),g,(u,v,35.8))
    for z in [26.12,45.54]:
        plate(g,anod,rect(u-.45,v,9,6.14,.86),z,.87,.08,[circle(u,v,1.46),circle(u-3.02,v,.75)])
        ring(g,brass,u,v,z,1.43,.84,1.03)
    top(cover,steel,u-.45,35.81,9.16,20.24,v+s*3.27,.38,.08,1.22,
        [circle(u-3.26,-z,.58) for z in [29,42.6]])
    for z in [31.02,40.45]:
        screw(cover,u-3.26,v+s*3.49,z,'Y',s,1.03)
    top(cover,rim,u+.67,36.1,3.88,.21,v+s*3.47,.04,.01,.09)
    for j in range(2):
        box(cover,steel,u-4.85,v+s*2.06,30.77+j*10.08,.38,2.2,8.66,.09)
    # Captive nut and magnetic scale travel with the corresponding cell.
    carriage=node('Carriage'+str(i),g,(u,v,zc))
    ring(carriage,brass,u,v,zc,1.61,.88,2.36)
    ring(carriage,rim,u-3.02,v,zc,1.31,.73,2.88)
    box(carriage,jet,u-1.62,v,zc,1.52,1.93,2.16,.19)
    box(carriage,anod,u+1.88,v,zc,1.19,2.08,1.92,.16)
    box(carriage,ink,u+2.55,v,zc-3.16,.41,1.52,8.15,.1)
    for j in range(13):box(carriage,rim,u+2.77,v,zc-6.79+j*.58,.07,1.4,.24)
    pickup=node('Pickup'+str(i),g,(u+3.67,v,37))
    box(pickup,anod,u+3.67,v,37,.69,4.48,14.57,.13)
    box(pickup,pcb,u+4.07,v,37,.17,4.17,13.51,.04)
    for j in range(4):
        yy=v+(j-1.5)*.79
        box(pickup,brass,u+4.19,yy,31.75,.1,.46,1.55,.04)
        wire(pickup,foil,[(u+4.18,yy,32.5),(u+4.18,yy,34),(u+4.18,v+(yy-v)*.68,35.37),(u+4.18,v+(yy-v)*.68,39.51)],.044)
    for z in [37,40.3]:
        box(pickup,ink,u+4.37,v,z,.44,2.35,1.68,.08)
        for j in [-1,0,1]:
            for t in [-1,1]:box(pickup,steel,u+4.26,v+t*1.32,z+j*.51,.21,.52,.23)
    for z in [30.49,43.3]:screw(pickup,u+4.19,v,z,'X',1,.53)
    box(pickup,pcb,u+3.23,v,37,.23,3.94,12.1,.05)
    box(pickup,ink,u+3.04,v,37,.19,1.87,2.42,.045)
    for j in range(4):box(pickup,brass,u+3.06,v+(j-1.5)*.8,32,.13,.49,1.53,.036)
    for a in [-1,1]:box(pickup,jet,u+2.51,v+a*1.31,32,.96,.53,2.3,.07)
    cell=node('CellSlide'+str(i),bpy.data.objects['Element'+str(i+1)],(x,0,zc))
    ring(cell,anod,x,0,zc,11.32,9.95,1.22,n=96)
    box(cell,rim,u,s*13.96,zc,2.91,6.93,1.23,.19)
    box(carriage,jet,u,v-s*1.87,zc,2.48,1.16,1.62,.18)
    # Split the flexible PCB around the optical bore, with two folded
    # tongues, cover tape and plated contact fingers on each side.
    aEnd=acos((u+3.42-x)/23.29)
    def wrap(a,z,r=23.29):return (x+r*cos(a),s*r*sin(a),z)
    angles=[aEnd*j/30 for j in range(31)]
    pts=[];faces=[]
    for j,a in enumerate(angles):
        for z,r in [(19,23.18),(23.3,23.18),(23.3,23.4),(19,23.4)]:pts.append(wrap(a,z,r))
        if j:
            for k in range(4):
                m=4*j+k;n=4*j+(k+1)%4
                faces.append((m-4,n-4,n,m))
    make(flexLens,copper,pts,faces+[(0,1,2,3),(120,121,122,123)])
    for j in range(6):wire(flexLens,foil,[wrap(a,19.45+j*.62,23.44) for a in angles],.048)
    a,b,_=wrap(aEnd,21)
    box(flexLens,copper,a,(b+v)/2,21,.19,abs(b-v)+.22,4.28,.08)
    for j in range(4):
        wire(flexLens,foil,[(a+.12,b,19.45+j*.62),(a+.12,v+s*1.58,19.45+j*.62),(a+.12,v+s*(1.5-j)*.81,21.08)],.045)
    ribbonXZ(flexLens,[(a,21),(u+4.13,23.1),(u+4.13,29.8),(u+3.22,31.6)],v,3.41,4)
    box(flexLens,jet,u+4.3,v,27.08,.27,4.21,2.55,.074)
    for j in range(4):box(g,brass,u+3.46,v+(j-1.5)*.81,21.08,.34,.49,1.91,.05)
    # An axial branch bends round the barrel to the ring pickup.
    a,b,_=wrap(.49,22,23.4)
    ribbonXZ(flexLens,[(a,22),(a,27.3),(a-1.14,28.7),(a-1.14,37.6),(a-2.31,39),(a-2.31,43.18)],b,3.76,5)
    box(flexLens,blk,a-1,b,32,.52,5.53,3.17,.12)
    box(flexLens,ink,a-2.48,b,41.26,.58,4.8,4.39,.12)
    for j in range(4):box(flexLens,brass,a-2.08,b+(j-1.5)*.87,41.63,.21,.47,2.05,.04)

# A true numeral 1, compact switch legends and lighter lens engraving.
fonts=Path('/System/Library/Fonts/Supplemental')
if (fonts/'Arial.ttf').exists():
    regular=bpy.data.fonts.load(str(fonts/'Arial.ttf'))
    bold=bpy.data.fonts.load(str(fonts/'Arial Bold.ttf'))
    narrow=bpy.data.fonts.load(str(fonts/'Arial Narrow Bold.ttf')) if (fonts/'Arial Narrow Bold.ttf').exists() else bold
    for o in sc.objects:
        if o.type=='FONT':
            if o.data.body in ('ON','OFF','AF','DMF','MF'):o.data.font=narrow
            elif o.parent in (nameplate,rear,base,stop,micro,ev) or o.data.body=='RX1':o.data.font=regular
            else:o.data.font=bold
            o.data.space_character=1.025
# Clearance corrections in the final exploded pose only. Keep the
# assembled contacts and first separation identical to their parent.
for name,offset in {
    'CardBoard':(-82,0,11),'BayBrace1':(-91,0,-50),
    'HotshoeBoard':(14,43,-5),'StrobeBoard':(79,16,28),
    'ShoeFrame':(18,20,-4),'RearPCB':(-44,-18,-105)
}.items():
    bpy.data.objects[name]['explode']=[float(d) for d in offset]
export('RX1')
