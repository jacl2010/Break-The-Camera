"""Silver CONTAX T3, standard back. Run with Blender 4.5 bpy, python -B t3.py.
Coordinates in mm looking at the front, +X right, +Y up, +Z toward subject.
References and checks (DSC numbers in the SuperB a1345 gallery):
https://camera.superb-japan.com/contax-t3-titanium-silver-double-teeth-35mm-camera-a1345-shooting-tested-a1345/
https://www.minoltakid.com/9 | t3001.jpg through t3035.jpg, ordered captions
04–08 left and right FPC, looms, dust seal, cap and removed wheels
13–19 finder, two top-facing connectors and separate lens module
20–26 limit track, annular shutter flex, belt and compound reduction train
28–32 installed harness, upward-facing main board and top control overlay
https://www.cameramanuals.org/contax/contax_t3.pdf
Shell | manual pp.62-63, DSC_0002/3 | 105 x 63 x 30.5 body, protrusions
unspecified. Aperture positions estimated on the closed front, checked extended.
Crown/sole | DSC_0008/9, pp.16-17 | top viewed from behind reverses X.
Ends | DSC_0010/11/14, p.12 | sliding latch on -X, CR2 positive end in.
Back | DSC_0006/7/13, p.7 | hinge at +X, two teeth, six DX contacts.
https://rdp3.com/log/343 | the faint reversed row in DSC_0013 is a reflection.
Open, standard back | https://cobblestore.com/products/vintage-2001-contax-t3-titanium-double-tooth-35mm-film-camera
Check both halves obliquely. A straight rear view alone hid the spring slots,
felt and stepped platen. Compare pivot, corners and gate with DSC_0007 first.
Take-up shaft | https://pppcameras.co.uk/contaxparts/p/take-up-spool-double-tooth
Removed end and installed roller. 48 periods in polar sampling of flange.
https://www.fotonaprawa.pl/contax-t3-wymiana-szpuli-naciagu-filmu-modyfikacja-double-tooth/
Barrier | https://www.fotohandel.de/Werkstatt/Reparatur-von-Kameramechanik-und-Kameraelektronik/Reparatur-analoger-Kompaktkameras/
https://www.bilibili.com/video/BV1fP411f7sf/ (preview ~16-33, 127 s)
Separate leaves, drive ring and two opposite pivots. Compare closed and extended.
Flex | https://www.fotohandel.de/Contax-T3-Reparatur-des-Flexband-Fehlers-zum-Festpreis
Board to lens connection only. Inspect estimated parts separately in circuit view.
https://www.submin.com/35mm/collection/contax/cameras/t3_titanium.htm
Kyocera release §§1/3/4: five aperture vanes, five AF zones, two shutter units.
https://www.youtube.com/watch?v=joVXYD15LBk | description only: guide and lever.
https://ms-photo.de/Rollei-P/PDF-Documents/Contax-T-2-3-Datasheet.pdf | two-zone SPD.
The hidden IC packages and drive trains are removable study models. No
factory markings, actual pin counts, reduction ratio or route are implied.
Compare the two chamfers straight on, the hinge rebate from below, the
flash, dial and LCD glyphs from directly above. Earlier front-on renders
concealed holes at the wheel base, hinge return and lower door fold.
Lens | DSC_0004/5/12 | two sleeves, diagonal barrier. Six elements in four
groups per p.62. User optical section fixes grouping. Scale, curves and travel estimated.
Explosion offsets separate the exhibits, not service instructions.
"""
from camera_mesh import *

root.name='T3'
root['version']='Silver standard back / double tooth'
x,y=-3.05,-6.55
shell=part('Fascia','钛金属前壳与铭牌顶盖',0,-54,77)
crown=part('Crown','后顶壳与电池仓上角',0,61,0)
sole=part('Base','黑色底盖与触点',0,-109,8)
core=part('Chassis','暗箱与片仓骨架',0,0,0)
black=finish('Enamel','1c1c21',.35,.41)
nickel=finish('Nickel','d9cca7',.84,.29)
frost=finish('Frost','b7c9d6',.16,.35)
smoke=finish('Smoked','191a20',.36,.19,.73)
clear=finish('FinderGlass','93a9c9',.39,.11,.22)
cond=finish('Condenser','15151e',.52,.08)
oc=finish('Ocular','282c35',.62,.13)
prism=finish('Prism','89a0b9',.47,.14,.48)
orange=finish('Leader','fe6d12',.25,.39)

# DSC_0002, 04, 10, 11. The shoulder breaks at the shutter, not over the AF
# windows. Long straight sections between two short blends form the facets.
def rim(t):
    r=1.32+1.58*t
    return (arc(49.6,29.06-.46*t,r,0,pi/2,10)+[(-26.69,30.38+1.12*t),(-27.42,30.15+1.35*t),(-32.32,27.82+3.68*t),(-33.36,27.57+3.93*t)]
        +[( -47.6+(2.72+2.18*t)*cos(a),24.56+2.04*t+(3.01+1.89*t)*sin(a)) for a in (pi/2+j*pi/24 for j in range(13))]
        +[(-47.6+(2.72+2.18*t)*cos(a),-24.48-2.12*t+(2.85+2.05*t)*sin(a)) for a in (pi+j*pi/24 for j in range(13))]
        +[(49.55+(1.34+1.61*t)*cos(a),-24.48-2.12*t+(2.85+2.05*t)*sin(a)) for a in (pi*(1.5+i/20) for i in range(11))])
def sweep(g,m,rows):
    n=len(rows[0])
    make(g,m,sum(rows,[]),[(j+i,j+(i+1)%n,j+(i+1)%n+n,j+i+n) for j in range(0,n*(len(rows)-1),n) for i in range(n)])
rows=[]
for t,d in [(0,0),(.038,.008),(.087,.035),(.16,.105),(.81,.628),(.9,.724),(.96,.821),(.99,.911),(1,1)]:
    rows.append([(u,v,15.25-2.3*d) for u,v in rim(t)])
rows.extend([[(u,v,12.95) for u,v in rim(0)],rows[0]])
sweep(shell,ti,rows)
wins=[(-21.05,24.1,13.15,4.96,.52),(-3.08,24.42,13.67,11.04,.86),(13.53,24.42,16.05,11.04,.91),(37.03,21.38,18.75,8.63,.24)]
eyes=[(-20.65,15.63,3.15),(15.72,14,1.92),(23.63,16.7,1.08)]
# Keep window rims separate from the broad roll, even where the finder meets the crown.
plate(shell,ti,rim(0),14.745,1.01,0,[circle(x,y,19.75,144)]+[rect(*w) for w in wins]+[circle(*e) for e in eyes])
for u,v,w,h,r in wins:
    plate(shell,chrome,rect(u,v,w,h,r),15.12,.21,.025,[rect(u,v,w-.21,h-.21,max(.1,r-.1))])
for u,v,r in eyes:ring(shell,chrome,u,v,15.12,r,r-.11,.22)
text(shell,'CONTAX',33.27,-22.07,15.3,21.85,3.36)
# Top view uses X,-Z. The curved notch surrounds the power wheel.
ax,az=-42.95,-5.72
# The nameplate rolls down the battery side. Trim the bend at the CR2 opening.
cy,cz=20.46,-3.02
rows=[]
for j in range(25):
    a=pi*j/48
    u,v=49.6+2.9*cos(a),28.6+2.9*sin(a)
    ui,vi=49.6+1.42*cos(a),28.6+1.42*sin(a)
    z0=max(-.7,cz+sqrt(max(0,10.29**2-(v-cy)**2)))
    rows.append([(u,v,12.95),(u,v,z0),(ui,vi,z0),(ui,vi,12.95)])
sweep(shell,ti,rows)
for row in (rows[0],rows[-1]):make(shell,ti,row,[(0,1,2,3)])
for u,v,r,a,z0 in [(-47.6,26.6,4.9,pi/2,2.86),(-47.6,-26.6,4.9,pi,6.04),(49.55,-26.6,2.95,1.5*pi,0)]:
    edge=arc(u,v,r,a,a+pi/2,18)+arc(u,v,r-1.48,a+pi/2,a,18)
    if a==1.5*pi:edge=[(j,v+(k-v)*4.9/2.95) for j,k in edge]
    plate(shell,ti,edge,(12.95+z0)/2,12.95-z0)
front_top=[(-47.6,-12.95),(49.6,-12.95),(49.6,.7),(-34.12,.7)]+arc(ax,-az,10.24,-.52,-2.042,42)
plate(shell,ti,front_top,30.76,1.48,.025,[rect(36.55,-6.2,23.2,8.25,.36),rect(-28.7,-6.38,13.05,8.53,4.21)],'Y','Nameplate with LCD and shutter openings')
plate(crown,ti,[(50.88,5.65),(-2.7,5.65),(-11.85,12.38),(-11.85,13.52),(50.88,13.52)],30.76,1.48,.025,[circle(u,9.57,2.54) for u in [33.25,44.27]],'Y')
bridge=part('ControlDeck','黑色控制台',-32,40,-32)
# Wrap the stationary rim around the dial. Recess the encoder inside the
# continuous skirt, leaving clearance for the shaft and selector bearing.
rimPath=arc(ax,-az,9.49,pi/2,pi,36)
skirt=[(-29.39,15.21)]+rimPath+[(-52.44,-.36),(-50.98,-.36),(-51.31,1.52)]+arc(ax,-az,8.36,pi,pi/2,36)+[(-29.39,14.08)]
plate(bridge,black,skirt,26.51,3.2,.093,axis='Y')
deck=[(-51.26,1.51),(-50.94,-.4),(-50.94,-2.88),(-49.76,-2.88),(-48.44,.81),
 (22.18,.81),(22.18,5.56),(-2.77,5.56),(-12,12.3),(-12,13.68),(-29.39,14.08)]+arc(ax,-az,8.36,pi/2,pi,36)
plate(bridge,black,deck,27.45,1.32,.047,[circle(ax,-az,2.68),circle(-20.2,10.67,.96)],'Y')
band=[(-34.65,.81),(52.5,.81),(52.5,5.56),(-2.77,5.56),(-12,12.3),(-12,15.13),(-15.53,15.13),(-15.53,10.67)]
band+=arc(-20.2,10.67,4.67,0,-pi,32)[1:]+[(-24.87,15.13),(-40.73,15.13)]
band+=arc(ax,-az,9.41,1.335,-.548,36)
# Index on the stationary lip at the P position.
plate(bridge,black,arc(ax,-az,10.23,-2.06,-.51,37)+arc(ax,-az,9.43,-.51,-2.06,37),29.8,3.32,axis='Y')
box(bridge,blk,8.97,30.82,-.75,86.61,.34,.098,.018)
plate(bridge,black,band,30.6,1.65,.056,[circle(-28.95,8.76,3.05)],'Y')
# The battery and display ribbon have their own relief at the right end.
lower=band.copy()
lower[1:3]=[(22.18,.81),(22.18,5.56)]
plate(bridge,black,lower,28.95,1.66,.051,[circle(-28.95,8.76,3.05)],'Y')
text(shell,'CONTAX',9.35,31.546,3.7,18.6,3.02,ink,'Y',pi)
# Outline T3 monogram, split crossbar.
def topLine(g,m,pts,r=.14,height=31.53):
    wire(g,m,[(-u,height,v) for u,v in pts],r)
for points in [[(2.1,6.31),(6.04,6.31)],[(2.1,5.57),(3.65,5.57),(3.65,2)],[(6.04,5.57),(4.46,5.57),(4.46,2)],
 [(6.8,6.31),(9.87,6.31),(10.34,5.96),(10.34,5.49),(9.55,4.55),(10.21,4.33),(10.55,3.79),(10.55,2.82),(9.83,2.05),(6.8,2.05)],
 [(6.8,5.54),(9.22,5.54),(7.77,3.91),(9.34,3.91),(9.71,3.67),(9.71,3.1),(9.46,2.83),(6.8,2.83)]]:
    topLine(shell,red,points,.155)
disp=part('Display','液晶屏与保护窗',28,45,10)
plate(disp,black,rect(36.55,-6.2,23.12,8.19,.37),30.36,1.42,.13,axis='Y')
plate(disp,lcd,rect(36.55,-6.2,22.64,7.75,.25),31.12,.17,.04,axis='Y')
plate(disp,glass,rect(36.55,-6.2,23,8.05,.26),31.37,.19,.05,axis='Y')
keys=part('ShutterCap','快门与功能按键',-8,81,4)
sh=node('Shutter',keys,ctrl='shutter')
plate(keys,steel,rect(-28.7,-6.38,12.93,8.46,4.2),30.45,1,.1,[rect(-28.7,-6.38,12,7.58,3.76)],'Y')
plate(sh,finish('Sapphire','19191d',.26,.28),rect(-28.7,-6.38,11.91,7.49,3.7),30.97,1.93,.41,axis='Y')
for u,v,label,ctrl in [(44.27,9.57,'','flash'),(33.25,9.57,'MODE','mode'),(-28.95,8.76,'AFL','af')]:
    btn=node('Key'+ctrl,keys,ctrl=ctrl)
    ring(btn,steel if u>0 else blk,u,30.85,-v,2.54 if u>0 else 3,2.08,1.03,'Y')
    lathe(btn,black,u,30.9,-v,[(0,-1),(2.03,-1),(2,.22),(1.84,.47),(1.45,.59),(0,.64)],52,'Y')
    if label:text(bridge,label,u,31.466,-3.15,6.68 if u>0 else 5.1,1.88,ivory,'Y',pi).data.offset=.005
topLine(bridge,ivory,[(-44.75,-1.11),(-45.1,-2.61),(-43.79,-2.61),(-44.14,-4.19)],.195,31.51)
topLine(bridge,ivory,[(-44.86,-3.17),(-44.14,-4.19),(-43.19,-3.4)],.18,31.51)
def knurl(g,u,v,r,n,h):
    edge=[(u+(r-d)*cos((i+f)*tau/n),-v+(r-d)*sin((i+f)*tau/n)) for i in range(n) for f,d in [(0,.27),(.19,0),(.7,0),(.87,.27)]]
    plate(g,black,edge,31.57-h/2,h,.061,axis='Y')
mode=node('ModeWheel',part('ModeDial','模式调节轮',-42,59,-12),(-20.2,0,-10.67),'selector')
knurl(mode,-20.2,-10.67,4.37,32,3.42)
disk(mode,black,-20.2,31.59,-10.67,3.93,.16,'Y',.06)
for u,v in [(13.91,-10.49),(20.68,-4.06)]:
    topLine(bridge,ivory,[(u-.92,v),(u+.92,v)],.224,31.54)
topLine(bridge,ivory,[(13.91,-11.42),(13.91,-9.56)],.215,31.54)
topLine(bridge,ivory,arc(20.35,-10.47,6.52,2.86,1.88,24),.206,31.55)
topLine(bridge,ivory,[(13.48,-7.19),(14.08,-8.78),(14.64,-7.5)],.175,31.55)
topLine(bridge,ivory,[(16.87,-3.75),(18.42,-4.24),(17.12,-4.94)],.17,31.55)
dialgroup=part('DialAssembly','电源与光圈拨盘',-67,42,0)
dial=node('Dial',dialgroup,(ax,0,az),'dial')
knurl(dial,ax,az,9.35,36,3.34)
ring(dial,black,ax,28.24,az,9.23,2.66,.17,'Y')
ring(dial,ti,ax,31.53,az,8.6,4.96,.3,'Y')
lathe(dial,black,ax,31.49,az,[(2.54,-.26),(4.94,-.26),(4.94,.13),(4.78,.17),(3.94,.13),(3.26,.04),(2.69,-.035),(2.54,-.09)],96,'Y')
power=node('Release',dialgroup,ctrl='power')
lathe(power,nickel,ax,31.32,az,[(0,-.69),(2.44,-.69),(2.44,.51),(2.41,.68),(2.27,.82),(1.96,.86),(0,.87)],96,'Y')
disk(power,steel,ax,29.25,az,2.5,2.82,'Y')
# Top photograph 7. The off mark is a broken circle with a folded bar.
dialInk=finish('DialInk','434047',.15,.51)
for i,s in enumerate(['P','2.8','4','5.6','8','11','16']):
    a=-radians(26*i)
    w=[1.54,2.49,1.17,2.46,1.04,1.69,1.93][i]
    label=text(dial,s,ax+6.61*sin(a),31.712,az+6.61*cos(a),w,2.02 if i==0 else 1.55,jade if not i else dialInk,'Y',pi+a)
    if i:label.data.offset=-.009
    if i>=5:
        for shift in ([-.72,.74] if i==5 else [-.84]):
            wire(dial,dialInk,[(ax+(6.61+h)*sin(a)-(shift+d)*cos(a),31.726,
              az+(6.61+h)*cos(a)+(shift+d)*sin(a)) for d,h in [(-.27,.56),(.022,.72),(.022,.52)]],.066)
u,v=ax+2.92,az+5.96
outline=arc(0,0,1.08,.256,tau-.256,48)+arc(-.11,0,.273,-pi/2,-1.5*pi,16)
outline.append((1.08*cos(.256),1.08*sin(.256)))
wire(dial,dialInk,[(u-a*cos(.45)+b*sin(.45),31.742,v+a*sin(.45)+b*cos(.45)) for a,b in outline],.097)
box(bridge,ivory,ax,31.51,4.11,.82,.06,.74)

# Side panels, sliding release, strap bar and removable transverse CR2 cap.
plate(shell,ti,rect(-9.55,0,6.8,53.2,.15),-51.72,1.56,.24,axis='X')
plate(shell,ti,rect(-4.56,26.01,3.16,1.28,.12),-51.72,1.56,.11,axis='X')
side=part('LatchReceiver','侧框与背带横销',-41,-12,0)
plate(side,black,rect(-.62,-1.34,11.31,53.54,.45),-51.72,1.72,.14,[rect(-.62,-17.71,8.18,16.43,4.01)],'X')
plate(side,blk,rect(-.62,-17.71,8.25,16.48,4),-50.67,.41,.12,axis='X')
latch=node('Latch',part('SlideKey','机背锁扣',-60,-19,0),(-52,-16,0),'door')
latch['stroke']=3.4
plate(latch,black,rect(-.62,-16,7.66,12.56,3.78),-52.08,1.21,.38,axis='X')
plate(latch,dark,rect(-.62,-14.77,6.77,.57,.27),-52.91,.59,.17,axis='X')
for z in [-3.16,4.4]:
    plate(side,black,[(-52.72,-27.3),(-49.31,-27.3),(-49.31,-31.46),(-50.33,-31.46),(-51.68,-30.61),(-52.72,-28.72)],z,2.98,.28)
disk(side,chrome,-51.47,-29.25,.62,1.03,5.12)
screw(shell,-52.49,17.72,7.84,'X',-1,1.13)
# Split side wall around the same circular bore, not a disk over a solid side.
seat=part('BatteryCradle','CR2 电池仓',29,27,-8)
plate(shell,ti,[(-12.95,-26.6),(0,-26.6),(0,10.15)]+arc(-cz,cy,10.29,4.414,2.23,39)+[(-12.95,28.6)],51.69,1.62,.025,axis='X',name='Battery side of fascia')
plate(seat,black,arc(3.02,cy,10.29,0,.4,14)+[(15.22,24.47),(15.22,cy)],51.7,1.6,.07,axis='X')
plate(seat,black,[(0,-26.98),(12.48,-26.98),(12.48,15.38),(14.91,15.38),(14.91,20.45)]+arc(3.02,cy,10.31,0,-1.868,24),51.7,1.6,.1,axis='X')
for v in [1.58,-24.1]:screw(shell,52.52,v,1.91,'X',1,1.21)
screw(seat,52.52,-11.31,-8.89,'X',1,1.11)
ring(seat,black,37,cy,cz,8.83,8.08,29,'X')
disk(seat,blk,22.59,cy,cz,8.66,.45,'X')
disk(seat,nickel,22.98,cy,cz,3.2,.28,'X')
ring(seat,nickel,52.47,cy,cz,10.26,9.14,.82,'X')
disk(shell,ink,52.57,12.38,4.64,.44,.09,'X')
cap=node('BatteryCap',part('BatteryDoor','旋锁电池盖',79,24,-3),(0,cy,cz),'battery')
plate(cap,nickel,circle(-cz,cy,9.05,96),52.57,.83,.13,[rect(-cz,cy,2.1,13.1,.17)],'X')
plate(cap,steel,rect(-cz,cy,2.12,13.2,.2),52.16,.25,.07,axis='X')
disk(cap,ink,53.02,cy,5.18,.43,.06,'X')
disk(cap,steel,51.83,cy,cz,8.45,.58,'X')
cell=node('Cell',part('Battery','CR2 锂电池',55,26,-8),ctrl='battery')
disk(cell,black,37.6,cy,cz,7.75,26.46,'X',.35)
for u in [24.37,50.83]:disk(cell,chrome,u,cy,cz,6.99,.31,'X',.099)
disk(cell,chrome,23.83,cy,cz,2.73,.86,'X',.1)
ring(cell,brass,26,cy,cz,7.81,7.72,1.21,'X')
text(cell,'CR2   3V',37.5,cy,cz+7.76,14,2.25,ivory)
# Viewed from below, the rear edge is at positive local v.
plate(shell,ti,[(-47.6,-12.95),(49.55,-12.95),(49.55,.49),(-9.2,.49),(-23,-6.04),(-47.6,-6.04)],-30.77,1.46,.025,axis='Y',name='Bottom fold of fascia')
plate(sole,black,[(-48.82,-5.94),(-23.07,-5.94),(-9.26,.59),(51.14,.59),(51.14,11.91),(50.43,13.48),(-44,13.48)]+arc(-44,8.66,4.82,pi/2,pi,16)[1:],-30.76,1.48,.14,[circle(-19.1,6,4.96),rect(5.31,6,19.25,3.11,1.51),circle(41,7.43,1.56)],'Y')
# Continuous rolled return from the battery-side wall to the sole.
plate(sole,black,[(50.87,-26.78),(52.5,-26.78),(52.47,-27.68),(52.29,-28.88),
 (51.97,-29.97),(51.46,-30.92),(50.98,-31.46),(50.37,-31.46),(50.37,-30.05),
 (50.86,-29.68)],-5.97,12.03,.085)
for u,v in [(-48.12,9.5),(-2.43,10.1),(46.67,1.24)]:screw(shell,u,-31.48,v,'Y',-1,1.14)
for u,v in [(-8.74,-2.5),(45.15,-10.3),(-47,-8.5)]:screw(sole,u,-31.48,v,'Y',-1,1.14)
text(sole,'KYOCERA',-33.42,-31.525,1.49,12.8,1.91,dark,'D')
text(sole,'CORP.',-30.2,-31.525,-.85,6.9,1.83,dark,'D')
text(sole,'CE',-44,-31.525,.34,6.5,4.93,dark,'D')
text(sole,'MADE IN JAPAN',-37.3,-31.525,-4.34,19.2,1.83,dark,'D')
text(sole,'R',48.6,-31.525,-2.71,1.64,2.06,dark,'D')
plate(sole,blk,rect(5.31,6,19.25,3.11,1.51),-30.77,.4,.08,axis='Y')
for j in range(4):disk(sole,brass,-2.47+j*5.18,-31.15,-6,1.07,.62,'Y',.1)
tripod=part('TripodSocket','三脚架螺孔',-16,-78,-12)
ring(tripod,black,-19.1,-28.47,-6,4.87,3.5,6.1,'Y')
for i in range(8):ring(tripod,steel,-19.1,-31.08+i*.6,-6,3.52,3.16,.32,'Y')
disk(tripod,blk,-19.1,-25.24,-6,4.66,.42,'Y')
rewind=node('Rewind',part('RewindKey','中途回卷键',30,-71,0),ctrl='rewind')
disk(rewind,blk,41,-30.73,-7.43,1.51,.91,'Y')
disk(rewind,steel,41,-31.15,-7.43,.78,.12,'Y')

# Film door, top shoulder, independent pressure plate and window.
pivot=(47.36,0,-13.14)
def rear(name,title,dx,dy,dz):
    return node('Hinge' if name=='Rear' else name+'Pivot',part(name,title,dx,dy,dz),pivot,'door')
back=rear('Rear','钛金属后盖',0,0,-145)
# Rear view +X at the left. A single variable-width fold continues around
# the cartridge corner. Both short returns are attached to the moving door.
crease=[(-46.55,-29.58),(1.1,-29.58),(3,-29.42),(12.9,-27.5),(14.69,-27.32),(43.51,-27.32)]
shoulder=[(48.72,14.93),(-18.91,14.93),(-19.94,15.03),(-20.91,15.47),(-21.72,16.18),
          (-26.94,23.08),(-27.64,23.72),(-28.44,24.06),(-29.48,24.19),(-46.55,24.19)]
profile=crease+[(43.51,-25.66),(48.72,-25.66)]+shoulder
slot=rect(-38.1,-5.65,5.68,18.57,2.82)
plate(back,ti,profile,-14.52,1.46,0,[slot])
lining=[(-46.55,-29.97),(43.51,-29.97)]+profile[len(crease):]
plate(back,blk,lining,-13.54,.45,.08,[slot])
# Traverse the lower edge and then the 90 degree return as one shell.
# Extrude along the changing fold, closing the end at the hinge.
sections=[(0,0),(.069,.012),(.16,.083),(.84,.728),(.95,.851),(1,1)]
rows=[]
for u,v in crease[::-1]:
    rows.append([(u,v+(-31.5-v)*t,-15.25+1.66*d) for t,d in sections]+[(u,-29.97,-13.27),(u,v,-13.79)])
for a in [pi/2+i*pi/48 for i in range(1,25)]:
    rows.append([(-46.55+(5.95-1.66*d)*cos(a),-29.58-1.92*t,-9.3-(5.95-1.66*d)*sin(a)) for t,d in sections]+[(-46.55+3.97*cos(a),-29.97,-9.3-3.97*sin(a)),(-46.55+4.49*cos(a),-29.58,-9.3-4.49*sin(a))])
rows.append([(u,v,-5.17) for u,v,w in rows[-1]])
sweep(back,ti,rows)
for row in [rows[0],rows[-1]]:make(back,ti,row,[tuple(range(len(row)))])
wrap=arc(-46.55,9.3,5.95,pi/2,pi,24)+[(-52.5,5.17),(-51.04,5.17)]+arc(-46.55,9.3,4.49,pi,pi/2,24)
plate(back,ti,wrap,-2.695,53.77,axis='Y')
# Hinge-side rolled black rail and corner shoe. Relieve the hinge bore.
rail=[(48.81,15.13),(49.97,15.13)]+arc(49.97,12.6,2.53,pi/2,0,16)[1:]+[(52.5,9.98),(50.73,9.98),(50.73,12.57),(48.81,12.57)]
plate(part('HingeTrim','铰链侧包边',54,1,-47),black,rail,-5.31,41.83,.11,axis='Y')
shoe=part('CornerCap','铰链下端护角',59,-45,-38)
# Loft the rounded hinge shoe into the bottom return instead of leaving a
# rectangular cut at the three-way junction of the rail, sole and end cap.
rows=[]
for height,right,depth,rad in [(-25.8,52.5,15.13,2.53),(-27,52.5,15.13,2.53),
        (-27.68,52.47,15.09,2.49),(-28.88,52.29,14.89,2.34),(-29.97,51.97,14.62,2.11),
        (-30.92,51.46,14.19,1.86),(-31.46,50.98,13.59,1.5)]:
    edge=[(43.64,depth)]+arc(right-rad,depth-rad,rad,pi/2,0,20)+[(right,11.91),(43.64,11.91)]
    rows.append([(u,height,-v) for u,v in edge])
sweep(shoe,black,rows)
for row in (rows[0],rows[-1]):make(shoe,black,row,[tuple(range(len(row)))])
plate(shoe,blk,rect(46.79,-25.61,6.18,.41,.14),-13.56,2.58,.11)
for u,v in [(-43.26,13.62),(-43.26,-22.35),(40.68,8.93),(40.68,-21.96)]:
    lathe(back,chrome,u,v,-15.24,[(0,-.26),(.48,-.23),(.83,-.14),(.96,0),(.96,.1),(0,.1)],28)
win=rear('BackWindow','胶卷观察窗',-38,5,-112)
plate(win,steel,slot,-14.46,1.28,.06,[rect(-38.1,-5.65,5.24,18.1,2.6)])
plate(win,smoke,rect(-38.1,-5.65,5.21,18.09,2.56),-14.41,1.28,.14)
# Standard back, no date imprint opening. The felt belongs to the window.
plate(win,rubber,rect(-38.1,-5.65,18.73,29.23,1.36),-12.31,2,.28,
      [rect(-38.1,-5.65,8.44,20.15,2.03)])
for v in [10.65,-22.12]:
    plate(back,black,rect(-33.68,v,7.1,2.35,1.03),-13.05,.68,.12)
    screw(back,-43.26,v,-13.24,r=.81)
wire(back,black,[(a,b-.49,-13.12) for a,b in shoulder],.31)
wire(back,black,[(-46,-29.3,-13.12),(-46,23.6,-13.12),(-30,23.6,-13.12)],.32)
pad=rear('PressurePlate','浮动压片板',0,-12,-90)
platen=finish('Platen','17181c',.4,.49)
outline=[(-20.92,10.24),(-19.4,10.24),(-19.4,11.51),(-15.5,11.51),(-15.5,12.02),
 (17,12.02),(17.62,11.43),(21.9,11.43),(21.9,10.65),(23.64,10.65),(23.64,-19.05),
 (20.69,-19.05),(20.69,-22.71),(16.74,-22.71),(15.18,-24.15),(2.4,-24.15),
 (1.06,-22.91),(-10.49,-22.91),(-12.51,-24.27),(-17,-24.27),(-17,-22.84),(-20.92,-22.84)]
plate(pad,blk,rect(.48,-5.7,45.68,34.65,1.48),-12.73,.97,.29)
plate(pad,platen,outline,-11.68,.84,.12,[circle(.36,v,1.48,32) for v in [8.71,-20.47]])
for v in [8.71,-20.47]:
    lathe(pad,steel,.36,v,-11.54,[(0,-.78),(1.33,-.78),(1.33,.1),(1.15,.23),(.46,.23),(.32,.16),(0,.16)],36)
# Very shallow stipple on the contact surface, one mesh for the entire grid.
pts=[];faces=[]
for j in range(29):
    v=-21.96+j*1.12
    for i in range(37):
        u=-20.03+i*1.15
        if abs(u-.36)<1.86 and min(abs(v-8.71),abs(v+20.47))<1.9:continue
        n=len(pts)
        pts.extend([(a,b,-11.265) for a,b in circle(u,v,.279,8)]+[(u,v,-11.213)])
        faces.extend((n+k,n+(k+1)%8,n+8) for k in range(8))
make(pad,platen,pts,faces,name='Emboss')
guide=rear('DoorGuide','片尾压簧与导杆',24,13,-109)
# Rolled edges, three open notches and a return spring wound around the rod.
strap=[(27.81,10.88),(41.25,10.88),(41.25,-22.48),(27.81,-22.48),(27.81,-21.27)]
strap+=arc(29.94,-19.39,1.88,-pi/2,pi/2,16)+[(27.81,-17.51),(27.81,-14.12),(33.56,-14.12),
 (33.56,-4.02),(27.81,-4.02),(27.81,5.38)]+arc(29.94,7.31,1.93,-pi/2,pi/2,16)+[(27.81,9.24)]
plate(guide,finish('SpringSteel','adaba7',.88,.32),strap,-12.63,.39,.064)
for u,r in [(24.85,.89),(27.16,.47),(41.92,.51)]:
    disk(guide,chrome,u,-5.77,-11.94,r,33.85,'Y',.094)
    for v in [10.45,-21.99]:
        box(guide,steel,u,v,-12.35,2.05,.74,1.98,.12)
        ring(guide,chrome,u,v,-11.94,r+.2,r,1.38,'Y',32)
for v,h in [(8.44,3.32),(-19.27,5.38)]:ring(guide,chrome,41.92,v,-11.94,.86,.52,h,'Y')
wire(guide,steel,[(27.16+.64*cos(j*pi/8),.98+j*.021,-11.94+.64*sin(j*pi/8)) for j in range(193)],.155)
box(guide,chrome,23.42,-20.39,-12.01,4.13,2.49,.52,.24)
box(guide,steel,27.1,-10.75,-12.7,1.05,22.92,.45,.12)
hinge=part('HingePin','机背转轴',42,0,-62)
disk(hinge,chrome,47.36,-5.37,-13.14,.82,41.95,'Y')
for j in range(3):ring(back if j==1 else hinge,steel,47.36,8.28-13.66*j,-13.14,1.37,.84,13.59,'Y')
# DSC_0006. The rear shoulder runs down to the screw line, relieved around the eyepiece.
plate(crown,ti,[(-11.99,15.71),(52.45,15.71),(52.45,28.13),(21.47,28.13),(21.47,19.12),(6.54,19.12),(6.54,28.13),(-11.99,28.13)],-14.32,1.86,.056)
chamfer=[(15.25,28.06),(15.23,28.26),(15.13,28.57),(14.05,31.02),(13.86,31.31),(13.54,31.5),(12.65,31.5),(12.65,30.05),(13.39,28.06)]
# Carry the shoulder profile all the way to the battery bore in one side face.
corner=arc(-cz,cy,10.29,.4,1.3123,24)+[(5.65,31.5)]+chamfer[5::-1]+[(15.25,24.47)]
plate(crown,ti,corner,51.69,1.62,.025,axis='X',name='Battery corner of crown')
for l,r in [(-11.99,6.54),(21.47,50.88)]:
    plate(crown,ti,chamfer,(l+r)/2,r-l,.043,axis='X')
plate(crown,ti,[(14.52,29.94)]+chamfer[3:8]+[(13.31,29.94)],14.005,14.93,.024,axis='X')
lip=[(-29.39,24.91),(-28.16,24.76),(-27.22,24.29),(-26.35,23.48),(-21.17,16.67),(-20.43,16.07),(-19.68,15.79),(-18.92,15.71),(-12.04,15.71),(-12.04,28.11),(-29.39,28.11)]
plate(bridge,black,lip,-14.7,1.02,.083)
# The web between the two wheels follows the circular recess up to the rim.
plate(bridge,black,[(-40.74,15.18),(-24.89,15.18),(-24.89,13.87),(-35.49,13.87),
 (-37.92,13.93),(-40.74,14.96)],28.24,.27,.041,axis='Y')
# The side latch meets the shoulder on the same plane as the dial skirt.
plate(bridge,black,[(-2.89,25.35),(-.33,25.35),(-.33,28.09),(-2.89,28.09)],-51.74,1.45,.06,axis='X')
box(bridge,black,-13.81,29.71,-14.95,3.54,3.35,.6,.098)
plate(bridge,black,arc(-20.2,10.67,4.74,pi,2*pi,38)+arc(-20.2,10.67,4.47,2*pi,pi,38),29.73,3.28,.06,axis='Y')
for u in [-24.83,-15.57]:
    box(bridge,black,u,29.64,-12.89,.41,3.15,4.58,.064)
box(bridge,black,-20.2,27.82,-14.72,9.43,.63,.98,.065)
# Return under the encoder. Its green edge otherwise shows below the dial
# when looking upwards through the open back.
ring(bridge,blk,ax,25.3,az,8.14,2.67,.3,'Y',96)
box(bridge,black,-37.85,24.79,-7.81,18.1,.35,9.21,.1)
box(bridge,blk,-36.16,25.19,-13.93,13.53,.56,.27,.046)
for u,v in [(46,25.5),(-9.17,25.5),(-21.76,21.77)]:screw(bridge if u<-12 else crown,u,v,-15.24,'Z',-1,1.25)
eye=part('Eyepiece','取景目镜',0,28,-49)
plate(eye,rubber,rect(14.01,24.52,15.21,10.99,1.85),-15.5,3.9,.63,[rect(14.01,24.52,9.25,7.04,.63)])
# Titanium fillets surround the four corners of the soft eyecup.
for i in range(4):
    a=i*pi/2
    u,v=14.01+5.755*(1 if i in [0,3] else -1),24.52+3.645*(1 if i<2 else -1)
    plate(crown,ti,arc(u,v,1.88,a,a+pi/2,16)+[(u+2.69*cos(a+pi/4),v+2.69*sin(a+pi/4))],-14.65,1.17)
plate(eye,oc,rect(14.01,24.52,9.23,7.02,.55),-15.45,.69,.2)
plate(eye,clear,rect(14.01,24.52,9.2,7,.5),-16.06,.26,.08)

# Separate optical paths behind the three front windows.
af=part('AFMask','被动测距窗',-39,26,37)
vf=part('VFGlass','采光窗与取景窗',17,48,45)
for i,(u,v,w,h,r) in enumerate(wins[:3]):
    g=af if not i else vf
    plate(g,blk,rect(u,v,w-.24,h-.24,r),14.09,1.88,.11,[rect(u,v,w-1.86,h-1.8,.41)])
    plate(g,smoke if not i else clear,rect(u,v,w-.33,h-.33,r),15.06,.21,.06)
    if i==1:plate(g,frost,rect(u,v,w-1.72,h-1.68,.45),14.52,.57,.092)
for i,u in enumerate([-23.2,-17.8]):
    g=part('AFCondenser'+str(i),'测距物镜',-49+i*17,36,15)
    ring(g,black,u,24.12,12.96,2.08,1.69,2.48)
    lathe(g,cond,u,24.12,14,[(0,.5),(.89,.43),(1.36,.27),(1.71,0),(1.71,-1),(0,-1)],48)
plate(part('Rangefinder','测距光路',-37,15,0),blk,rect(-20.55,24.1,14.45,6.78,.45),8.77,5.69,.12,[rect(u,24.1,5.19,4.71,.51) for u in [-23.2,-17.8]])
finder=part('FinderHousing','取景器通道',4,29,-19)
plate(finder,black,rect(13.74,24.48,16.32,11.86,1),-.4,26,.29,[rect(13.74,24.48,13.96,9.42,.57)])
objective=part('FinderObjective','取景物镜',8,24,28)
plate(objective,dark,rect(13.53,24.42,14.2,9.51,.39),13.3,.8,.08,[rect(13.53,24.42,9.56,6.63,.26)])
plate(objective,glass,rect(13.53,24.42,13.92,9.27,.39),14.24,.73,.19)
plate(objective,black,rect(13.53,24.42,11.86,8.3,.47),12.03,1.68,.12,[rect(13.53,24.42,6.95,5.07,.4)])
plate(objective,frost,rect(13.53,24.42,5.15,4.07,.38),10.73,.88,.13)
plate(objective,black,rect(13.53,24.42,10.27,7.73,.58),10.85,.8,.08,[rect(13.53,24.42,5.15,4.07,.38)])
for a in [-.72,pi-.72]:
    wire(objective,chrome,[(u,v,14.64) for u,v in arc(13.53,24.42,6.91,a,a+1.44,26)],.061)
for i,(u,v,r) in enumerate(eyes):
    g=part(['Assist','Meter','LampBezel'][i],['辅助对焦灯','测光窗','自拍指示灯'][i],[-34,27,51][i],[9,4,14][i],33)
    ring(g,black,u,v,13.39,r-.12,r*.72,3.12)
    disk(g,blk,u,v,11.3,r-.15,1)
    lathe(g,lamp if i==2 else cond,u,v,14.29,[(0,.68),(.37*r,.58),(.7*r,.32),(.88*r,-.02),(.88*r,-1),(0,-1)],48)
    disk(g,clear,u,v,15,r-.13,.15,b=.045)
flash=part('FlashModule','闪灯反射腔',44,15,12)
u,v=37.03,21.38
plate(flash,chrome,rect(u,v,18.54,8.43,.29),12.54,4.15,.21,[rect(u,v,16.31,6.59,.34)])
box(flash,ivory,u,v,10.29,18.41,8.12,.64,.17)
xenon=part('Xenon','氙气闪光管',59,30,35)
disk(xenon,bulb,u,v,12.89,1.54,13.64,'X',.16)
for s in [-1,1]:disk(xenon,chrome,u+s*7.42,v,12.89,1.73,1.16,'X',.13)
diff=part('Diffuser','闪光灯菲涅耳窗',69,31,52)
plate(diff,clear,rect(u,v,18.48,8.33,.25),14.83,.49,.13)
for j in range(7):disk(diff,prism,u,v+(j-3)*1.04,15.08,.219,18.04,'X',.034,12)

# Light seals follow the rising shoulder. Keep the cartridge mouth open to the catch.
plate(core,blk,rect(12.6,-1.04,74.7,22.9,.22),14.53,1.81,.13,
      [rect(-6.5,3.54,3.5,.54,.15),rect(-22.14,-1.2,.59,3.61,.22),
       rect(18.35,1.24,1.78,.61,.1),rect(17.88,.02,1.92,.56,.14),rect(23.64,-8.07,2.31,.58,.12)],'Y')
box(core,blk,-36.4,23.46,.36,26.2,1.42,23,.17)
plate(core,blk,[(-49.8,23.98),(-28.6,23.98),(-20.68,14.5),(46.5,14.5),(46.5,16.2),(-19.94,16.2),(-27.92,25.06),(-49.8,25.06)],-11.67,1.1,.13)
box(core,blk,0,-29.67,-12.19,98.1,.71,.66,.093)
box(core,blk,.1,13.51,-11.11,44.41,1.4,.61,.094)
plate(core,black,[(-50,22.9),(-29.2,22.9),(-21,13.56),(46.5,13.56),(46.5,14.68),(-20.45,14.68),(-28.47,24.14),(-50,24.14)],-12.07,.92,.15)
# Black labyrinth under both shoulders. The rising roof follows the door
# rebate. The film side never sees the copper on the upper face.
plate(core,blk,[(-49.27,21.69),(-29.84,21.69),(-23.2,13.48),(-19.94,13.48),
 (-19.94,14.45),(-27.97,22.91),(-49.27,22.91)],-.15,21.87,.13)
plate(core,black,[(-49.75,22.25),(-29.17,22.25),(-21.11,13.32),(46.62,13.32),
 (46.62,17.16),(-19.39,17.16),(-27.19,24.83),(-49.75,24.83)],-13.06,.6,.067)
plate(core,blk,arc(ax,-az,8.32,pi/2,pi,28)+arc(ax,-az,8.16,pi,pi/2,28),25.22,2.91,.032,axis='Y')
box(core,blk,-23.81,19.12,-8.02,1.17,8.17,6.44,.098)
plate(core,blk,rect(32.52,.74,26.69,21.07,1.09),11.19,1.06,.08,[circle(31.5,.12,6.88)],'Y')
ring(core,black,31.5,11.76,-.12,7.63,6.83,1.0,'Y')
box(core,black,32.59,12.09,-10.69,26.37,2.82,1.35,.18)
# Thin bearing floor above the bottom gear train.
motorPocket=[(13.5,-9.3),(20,-9.3),(20,5.6),(17.55,5.6),(17.55,10.43),(15.95,10.43),(15.95,5.6),(13.5,5.6)]
plate(core,blk,rect(0,-.24,99.94,24.1,2.23),-27.02,.29,.035,
 [circle(-19.1,6,4.98),circle(-36,1.06,4.45),motorPocket,rect(20.88,4.87,.41,1.53,.13)],'Y')
bottom=[(-49,-29.72),(44,-29.72),(44,-26.46),(11.36,-26.46),(9.78,-27.97),(-4.58,-27.97),(-6.03,-29.42),(-49,-29.42)]
plate(core,black,bottom,-12.39,1.03,.12)
plate(core,blk,[(-5.29,-28.35),(10.58,-28.35),(11.47,-26.82),(44.78,-26.82),
 (44.78,-25.97),(10.45,-25.97),(9.18,-27.52),(-5.29,-27.52)],-12.2,.68,.072)
box(core,blk,-31.62,-27.85,-12.12,34.76,1.87,.66,.073)
plate(core,blk,rect(-36.46,1.15,24.75,21.56,.18),-26.55,.59,.04,[circle(-36,1.06,4.62)],'Y')
plate(core,blk,rect(32.51,.88,26.11,20.48,1.04),-24.09,.71,.056,[circle(31.5,.12,7.27)],'Y')
plate(core,black,[(-49,-29.16),(-6.1,-29.16),(-4.44,-27.69),(9.49,-27.69),(11.1,-26.03),
 (43.7,-26.03),(43.7,-25.36),(10.81,-25.36),(9.14,-26.94),(-4.52,-26.94),(-5.94,-25.06),
 (-13.35,-25.06),(-14.22,-26.34),(-14.22,-28.52),(-49,-28.52)],-12.13,1.14,.14,
 [circle(u,-27.06,1.39) for u in [-11.91,-7.61]])
for u in [-11.91,-7.61]:
    ring(core,blk,u,-27.06,-12.16,1.39,1.13,1.18)
    disk(core,brass,u,-27.06,-12.33,1.11,1.11,b=.29)
box(core,black,49.69,-6.47,-7,3.15,40.92,12.34,.47)
box(core,blk,-49.46,-3.25,-6.86,1.56,51.45,11.97,.29)
for u,r,cy0,height in [(-36,12.68,-2.19,49.92),(32.51,12.38,-5.54,37.57)]:
    edge=arc(u,1.06,r,pi,2*pi,56)+arc(u,1.06,r+1.03,2*pi,pi,56)
    if u>0:
        edge=[(a,max(b,-8.31 if i<57 else -9.22)) for i,(a,b) in enumerate(edge)]
    plate(core,blk,edge,cy0,height,.1,axis='Y')
    for q in [-1,1]:box(core,blk,u+q*(r+.5),cy0,-6.03,1.04,height,10.06,.11)
for u in [-22.95,18.47]:
    box(core,black,u,-5.26 if u>0 else -6.44,-6.59,3.03,36.68 if u>0 else 39.04,8.38,.17)
    box(core,black,u,12.69,-11.54,2.91,1.4,1.56,.12)
gate=part('FilmGate','24 × 36 mm 片门',0,0,-37)
plate(gate,black,rect(x,y,42.85,39.36,.51),-9.51,2.55,.12,[rect(x,y,36,24,.12)])
rails=part('GuideRails','上下导片轨',0,0,-55)
for s in [-1,1]:
    v=y+13.66*s
    edge=arc(-19.49,0,.91,pi/2,1.5*pi,12)+[(20.28,-.91),(20.28,-.14),(17.44,-.14),(17.09,.91)]
    plate(rails,chrome,[(x-s*u,v+s*w) for u,w in edge],-10.94,.32,.067)
    box(rails,blk,x-s*19.4,v+s*.67,-10.91,2.31,1.31,.23,.06)
tunnel=part('LightTunnel','遮光框与后镜组卡口',0,0,-16)
plate(tunnel,blk,rect(x,y,39.89,30.82,2.51),-5.89,4.18,.31,[rect(x,y,35.58,23.98,.18)])
throat=[(-17.47,-6.44),(-14.49,-11.6),(14.49,-11.6),(17.47,-6.44),(17.47,6.44),(14.49,11.6),(-14.49,11.6),(-17.47,6.44)]
plate(tunnel,black,[(u+x,v+y) for u,v in throat],-7.23,1.67,.13,
      [rect(x,y,25.38,20.87,.17)]+[circle(x+u,y,1.04,28) for u in [-15.51,15.51]])
for s in [-1,1]:
    disk(tunnel,blk,x+s*15.51,y,-6.69,1.09,.72)
    for u in [-10.26,9.44]:disk(tunnel,blk,x+u,y+s*11.43,-8.09,.64,.24,b=.084)
for u,v in [(10.24,-8.47),(-12.06,.53)]:screw(tunnel,x+u,y+v,-4.26,'Z',-1,1.03)
screw(tunnel,x-12.35,y-11.46,-8.1,'Z',-1,.92)
plate(tunnel,black,rect(x,y,35.77,25.34,1.26),-3.91,.48,.11,[circle(x,y,10.8,96)])
ring(tunnel,blk,x,y,-1.87,11.61,10.76,3.88)
ring(tunnel,blk,x,y,-4.79,10.76,10.48,1.92)
# Rear light trap between the slotted seat and the sliding rear cell.
trap=node('LightTrap',tunnel,(x,y,-5.65))
ring(trap,blk,x,y,2.105,10.32,8.39,15.51)
rearSleeve=node('RearSleeve',tunnel)
ring(rearSleeve,blk,x,y,-6.03,10.34,8.36,.76)
for a in [-.38,pi-.38]:
    plate(rearSleeve,black,arc(x,y,10.11,a+.023,a+pi-.023,56)+arc(x,y,8.52,a+pi-.023,a+.023,56),-6.41,.48,.06)
plate(core,orange,rect(39.92,-28.15,5.67,1.22,.58),-13.01,.25,.071)
# PPP detached drum, 48 peaks in the lower rim. Both hooks catch the same perforation row.
spool=part('Takeup','双齿卷片轴与内齿圈',31,2,-25)
drum=node('Drum',spool,(31.5,0,-.12))
u,z=31.5,-.12
lathe(drum,blk,u,0,z,[(5.36,-25.19),(11.28,-25.19),(11.28,-24.66),(11.04,-24.54),
 (6.83,-24.54),(6.65,-24.23),(6.65,11.35),(6.4,11.66),(5.51,11.66),(5.36,11.45)],96,'Y')
teeth=[(u+r*cos(a),-z+r*sin(a)) for i in range(48) for f,r in [(0,10.93),(.21,10.93),(.44,9.88),(.71,9.88)] for a in [(i+f)*tau/48]]
plate(drum,blk,circle(u,-z,11.28,144),-25.87,1.39,.053,[teeth],'Y')
for a in [-.31,.39]:
    hook=[(-.47,6.55),(.53,6.55),(.53,7.51),(-.16,7.77),(-.47,7.54)]
    plate(drum,black,[(u+i*cos(a)+k*sin(a),-z+k*cos(a)-i*sin(a)) for i,k in hook],7.85,1.12,.1,axis='Y')
roller=part('Sprocket','卷片导辊与支座',17,-36,-18)
plate(roller,blk,[(19.2,.32),(23.12,.32),(25.97,1.92),(26.92,1.92),(26.92,-14.41),
 (25.81,-14.41),(23.15,-12.74),(19.2,-12.74)],-8.85,1.48,.28)
disk(roller,chrome,25.71,-6.34,-10.04,.71,15.68,'Y',.095)
for v in [-.48,-12.19]:
    disk(roller,chrome,25.71,v,-10.04,1.02,2.84,'Y',.11)
    box(roller,steel,20.88,v*.68-1.78,-9.88,1.17,2.19,.64,.091)
fork=part('RewindFork','回卷轴叉与轴套',-27,-37,-4)
shaft=node('ForkShaft',fork,(-36,0,-1.06))
lathe(shaft,blk,-36,0,-1.06,[(0,-27.49),(4.39,-27.49),(4.39,-22.05),(4.11,-21.77),(2.98,-21.77),(2.87,-20.93),(0,-20.93)],48,'Y')
plate(shaft,black,[(-38.66,-21.11),(-38.66,-18.12),(-37.28,-16.36),(-34,-16.36),(-33.38,-17.34),(-33.38,-21.11)],-1.06,2.36,.29)
dx=part('DXContacts','DX 编码弹片与载座',-30,-1,-29)
dxAngle=-.86
def spring(t,r):
    a=dxAngle
    return (-36+r*cos(a)-t*sin(a),1.06+r*sin(a)+t*cos(a))
plate(dx,blk,[spring(t,r) for t,r in [(-2.46,12.65),(2.46,12.65),(2.46,13.21),(-2.46,13.21)]],-4.93,31.76,.1,axis='Y')
for j in range(6):
    v=8.36-j*5.12
    bend=[(-2.28,12.74),(-1.97,12.07),(-1.53,11.73),(-1.04,11.69),(-.59,11.97),(.84,11.97),(1.64,12.44),(2.09,12.67)]
    plate(dx,brass,[spring(t,r+d) for d,row in [(0,bend),(.22,bend[::-1])] for t,r in row],v,3.25,.085,axis='Y')
    p,q=spring(-1.11,11.73)
    disk(dx,nickel,p,v,-q,.18,2.89,'Y',.084,16)
catch=part('CartridgeSpring','暗盒压簧与锁片',-56,0,-18)
plate(catch,steel,[(-47.81,-9.62),(-42.32,-9.62),(-42.32,13.3),(-43.17,13.3),(-43.17,21.42),
 (-47.06,21.42),(-47.06,13.3),(-48.13,13.3)],-4.61,.43,.11,[rect(-45.18,-5.13,1.42,4.89,.64)])
plate(catch,chrome,[(4.77,-3.54),(6.14,-2.64),(6.26,8.11),(5.93,10.37),(5.71,10.3),(6,7.9),(5.88,-2.61),(4.55,-3.45)],-47.01,2.04,.078,axis='X')
plate(catch,chrome,[(4.42,13.1),(6.96,20.32),(9.03,20.99),(9.03,21.67),(6.72,20.98),(4.75,15.41)],-45.12,3.98,.13,axis='X')
for u,v in [(-45.1,12.76),(-43.87,-5.38),(-46.61,-5.38)]:screw(catch,u,v,-4.88,'Z',-1,1.08)
# Film loading instructions wrap around the far wall of the cartridge.
def labelpoint(s,v,r=12.43):
    return (-36-r*sin(s/12.53),v,r*cos(s/12.53)-1.06)
plate(core,frost,arc(-36,1.06,12.53,-2.07,-1.07,42)+arc(-36,1.06,12.66,-1.07,-2.07,42),-.39,28.25,.03,axis='Y')
fontpath=Path('/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc')
jp=bpy.data.fonts.load(str(fontpath)) if fontpath.exists() else None
for j,line in enumerate(['フィルム先端を','の範囲に','置いて、裏ブタ','をしめて下さい','Place film tip','by mark','then close','the cover.']):
    if j<4 and not jp:continue
    pitch=1.54 if j<4 else .86 if j==4 else 1.08
    for i,c in enumerate(line):
        if c==' ':continue
        t=-5.38+i*pitch+pitch/2+(4.01 if j==1 else 0)
        o=text(core,c,*labelpoint(t,1.53-j*2.02-(.33 if j>=4 else 0)),pitch*.85 if c not in 'il.' else .23,1.42 if j<4 else .34 if c=='.' else 1.73 if c in 'Pflthby' else 1.33,ink,'B')
        if j<4:o.data.font=jp
        o.rotation_euler.z-=t/12.53
def stroke(points,m=ink,r=.091):
    wire(core,m,[labelpoint(t,v,12.38) for t,v in points],r)
for j in range(2):
    v=10.85-j*5.04
    stroke([(-5.42,v-1.61),(-5.42,v+1.58),(-.94,v+1.58),(-.45,v+2.01),(.89,v+2.01),(1.25,v+1.58),(2.34,v+1.58),(2.34,v-1.61),(-5.42,v-1.61)])
    stroke([(-.94,v-1.61),(-.94,v+1.56)])
    stroke([(-.9,v+1.54),(.35,v+1.54),(1.64,v+.81),(1.64,v-1.51)])
    for k in range(9):
        t=-5.07+k*.46
        stroke([(t,v-.22),(t,v+.61+j*.4*sin(pi*k/8))],ink,.24)
    stroke([(-5.17,v-1.04),(-4.12,v-1.04)],orange,.17)
    if j:
        for s in [-1,1]:stroke([(4.31+t,v+t*s) for t in [-1,1]],orange,.19)
    else:stroke(arc(4.31,v,1.03,0,tau,24),ink,.13)
for t,v in [(-3.32,-.48),(4.25,-8.86)]:stroke([(t-1,v),(t+1,v)],orange,.23)

# Lens assembly. Local positions are the extended state. Travel is relative
# to that state and stops before the rear guide rails.
def optic(name,title,station,stroke=17.4):
    g=part(name,title,0,0,station)
    g['lensStation']=float(station)
    g['stroke']=float(stroke)
    return g
mount=optic('LensMount','镜筒安装座',0,0)
ring(mount,blk,x,y,3.265,19.73,19.37,12.57,n=144)
ring(mount,blk,x,y,12.255,19.73,19.37,2.03,n=144)
tube=optic('OuterTube','外层伸缩镜筒',21,8.55)
lathe(tube,ti,x,y,0,[(17.37,6.1),(19.36,6.1),(19.36,23.64),(19.24,23.79),(17.63,23.79),(17.37,23.56)],144)
ring(tube,black,x,y,23.42,17.42,17.11,.56,n=128)
nose=optic('InnerTube','内层伸缩镜筒',41)
lathe(nose,ti,x,y,0,[(15.78,14.6),(17.04,14.6),(17.04,32.42),(16.88,32.62),(16.57,32.62),(16.5,32.06),(16.68,31.93),(16.68,30.75),(15.78,30.75)],144)
ring(nose,blk,x,y,32.13,16.57,13.11,.42,n=128)
bezel=optic('NameRing','Sonnar T* 铭圈',152)
# Narrow bevels leave a flat printing surface between the two polished lips.
lathe(bezel,ti,x,y,0,[(13.29,32.335),(16.51,32.335),(16.51,32.71),(16.415,32.805),
    (16.32,32.805),(13.48,32.805),(13.385,32.805),(13.29,32.71)],160)
ringInk=finish('LensLettering','45454e',.05,.64)
ringRed=finish('LensCoatingMark','cc4433',.04,.56)
# DSC_0002, viewed from the front. Angles from twelve/six o'clock, right positive.
# Place glyphs by their baseline, so lowercase letters and the decimal sit low.
def ringLetter(ch,deg,w,h,baseline,side=1):
    a=radians(deg)
    r=baseline+side*h/2
    text(bezel,ch,x+r*sin(a),y+side*r*cos(a),32.849,w,h,ringInk,angle=-side*a)

def ringMark(deg,r,outline,material=ringInk,side=1):
    a=radians(deg)
    points=[(x+(r+side*v)*sin(a)+u*cos(a),y+(side*r+v)*cos(a)-side*u*sin(a)) for u,v in outline]
    plate(bezel,material,points,32.849,.006)

# Uniform ink width along the rounded figures. Each segment is a line or cubic.
def pen(start,*segments):
    path=[Vector(start)]
    for s in segments:
        if len(s)==2:path.append(Vector(s))
        else:
            curve=geometry.interpolate_bezier(path[-1],Vector(s[:2]),Vector(s[2:4]),Vector(s[4:]),13)
            path.extend(v.to_2d() for v in curve[1:])
    normals=[Vector((p.y-q.y,q.x-p.x)).normalized() for p,q in zip(path,path[1:])]
    offsets=[.13*(u+v)/(1+u.dot(v)) for u,v in zip([normals[0]]+normals,normals+[normals[-1]])]
    return [p+d for p,d in zip(path,offsets)]+[p-d for p,d in zip(path,offsets)][::-1]

for ch,deg,w in zip('Sonnar',[-52.9,-46,-39.3,-32.6,-25.5,-19],[1.28,1.11,1.08,1.08,1.22,.86]):
    ringLetter(ch,deg,w,1.89 if ch=='S' else 1.34,14.12)
# 2.8/35
ringMark(-4.3,14.85,pen((-.44,.38),(-.44,1.01,.43,1.03,.43,.41),
    (.43,.14,.16,-.09,-.05,-.28),(-.44,-.61),(-.44,-.82),(.57,-.82)))
ringMark(-.3,14.01,circle(0,0,.15,24))
ringLetter('8',3.6,1.15,1.93,13.86)
ringMark(10.4,14.82,[(-.54,-.91),(-.29,-.91),(.54,.91),(.29,.91)])
ringLetter('3',17.1,1.14,1.93,13.81)
ringMark(23.2,14.77,pen((.47,.82),(-.32,.82),(-.39,.03),(-.10,.24,.45,.18,.45,-.33),
    (.45,-1.03,-.38,-1.02,-.45,-.44)))
# Carl Zeiss
ringMark(-21.9,15.06,pen((.56,.33),(.51,.99,-.54,.97,-.54,.26),(-.54,-.26),
    (-.54,-.97,.51,-.99,.56,-.33)),side=-1)
for ch,deg,w in [('a',-14.7,1.21),('r',-8.8,.82),('e',13.2,1.08),('s',23,1.05),('s',28.7,1.05)]:
    ringLetter(ch,deg,w,1.29,15.96,-1)
ringMark(6.9,15.05,[(-.64,.88),(.64,.88),(.64,.66),(-.31,-.62),(.64,-.62),(.64,-.88),
    (-.64,-.88),(-.64,-.66),(.31,.62),(-.64,.62)],side=-1)
ringMark(-3.9,15.1,[(-.2,.87),(.045,.87),(.045,-.54),(.09,-.61),(.24,-.65),(.24,-.86),
    (.05,-.86),(-.09,-.82),(-.17,-.72),(-.2,-.57)],side=-1)
ringMark(18.2,15.32,rect(0,0,.24,1.28),side=-1)
ringMark(18.2,14.34,circle(0,0,.125,24),side=-1)
ringMark(38.5,14.81,[(-.66,.98),(.66,.98),(.66,.71),(.145,.71),(.145,-.98),
    (-.145,-.98),(-.145,.71),(-.66,.71)],ringRed)
# Six straight, square-ended arms, aligned with the local radius.
star=[]
for j in range(6):
    a=j*pi/3
    star.extend((u*cos(a)-v*sin(a),u*sin(a)+v*cos(a)) for u,v in [(.13,.96),(-.13,.96),(-.13,.13*sqrt(3))])
ringMark(45.9,14.77,star,ringRed)
baffle=optic('Baffles','遮光纹与滤镜卡口',143)
holes=[rect(x,y,20.14,18.6,7.35)]
for s in [-1,1]:
    a=pi/2*s
    holes.append(arc(x,y,12.91,a-.255,a+.255,21)+arc(x,y,11.63,a+.255,a-.255,21))
    plate(baffle,black,arc(x,y,12.93,a-.26,a+.26,21)+arc(x,y,11.5,a+.26,a-.26,21),31.92,.23)
    plate(baffle,dark,arc(x,y,12.87,a-.25,a,13)+arc(x,y,12.25,a,a-.25,13),32.44,.29)
plate(baffle,black,circle(x,y,13.28,144),32.38,.74,.06,holes)
disk(baffle,ivory,x,y+10.93,32.764,.41,.047)
for i in range(5):
    def opening(t):return rect(x,y,20.17-t*.706,18.63-t*.474,7.35-t*.102,16)
    plate(baffle,dark if i%2 else black,opening(i),31.95-i*.143,.151,.027,[opening(i+1)])
# Two wide and two narrow stampings on opposing pivots. Handedness from the
# assembled barrier. Travel, enlarged drive clearances and slot arcs estimated.
from math import asin
a=radians(40)
def bladeXY(u,v):
    return x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a)
barrier=optic('Barrier','镜头保护叶片与枢轴',134)
drive=optic('BarrierDrive','保护叶片拨环（行程推定）',130)
barrierFinish=finish('BladeSilver','c9c9c4',.21,.41)
cam=node('DriveRing',drive,(x,y,0))
holes=[]
for t in [a,a+pi]:
    holes.append(arc(x,y,14.22,t-.32,t+.15,20)+arc(x,y,11.38,t+.15,t-.32,20))
    plate(cam,black,arc(x,y,15.68,t+.39,t+.83,14)+arc(x,y,14.5,t+.83,t+.39,14),30.81,.28)
plate(cam,blk,circle(x,y,15.59,128),30.59,.24,.043,[circle(x,y,10.39,96)]+holes)
for i in range(4):
    s=1 if i<2 else -1
    inner=i%2==0
    pivotU=(-12.8 if inner else 12.8)*s
    u,v=bladeXY(pivotU,0)
    leaf=node('Barrier'+str(i),barrier,(u,v,0))
    leaf['opening']=.77 if inner else -.536
    leaf.rotation_euler.y=-leaf['opening']
    alpha=atan2(.21,1)
    beta=asin(2.86/(9.46*sqrt(1+.21**2)))
    if inner:
        profile=[(-11.78,-.6),(-10.65,.012),(9.46,.012)]+arc(0,0,9.46,.005,beta-alpha,5)
        profile+=arc(0,0,9.46,pi-beta-alpha,pi-.19,11)+[(-11.42,1.41)]
        profile+=arc(-12.8,0,1.07,1.36,5.89,20)
    else:
        profile=arc(12.8,0,1.07,3.76,7.63,18)+[(11.5,1.78),(8.96,3.56)]
        profile+=arc(0,0,9.46,.38,pi-beta-alpha,42)+[(9.14,.92),(10.71,.29)]
    h=30.813+i*.121
    plate(leaf,ivory if inner else barrierFinish,[bladeXY(s*j,s*k) for j,k in profile],h,.092,.017,[circle(u,v,.65,24)])
    if inner:
        disk(barrier,steel,u,v,30.976,.58,.59,b=.04)
        disk(barrier,black,u,v,31.297,.79,.11,b=.021)
    p,q=bladeXY(pivotU+s*(1.59 if inner else -1.59),s*.63)
    disk(leaf,steel,p,q,h-.061,.31,.12,b=.019,n=20)
retainer=optic('Retainer','前组压环',126)
ring(retainer,blk,x,y,29.14,13.56,6.51,2.61)
for j in range(5):ring(retainer,black,x,y,30.57-j*.115,9.87-.34*j,9.48-.34*j,.16)
ring(retainer,dark,x,y,29.86,6.54,6.42,.81)
# Supplied Sonnar section. Light comes from the top. Shared profiles
# make the two cemented interfaces coincide at every sampled radius.
join34=[(355,0),(355,34),(350,66),(340,94)]
join56=[(449,0),(449,37),(449,74),(449,111)]
sections=[
 ('前组正弯月片',122,[(189,0),(189,48),(205,92),(233,125)],[(240,0),(240,37),(243,74),(249,108)],[]),
 ('前组负透镜',114,[(250,0),(250,36),(250,72),(250,108)],[(267,0),(267,36),(275,67),(289,92)],[(274,108)]),
 ('前双胶合片 · 正片',102,[(280,0),(280,33),(283,65),(290,94)],join34,[]),
 ('前双胶合片 · 负片',96,join34,[(371,0),(371,28),(372,58),(374,85)],[(366,94),(367,85)]),
 ('后双胶合片 · 凹面片',75,[(431,0),(431,39),(427,73),(420,92)],join56,[(420,111)]),
 ('后双胶合片 · 凸面片',65,join56,[(522,0),(522,50),(511,98),(493,139)],[(449,123),(473,139)])]
for i,(title,station,frontFace,rearFace,edge) in enumerate(sections):
    g=optic('Element'+str(i),'Sonnar G%d · '%(i+1)+title,station)
    glass_element(g,i,x,y,789.4,.0508,frontFace,rearFace,edge)
cell=optic('RearCell','后组镜座',55)
lathe(cell,blk,x,y,0,[(7.21,10),(10.34,10),(10.34,18.39),(5.76,18.39),(5.76,17.38),(6.38,17.38),(7.21,16.09)])
ring(cell,dark,x,y,10.32,9.4,7.25,.92)
frontcell=optic('FrontCell','前组镜座',108)
lathe(frontcell,black,x,y,0,[(4.93,21.34),(10.6,21.34),(10.6,27.81),(6.53,27.81),(6.53,27.49),(5.61,27.32),(5.61,25.55),(4.93,25.31)])
shutter=optic('Leaf','镜间快门',84)
blades=[finish('Curtain'+str(i),c,.34,.43) for i,c in enumerate(['45454a','4c4c50','535356'])]
for v in [18.79,20.96]:ring(shutter,black,x,y,v,15.33,7.66,.64)
ring(shutter,black,x,y,19.87,15.33,15.18,1.54)
for i in range(3):
    g=node('Petal'+str(i),shutter)
    a=i*tau/3
    contour=arc(x,y,7.59,a-.07,a+tau/3+.07,32)
    for j in range(1,19):
        r=7.59*(1-j/18);b=a+tau/3+.07+.51*sin(pi*j/18)
        contour.append((x+r*cos(b),y+r*sin(b)))
    for j in range(1,18):
        r=7.59*j/18;b=a-.07+.51*sin(pi*j/18)
        contour.append((x+r*cos(b),y+r*sin(b)))
    plate(g,blades[i],contour,19.36+i*.131,.09,.032)
    wire(g,ink,[(u,v,19.31+i*.131) for u,v in contour[32:51]],.054)
def estimate(name,title,*offset):
    g=part(name,title+'（布局推定）',*offset)
    g['estimated']=True
    return g
# t3017/18/29: component face looks up, below the removable finder.
# On this plane u=X and v=-Z. Two deep notches flank the shutter tongue.
pcb=part('PCB','取景器下方主板',-22,32,20)
pcb['basis']='minoltakid 17–18 / 29–30 · 元件面朝上'
pcb['system']='electrical'
mask=finish('SolderMask','146845',.22,.42)
board=[(-20.95,6.68),(-20.95,9.64),(6.23,9.64),(6.23,8.11),(17.21,8.11),
 (17.21,-5.91),(6.13,-5.91),(6.13,-9.83),(1.52,-9.83),(1.52,-7.93),
 (-12.18,-7.93),(-12.18,-9.83),(-16.75,-9.83),(-16.75,2.98),(-20.95,2.98)]
plate(pcb,mask,board,16.66,.64,.073,axis='Y')
for u,v in [(-15.83,-8.34),(4.71,-8.43),(1.4,4.88),(-19.87,8.53)]:
    ring(pcb,brass,u,17.015,-v,.48,.24,.061,'Y',24)
# The orange top sheet continues over the finder to the LCD (13–16,31).
# Control tongue fits under the release, above the AF module.
controls=estimate('ControlFlex','快门按钮触片与软板',-46,27,34)
plate(controls,copper,[(-20.78,17.16),(-16.24,17.16),(-16.24,28.39),(-20.78,28.39)],-2.54,.14)
plate(controls,copper,[(-32.58,-9.59),(-17.95,-9.59),(-16.24,-7.88),(-16.24,2.54),
 (-20.78,2.54),(-20.78,-3.02),(-32.58,-3.02)],28.39,.145,.032,axis='Y')
for v,r in [(28.54,2.76),(28.68,1.02)]:disk(controls,brass,-28.7,v,6.38,r,.15,'Y',.04)
ring(controls,blk,-28.7,28.64,6.38,2.28,1.18,.1,'Y')
lathe(controls,steel,-28.7,28.64,6.38,[(2.55,0),(2.22,.28),(1.01,.65),(0,.74),(0,.63),(1,.55),(2.52,-.085)],40,'Y')
disk(controls,blk,-28.7,29.65,6.38,1.16,.68,'Y',.15)
# Bridge below the finder, coming up in front of the battery, behind the flash.
display=estimate('DisplayRibbon','液晶与模式按键软板',9,46,33)
plate(display,copper,[(-17.61,7.64),(7.81,7.64),(9.84,5.63),(27.38,5.63),(30.17,2.36),
 (30.17,-7.42),(25.07,-7.42),(23.93,-2.68),(13.13,-2.68),(10.41,-6.91),
 (-13.44,-6.91),(-16.64,-3.94)],29.49,.15,.04,axis='Y')
box(display,copper,-7.81,23.71,-7.42,18.39,11.56,.16,.044)
for i in range(8):box(display,foil,4.46,29.581,-4.46+i*.56,39.52,.03,.12)
# Power takeoff from the inward CR2 terminal, along the end face of the cradle.
powerlead=estimate('Wiring','电池正极触片与引带',34,17,26)
disk(powerlead,nickel,22.26,cy,cz,2.49,.19,'X',.054)
plate(powerlead,copper,[(-4.14,16.21),(3.89,16.21),(3.89,cy),(2.11,cy),(2.11,17.07),(-4.14,17.07)],22.19,.112,.036,axis='X')
box(powerlead,copper,12.12,16.094,4.11,20.19,.18,.93,.04)
box(powerlead,copper,2.06,16.094,.64,.86,.18,6.93,.035)
plate(display,copper,rect(36.54,-6.1,23.59,8.16,.75),29.33,.15,.041,axis='Y')
plate(display,nickel,rect(36.55,-6.29,20.13,1.18,.19),29.52,.23,.042,axis='Y')
for u in [33.25,44.27]:
    plate(display,copper,rect(u,4.8,5.13,14.19,.78),29.41,.15,.034,axis='Y')
    ring(display,brass,u,29.53,-9.57,2.11,1.38,.15,'Y')
    disk(display,steel,u,29.73,-9.57,1.62,.31,'Y',.13)
sense=estimate('FPC','DX 触片软板',-38,-4,21)
plate(sense,copper,arc(-36,1.06,13.83,-1.02,-.1,36)+arc(-36,1.06,14,-.1,-1.02,36),-4.92,31.85,.054,axis='Y')
for j in range(6):
    v=8.36-j*5.12
    plate(sense,foil,arc(-36,1.06,14.09,dxAngle-.087,dxAngle+.087,6)+arc(-36,1.06,13.99,dxAngle+.087,dxAngle-.087,6),v,2.12,.032,axis='Y')
plate(sense,copper,[(-22.2,-2.78),(-18.02,-2.78),(-18.02,2.52),(-20.92,2.52),(-20.92,.4),(-22.2,.4)],17.97,.16,.034,axis='Y')
box(sense,copper,-22.14,14.28,1.2,.16,7.53,3.06,.036)
# Fan-out from the six photographed gold springs. Schematic paths on the coverlay.
for j in range(6):
    v=8.36-j*5.12
    end=-.15-j*.025
    path=[(u,v,-q) for u,q in arc(-36,1.06,14.038,dxAngle,end,23)]
    z=path[-1][2]
    path.extend([(path[-1][0],10.67,z),(-22.04,11.52,z),(-22.04,17.84,z),(-20.48+.41*j,17.86,z),(-20.48+.41*j,17.86,-2.59)])
    wire(sense,foil,path,.059)
baseflex=estimate('RearPCB','底部与片仓触点板',0,-39,14)
plate(baseflex,mask,[(-13.72,11.7),(-13.72,8.24),(-8.75,8.24),(-4.31,3.89),(15.07,3.89),
 (15.07,8.23),(-4.59,8.23),(-6.44,11.7)],-29.72,.46,.06,axis='Y')
for i in range(4):
    u=-2.47+5.18*i
    disk(baseflex,nickel,u,-30.39,-6,.71,.91,'Y',.08)
    disk(baseflex,brass,u,-29.41,-6,1.26,.15,'Y',.04)
for u in [-11.91,-7.61]:
    box(baseflex,copper,u,-28.41,-11.3,2.18,2.38,.21,.07)
    disk(baseflex,nickel,u,-27.06,-11.54,.76,.51,b=.07)
# Two equal legs give the moving shutter 17.4 mm of travel without stretching.
# Fold angle, conductor layout and cable width are estimates. The real flex is continuous.
from math import acos
ribbon=estimate('ShutterFlex','镜间快门折返排线',-36,5,50)
ribbon['basis']='minoltakid 18 / 25 / 29 · 确认两端和宽带，内折轨迹推定'
plate(ribbon,copper,[(-10.36,1.08),(-.21,1.08),(-.21,-7.61),(-1.81,-8.47),
 (-8.08,-8.47),(-10.36,-7.31)],17.29,.145,.042,axis='Y')
for j in range(13):box(ribbon,foil,-9.77+.73*j,17.39,2.74,.19,.053,7.64,.015)
box(ribbon,copper,-6.45,15.86,2.49,3.15,.16,12.17,.037)
box(ribbon,copper,-6.45,16.59,8.53,3.15,1.44,.16,.036)
plate(ribbon,copper,[(-7.26,4.38),(-6.45,4.38),(-6.45,6.82),(-5.03,8.16),(-5.03,15.93),
 (-7.97,15.93),(-7.97,8.16),(-7.26,6.82)],-3.54,.14,.027)
for s in [-1,1]:
    wire(ribbon,foil,[(-6.49,5.6+s,-3.46),(-6.86+.24*s,5.6+s,-3.46),(-6.86+.24*s,7.19,-3.46),(-6.55+s*1.09,8.29,-3.46),(-6.55+s*1.09,16.24,-3.46)],.043)
for j,z in enumerate([-3.54,18.39]):
    g=node('FlexLeg'+str(j),ribbon,(-6.45,5.6,z))
    direction=1-2*j
    g['span']=11.46
    g.rotation_euler.z=direction*acos((18.39+3.54)/(2*g['span']))
    box(g,copper,-6.45,5.6,z+direction*5.73,.124,2.43,11.46,.047)
    for v in [4.57,6.63]:box(g,foil,-6.518,v,z+direction*5.73,.018,.105,11.46)
disk(shutter,brass,-6.45,5.6,18.394,1.27,.15,b=.032)
# Functional cutaway. All dimensions here are inferred envelopes unless the
# part is identified directly in a photo. There is no claim of OEM gearing.
def internal(name,title,system,offset,source='空间推定'):
    g=estimate(name,title,*offset)
    g['system']=system
    g['basis']=source
    return g

# The replacement spool shows an internal ring, but the supplied open-base
# photograph places the film drive underneath the body. Keep the bore clear.
def gear(g,u,v,z,n,module,h,ri,phase=0,axis='Y',material=ivory,windows=()):
    r=n*module/2
    path=[(u+(r+k*module)*cos(a),v+(r+k*module)*sin(a)) for i in range(n)
        for f,k in [(-.45,-1.19),(-.266,-1.19),(-.169,.16),(-.081,.79),(.081,.79),(.169,.16),(.266,-1.19)]
        for a in [(i+phase+f)*tau/n]]
    plate(g,material,path,z,h,.018,[circle(u,v,ri,60),*windows],axis)
def drivePart(name,title,dx,dy,dz):
    return internal(name,title,'transport',(dx,dy,dz),'卷片轴内孔及端面')
mx,mz=31.5,-.12
bush=drivePart('SpoolBearing','卷片轴上轴套',50,29,-15)
ring(bush,dark,mx,9.77,mz,5.36,5.27,2.23,'Y')
thrust=drivePart('SpoolThrust','收片轴推力垫圈',51,-24,-12)
ring(thrust,steel,mx,-24.28,mz,7.19,6.79,.49,'Y')
support=drivePart('ForkBearing','回卷叉下轴承',-41,-26,-6)
ring(support,brass,-36,-27.69,-1.06,3.28,1.57,.47,'Y')
output=drivePart('ForkCoupling','回卷轴联轴座',-39,-42,-6)
ring(output,dark,-36,-28.23,-1.06,3.92,1.76,.71,'Y')
disk(output,steel,-36,-28.01,-1.06,1.48,1.81,'Y')
# minoltakid.com/9, t3007 (removed) and t3026 (installed). The red belt
# drives a stepped train beside the lens, independent of the take-up spool.
# Pitch counts and tier heights implement one possible mesh, not a parts list.
def observed(name,title,system,offset,photos):
    g=part(name,title,*offset)
    g['system']=system
    g['basis']='minoltakid '+photos+' · 可见轮廓，尺寸推算'
    return g
def train(name,title,offset):
    return observed(name,title,'focus',offset,'07 / 19 / 26')
# Left cheek, the DX flex, shield and four-colour harness (04–07, 28).
cheek=observed('LeftFlex','左侧 DX 与底部焊盘软板','electrical',(-54,-9,31),'05 / 28 / 29')
plate(cheek,copper,[(-48.12,-24.92),(-32.92,-24.92),(-32.92,-16.09),(-39.43,-16.09),
 (-39.43,-1.33),(-33.4,-1.33),(-33.4,24.48),(-40.08,24.48),(-40.08,13.64),
 (-43.77,13.64),(-43.77,4.4),(-49.42,4.4),(-49.42,.63),(-43.73,.63),(-43.73,-14.49),(-48.12,-14.49)],13.11,.16,.044)
plate(cheek,copper,[(-40.08,-13.21),(-33.4,-13.21),(-33.4,-6.93),(-28.15,3.36),(-19.25,3.36),
 (-19.25,6.26),(-31.2,6.26),(-40.08,-5.11)],24.43,.16,.032,axis='Y')
box(cheek,copper,-19.85,20.83,-4.82,2.27,7.31,.16,.046)
for u,v in [(-41,10.77),(-38.75,10.77),(-41,7.92),(-38.75,7.92),(-41.82,2.74),(-41.82,-3.49),(-41.82,-8.64),(-41.82,-12.63)]:
    disk(cheek,brass,u,v,13.26,.59,.143,b=.037,n=24)
    disk(cheek,nickel,u,v,13.33,.29,.094,b=.036,n=24)
for label,u,v in [('DX0',-35.85,4.51),('BC',-46.7,2.7)]:text(cheek,label,u,v,13.22,3.04,1.04,foil)
shield=observed('FlexPlate','左侧折边金属压片','electrical',(-46,-5,48),'05 / 28')
plate(shield,steel,[(-33.05,-25.24),(-28.87,-25.24),(-28.87,9.34),(-25.55,9.34),(-25.55,14.81),
 (-33.05,14.81),(-33.05,.55),(-39.05,.55),(-39.05,-14.73),(-33.05,-14.73)],13.49,.44,.14)
for u,v in [(-30.77,12.91),(-27.79,11.22),(-30.77,-23.63),(-28.99,-20.13)]:screw(shield,u,v,13.73,r=.87)
bundle=observed('LowerHarness','底部四色线束与焊点','electrical',(-28,-35,44),'05 / 07 / 28')
for j,m in enumerate([finish('YellowLead','f7cb3f',.1,.35),finish('BlueLead','254888',.21,.35),jade,foil]):
    d=j*.54
    v=-23.13+j*2.22
    disk(bundle,nickel,-46.48,v,13.43,.73,.48,b=.14,n=28)
    wire(bundle,m,[(-46.48,v,13.73),(-42.9,v+.1,13.84),(-35.87,-21.46+d*2,13.92),(-32.69,-21.57+d*2,14.01),
      (-27.36,-23.69+d,13.92),(-20.14,-27.01+d,14.017),(-11.7,-29.56+d,14.008),(-.4,-29.81+d,14.018),
      (7.41,-29.17+d,13.71),(12.34,-28.65+d*.5,12.85),(11.42,-26.78+d*.48,13.16),(11.42,-23.79+d,.38)],.187)
sidelead=observed('BrushHarness','镜筒行程检测引线','electrical',(-35,2,24),'17 / 20–23')
for j,m in enumerate([foil,blk,jade]):
    wire(sidelead,m,[(-24.96,-8.53+j*1.91,2.71),(-25.22,-8.53+j*1.91,7.8),(-25.35,2.12,9.37+j*.54),
      (-21.84,8.75,11.87+j*.45),(-14.42,14.87,11.83+j*.4),(-9.31,17.34,8.14+j*.46)],.174)
rightflex=observed('FlashWrap','闪灯侧折返软板与圆耳','electrical',(54,-1,44),'05 / 19 / 28')
plate(rightflex,copper,[(32.63,10.92),(39.64,10.92),(39.64,-6.8),(43.1,-6.8),(43.1,-9.92),
 (39.72,-9.92),(39.72,-26.73),(36.76,-26.73),(36.76,-12.08),(33.52,-12.08),(33.52,-7.18),(35.56,-7.18),(35.56,6.18),(32.63,6.18)],12.91,.17,.043)
ring(rightflex,copper,35.57,-11.69,13.1,4.12,2.38,.21)
for k in range(4):
    wire(rightflex,foil,[(33.05,7.2+.56*k,13.03),(36.43+.55*k,7.2+.56*k,13.03),(36.43+.55*k,-6.71,13.03)],.065)
for w in [3.44,-18.46]:
    box(rightflex,copper,44.59,w,12.87,11.06,2.76,.15,.038)
    box(rightflex,copper,50.04,w,9.65,.16,2.76,6.54,.031)
wire(rightflex,jade,[(40.72,16.96,11.97),(37.21,14.22,13.06),(37.06,8.1,13.47),(36.43,-8.98,13.47),
 (41.36,-15.91,13.47),(48.37,-25.1,11.84),(49.52,-24.65,7.13),(47.66,-22.27,5.94)],.182)
# Looking into the lens: upper left, aligned with the optical axis. The
# small belt spindle at lower right (19 / 26) is a separate, supported axis.
fx,fy=-18.77,10.34
lm=observed('LensMotor','镜头组马达','focus',(-35,24,42),'21–23')
lm['basis']='用户镜头组标注图 · 正视左上，轴向安装，内部联接推定'
# Circular can, end bells and clamps share the output shaft axis.
lensRadius=2.19
ring(lm,chrome,fx,fy,3.79,lensRadius,.68,10.64,n=96)
disk(lm,black,fx,fy,-1.83,lensRadius-.055,.57,b=.087,n=96)
ring(lm,steel,fx,fy,9.27,lensRadius,.68,.29,n=96)
lb=internal('LensBearing','镜头组马达前轴承','focus',(-35,19,53))
ring(lb,brass,fx,fy,9.68,1.23,.53,.53)
ls=internal('LensShaft','镜头马达输出轴','focus',(-45,23,60))
focusAxle=node('LensSpindle',ls,(fx,fy,0))
disk(focusAxle,steel,fx,fy,5.11,.51,12.33,b=.056)
box(focusAxle,steel,fx+.35,fy,10.72,.52,.52,1.13,.047)
bracket=observed('Carrier','镜头马达托架','focus',(-42,15,32),'21–23')
for z in [-.54,7.14]:
    ring(bracket,black,fx,fy,z,lensRadius+.36,lensRadius+.025,1.07,n=96)
    box(bracket,black,fx-.73,fy-2.56,z,1.61,.55,1.08,.09)
plate(bracket,black,[(fx-2.42,7.54),(fx-2.42,6.11),(fx-1.73,6.21),(fx+.19,7.54)],3.79,10.63,.09)
lx1,ly1=15.94,-21.24
camGear=internal('Helix','镜筒进给齿环','focus',(0,0,36),'07 / 26 镜筒侧输出位置')
phi=.537
gear(node('FocusRing',camGear,(x,y,0)),x,y,10.39,128,.32,.869,19.38,0,'Z',black)
# Each row gives the heading from the previous shaft, driven teeth and
# the coaxial output at the other height. Phase the next gap to this wheel.
u,v,teeth,level,ratio=x,y,128,10.39,1
posts=train('GearPosts','减速轮系定位轴座',(51,-7,35))
for i,(angle,n,nextN) in enumerate([(phi,16,18),(.65,17,29),(-1.10,27,17),(-1.90,30,16),(-1.83,27,9),(-.63,28,14),(-2.13,20,0)]):
    u+=(teeth+n)*.16*cos(angle)
    v+=(teeth+n)*.16*sin(angle)
    ratio*=-teeth/n
    name=['LensPinion','LensUpper','LensLarge','LensCentre','LensLower','LensReturn','BeltHub'][i]
    group=train(name,['长轴输出齿轮','上桥过渡齿轮','大径双联齿轮','中央双联齿轮','下桥减速齿轮','回转过渡齿轮','从动带轮齿芯'][i],(36+(i%3)*14,22-i*8,56+i*5))
    g=node('FocusPinion' if not i else 'Reducer'+str(i),group,(u,v,0))
    g['driveRatio']=ratio
    phase=(.5+(n+teeth)*angle/tau+n/2)%1
    gear(g,u,v,level,n,.32,.83,.62,phase,'Z',blk)
    disk(posts,steel,u,v,10.99,.531,3.73,b=.045,n=28)
    if nextN:
        level=[11.46,12.46,11.46,12.46,11.46,10.46][i]
        gear(g,u,v,level,nextN,.32,.83,.62,0,'Z',black)
        ring(g,blk,u,v,11.42,.71 if i==0 else 1.06,.62,1.72)
        if i==0:
            ring(g,black,u,v,12.58,.674,.59,.69)
            ring(g,brass,u,v,12.98,.829,.61,.179)
        teeth=nextN
    else:
        ring(g,ivory,u,v,12.35,2.97,.57,.87)
        ring(g,steel,u,v,12.84,.87,.56,.11)
        ring(g,black,u,v,11.4,.662,.581,1.29)
# Open belt with two external tangent runs and unequal wrap angles.
pulley=train('MotorPulley','镜筒小带轮与独立支轴',(37,-37,80))
disk(pulley,steel,lx1,ly1,11.12,.522,3.53,b=.047)
ring(pulley,brass,lx1,ly1,10.63,1.29,.55,1.51)
p=node('PulleySpindle',pulley,(lx1,ly1,0))
p['driveRatio']=ratio*3.22/1.51
ring(p,ivory,lx1,ly1,12.35,1.26,.55,.99)
belt=train('LensBelt','红色镜筒传动带',(51,-32,95))
a=atan2(v-ly1,u-lx1)
b=pi/2+asin(1.71/sqrt((u-lx1)**2+(v-ly1)**2))
loop=arc(u,v,3.22,a-b,a+b,46)+arc(lx1,ly1,1.51,a+b,a+tau-b,26)
wire(belt,red,[(j,k,12.35) for j,k in loop+[loop[0]]],.224)
guard=observed('GearCover','镜筒齿轮箱面盖','housing',(19,3,91),'05 / 07 / 27')
outline=arc(x,y,22.63,-pi/2,-3*pi/2,82)+[(6.62,14.32),(9.74,12.07),(17.61,12.07),(18.41,13.44),(26,13.44),(26,11.21),(30.65,11.21),(31.38,6.31),(34.13,4.24),(34.13,-6.99),(31.05,-10.78),(31.05,-15.79),(33.46,-18.4),(33.46,-25.88),(19.03,-25.88),(14.71,-27.42)]
mounts=[(-22.03,3.24),(-14.28,-24.65),(4.72,13.18),(17.69,1.23),(29.06,7.55),(11.07,-24.99),(31.42,-22.88)]
plate(guard,black,[(u,max(-27.21,v)) for u,v in outline],13.59,.386,.042,[circle(x,y,19.84,144)]+[circle(u,v,.72,36) for u,v in mounts])
for u,v in mounts:
    ring(guard,blk,u,v,13.833,.978,.713,.21)
    screw(guard,u,v,13.94,r=.85)
plate(guard,blk,rect(22.83,-6.16,3.79,18.4,1.64),13.808,.07,.025)
felt=observed('DustSeal','镜筒环形防尘毡','housing',(-5,12,105),'05 / 06')
ring(felt,rubber,x,y,14.10,20.35,19.84,.166,n=136)
# Side limit bridge, three lead wires and the sliding contact in 20–23.
limit=observed('LimitTrack','伸缩位置检测滑轨','electrical',(-36,1,39),'20–23')
plate(limit,blk,rect(-7.27,-6.55,11.41,6.82,.63),-24.39,.56,.09,axis='X')
for i in range(3):box(limit,brass,-24.73,-8.52+i*1.91,7.5,.13,.69,9.91,.05)
shoe=observed('LimitBrush','镜筒位置滑触片','focus',(-32,-8,49),'20–23')
slider=node('FocusBrush',shoe)
box(slider,nickel,-24.94,-6.58,12.04,.21,5.09,.87,.067)
for i in range(3):box(slider,brass,-24.83,-8.52+i*1.91,11.52,.16,.43,1.22,.054)
# The helical guide bears against the barrier lever inside the barrel.
guideRing=internal('HelixGuide','保护盖螺旋导向面','focus',(0,-16,44),'维修视频说明')
for a in [0,pi]:
    rows=[]
    for j in range(57):
        t=a+j*2.19/56
        rows.append([(x+r*cos(t),y+r*sin(t),6.48+j*8.55/56+d) for r,d in [(17.09,0),(17.325,0),(17.325,.49),(17.09,.49)]])
    sweep(guideRing,brass,rows)
link=internal('Linkage','保护盖拨杆','focus',(-23,-16,48),'维修视频说明')
plate(link,steel,[(9.24,-2.35),(9.33,-1.45),(10.98,-1.45),(11.71,-1.64),(11.99,-2.16),(11.71,-2.71),(9.64,-2.71)],30.28,.31,.041,[circle(10.51,-2.13,.32)])
# Pick up the guide inside the moving inner tube along its outer radius.
box(link,steel,11.73,-2.12,22.51,.37,.69,15.38,.099)
linkPivot=internal('LeverPivot','拨杆转轴','focus',(-34,-16,54))
disk(linkPivot,brass,10.51,-2.13,30.13,.29,.69,b=.047)

# Reported by Kyocera (Submin press-release archive §§1, 3, 4).
# Keep the opening, closing and diaphragm assemblies at separate axial levels.
def shutterPart(name,title,z,source):
    g=optic(name,title,z)
    g['system']='shutter'
    g['basis']=source
    return g
closing=shutterPart('ClosingLeaf','镜间快门 · 闭合组（叶形推定）',86.9,'京瓷发布资料')
for i in range(3):
    g=node('ClosingPetal'+str(i),closing)
    a=i*tau/3+pi/3
    shape=arc(x,y,7.61,a-.04,a+tau/3+.04,32)+[(x,y)]
    plate(g,blades[(i+1)%3],shape,19.89+i*.082,.069,.018)
    g.location=xyz((7.46*cos(a+pi/3),7.46*sin(a+pi/3),0))
for i in range(5):
    a=i*tau/5
    g=shutterPart('Diaphragm'+str(i),'光圈叶片 %d（轮廓推定）'%(i+1),88.45+.59*i,'京瓷发布资料 · 五片光圈')
    leaf=node('Vane'+str(i),g)
    edge=[(1.27-.037*t*t,t) for j in range(25) for t in [-6.1+12.2*j/24]]
    edge+=arc(0,0,8.54,.806,-.806,24)
    plate(leaf,black,[(x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a)) for u,v in edge],20.179+i*.078,.062,.013)
    leaf.location=xyz((5.87*cos(a),5.87*sin(a),0))
for name,title,station,z in [('OpenCam','开启组拨盘',81.2,19.219),('CloseCam','闭合组拨盘',87.71,20.11),('IrisRing','光圈调节环',91.75,20.573)]:
    g=shutterPart(name,title+'（推定）',station,'双组快门空间推定')
    holes=[arc(x,y,14.71,a,a+.27,9)+arc(x,y,14.19,a+.27,a,9) for a in ([j*tau/5 for j in range(5)] if name=='IrisRing' else [0,tau/3,2*tau/3])]
    plate(g,dark,circle(x,y,15.1,88),z,.124,.018,[circle(x,y,13.91,88)]+holes)
separator=shutterPart('ShutterSeparator','快门隔光片（推定）',85.63,'双组快门空间推定')
ring(separator,blk,x,y,19.821,15.06,7.67,.039)
terminator=shutterPart('LeafTerminal','快门排线端子（推定）',80.2,'快门排线维修记录')
ring(terminator,copper,x,y,18.361,15.06,10.46,.18,n=96)
for a in [.27,1.02,1.55,2.49,3.32,3.93,4.64,5.46]:
    disk(terminator,brass,x+13.78*cos(a),y+13.78*sin(a),18.219,.58,.15,b=.036,n=24)
for r in [11.19,11.63,12.11]:
    plate(terminator,foil,arc(x,y,r,-1.11,3.51,64)+arc(x,y,r+.14,3.51,-1.11,64),18.254,.059,.015)
act=shutterPart('Actuator','快门电磁驱动占位（推定）',92.55,'双组快门空间推定')
for a in [0,pi]:
    disk(act,dark,x+12.8*cos(a),y,21.45,1.67,.34,b=.041)
    for j in range(5):
        ring(act,foil,x+12.8*cos(a),y,21.72+j*.131,1.57,.84,.125,n=32)
    disk(act,steel,x+12.8*cos(a),y,21.95,.81,.81,b=.087)

# External passive five-zone AF and two-segment silicon photodiode meter.
# Split the two optical paths instead of leaving a solid block behind the windows.
def sensePart(name,title,offset,source='测距及取景窗位置'):
    return internal(name,title,'sensors',offset,source)
afboard=sensePart('AFBoard','被动测距基板',(-43,32,8))
plate(afboard,mask,rect(-20.55,24.1,14.24,6.4,.47),5.59,.49,.06)
detector=sensePart('AFSensor','被动测距传感器',(-57,35,14),'五区被动测距规格')
plate(detector,black,rect(-20.55,24.1,10.32,2.93,.38),6.07,.47,.082)
for u in [-23.2,-17.8]:
    plate(detector,prism,rect(u,24.1,4.05,1.58,.24),6.4,.18,.034)
    for i in range(5):box(detector,cond,u+(i-2)*.75,24.1,6.52,.67,.83,.06,.028)
for i,u in enumerate([-23.2,-17.8]):
    g=sensePart('AFStop'+str(i),['测距左视场光阑','测距右视场光阑'][i],(-61+i*17,27,33))
    plate(g,blk,rect(u,24.1,5.16,4.65,.32),9.59,.28,.057,[rect(u,24.1,3.28,1.54,.68)])
afstrip=sensePart('AFRibbon','测距板折返排线',(-39,18,17))
plate(afstrip,copper,[(-16.01,-5.44),(-13.44,-5.44),(-13.44,2.52),(-16.01,2.52)],23.55,.14,.04,axis='Y')
for i in range(4):box(afstrip,foil,-15.63+.59*i,23.64,1.45,.13,.04,7.89,.013)
spd=sensePart('SPDSensor','双区硅光电测光元件',(40,10,36),'双区外测光规格')
disk(spd,black,15.72,14,10.49,1.68,.58,b=.1)
for a in [0,pi]:
    plate(spd,blue,arc(15.72,14,1.29,a+.06,a+pi-.06,22),10.83,.14,.024)
mp=sensePart('MeterPCB','测光与自拍灯基板',(51,0,26))
plate(mp,mask,rect(19.69,15.49,11.87,5.41,.41),9.92,.54,.084)
mpflex=sensePart('MeterFlex','测光信号软板',(18,2,28))
plate(mpflex,copper,[(13.95,-9.9),(16.22,-9.9),(16.22,-8.73),(14.54,-7.53),(5.8,-7.53),
 (5.8,-5.06),(4.54,-5.06),(4.54,-8.97),(13.95,-8.97)],18.021,.14,.032,axis='Y')
timer=sensePart('TimerLED','自拍发光管',(54,11,32))
disk(timer,red,23.63,16.7,10.48,.81,.63,b=.11)
assist=sensePart('AssistEmitter','辅助照明发光芯片',(-48,6,34))
plate(assist,mask,rect(-20.65,15.63,6.2,5.98,.74),9.21,.39,.071)
disk(assist,nickel,-20.65,15.63,10.06,2.15,1.31,b=.19)
box(assist,foil,-20.65,15.63,10.8,1.92,1.61,.19,.095)
lightlead=sensePart('AssistLead','辅助照明引带',(-34,6,24))
plate(lightlead,copper,[(-21.3,17.38),(-20,17.38),(-20,19.18),(-14.96,19.18),(-14.96,20.49),(-21.3,20.49)],8.88,.14,.052)
box(lightlead,copper,-15.64,19.85,3.1,1.36,.14,11.55,.047)
# Bright frame, finder indications and reverse Galilean eyepiece.
frame=sensePart('FinderFrame','取景亮框板',(0,44,37),'说明书取景器图')
plate(frame,clear,rect(-3.05,24.51,12.66,9.76,.48),10.36,.68,.081)
for w,h in [(10.44,7.84),(2.48,1.69)]:
    plate(frame,ivory,rect(-3.05,24.51,w,h,.17),10.745,.082,.018,[rect(-3.05,24.51,w-.26,h-.26,.081)])
frameCarrier=sensePart('FrameCarrier','采光窗遮光座',(-8,27,19))
plate(frameCarrier,blk,rect(-3.05,24.51,13.5,10.83,.63),11.74,2.77,.18,[rect(-3.05,24.51,12.24,9.44,.44)])
for i,u in enumerate([-3.05,13.62]):
    reflector=sensePart(['ReturnPrism','Combiner'][i],['亮框折转镜','取景合光镜'][i],(-6+24*i,33,6))
    plate(reflector,prism if i else steel,[(u-5.61,4.72),(u+5.51,-6.4),(u+5.97,-5.94),(u-5.15,5.18)],24.35,8.88,.065,axis='Y')
vfstop=sensePart('FinderStop','目镜视场光阑',(20,32,-32))
plate(vfstop,blk,rect(13.74,24.48,13.86,9.32,.42),-8.46,.4,.073,[rect(13.74,24.48,8.04,5.74,.52)])
ocular=sensePart('FinderOcular','取景目镜镜片',(16,29,-48))
lathe(ocular,clear,13.78,24.48,-11.53,[(0,-1.16),(2.07,-.96),(4.51,-.34),(4.51,.44),(2.38,.77),(0,.86)],56)
eyeRing=sensePart('OcularSeat','取景目镜压圈',(22,43,-46))
ring(eyeRing,black,13.78,24.48,-12.77,4.61,4.17,.7)
ind=sensePart('FinderReadout','取景状态显示条',(5,39,-37),'说明书取景器图')
plate(ind,mask,rect(13.74,19.04,12.61,1.36,.18),-9.5,.41,.068)
for j in range(5):box(ind,j==0 and red or jade,9.62+2.06*j,19.05,-9.87,1.32,.71,.34,.093)
flex=sensePart('FinderFlex','取景状态显示软板',(1,21,-24))
plate(flex,copper,[(2.3,3.34),(4.65,3.34),(4.65,7.11),(8.32,7.11),(8.32,9.36),(2.3,9.36)],19.14,.16,.043,axis='Y')

# Electronics study. The two IC envelopes correspond to programmable camera
# control and motor switching. No part numbers, pin counts or PCB netlist are known.
def electric(name,title,offset):
    return internal(name,title,'electrical',offset,'外部控制端点和机内余量')
# Two large black packages and a smaller device on the right of the lock.
# Grouped bright contact bands, since a pin count and legends are illegible.
def package(g,u,v,w,h):
    plate(g,blk,rect(u,v,w,h,.34),17.45,.76,.105,axis='Y')
    plate(g,black,rect(u,v,w-.42,h-.42,.19),17.86,.075,.019,axis='Y')
    disk(g,dark,u-.34*w,17.918,-v+.31*h,.19,.042,'Y',n=18)
    for s in [-1,1]:
        box(g,nickel,u,17.089,-v+s*h/2,w-.63,.153,.88,.05)
        for frac in [-.32,-.13,.13,.32]:
            box(g,blk,u+w*frac,17.173,-v+s*h/2,.075,.017,.83)
logic=observed('ControlIC','主板右后方宽封装 IC','electrical',(-9,54,16),'18 / 29')
package(logic,9.66,3.59,9.43,5.49)
driver=observed('DriverIC','主板右前方方形 IC','electrical',(19,47,20),'18 / 29')
package(driver,8.17,-2.69,5.47,4.26)
aux=observed('BoardAux','主板右缘小型封装','electrical',(36,43,18),'18 / 29')
package(aux,13.47,-2.79,2.84,3.89)
for name,title,u,v,w,h,dx,dy in [
 ('ReleaseConnector','取景与顶控软板长插座',-7.76,7.29,21.92,3.06,-21,52),
 ('DXConnector','左肩软板焊接区',-19.31,4.86,2.94,3.08,-51,24),
 ('PanelConnector','右侧柔性线路插接条',16.19,1.41,1.46,11.61,31,33),
 ('ShutterConnector','镜间快门排线锁座',-5.06,2.15,12.23,3.63,-11,34)]:
    g=observed(name,title,'electrical',(dx,dy,17),'17 / 18 / 29 / 30')
    plate(g,nickel,rect(u,v,w+.27,h+.21,.19),17.093,.19,.055,axis='Y')
    if name=='DXConnector':
        plate(g,copper,rect(u,v,w,h,.23),17.25,.13,.033,axis='Y')
    elif name=='PanelConnector':
        box(g,ivory,u,17.54,-v,w,.78,h,.13)
        box(g,brass,u-.29,17.94,-v,.58,.12,h-.6,.033)
    else:
        box(g,ivory,u,17.64,-v-.52,w,.91,h-1.04,.12)
        for sign in [-1,1]:box(g,ivory,u+sign*(w/2-.57),17.73,-v,.98,1.09,h,.12)
        box(g,nickel,u,17.51,-v+h/2-.41,w-1.91,.61,.61,.055)
        box(g,brass,u,17.91,-v+h/2-.44,w-2.15,.18,.64,.045)
# Small components beside both legs of the U, visible in 18 and 29.
for u,v in [(-14.39,-5.29),(-13.04,.64),(2.81,-5.76),(4.11,-2.79),(3.93,1.45)]:
    for j in [-1,0,1]:
        box(pcb,nickel,u,17.063,-v+j*.88,1.45,.174,.53,.06)
        box(pcb,blk,u,17.21,-v+j*.88,.85,.4,.59,.07)
for u,v,d in [(4.42,-4.83,5.37),(5.11,6.95,2.46),(-13.43,-7.81,5.18),(2.34,-8.17,3.64)]:
    for j in range(3):
        wire(pcb,brass,[(u-.13*j,17.005,-v),(u-.13*j,17.005,-v-d/2),(u-.83-.13*j,17.005,-v-d/2-.71),(u-.83-.13*j,17.005,-v-d)],.032)
# Selector, release, lock and power dial under the four corresponding apertures.
encoder=electric('Encoder','电源及光圈编码板',(-64,22,-10))
ring(encoder,mask,ax,25.77,az,8.07,2.63,.36,'Y')
for i in range(8):
    a=pi/2+(i-1)*radians(26)
    plate(encoder,brass,arc(ax,-az,7.31,a-.15,a+.15,8)+arc(ax,-az,5.19,a+.15,a-.15,8),26.003,.088,.031,axis='Y')
ring(encoder,nickel,ax,26.007,az,4.67,4.15,.083,'Y')
brush=electric('DialBrush','光圈拨盘滑触簧',(-81,33,-11))
wiper=node('Wiper',brush,(ax,0,az))
plate(wiper,nickel,rect(ax,1.04,1.14,5.92,.38),26.11,.124,.04,axis='Y')
disk(wiper,brass,ax,26.17,.68,.38,.29,'Y',.066)
shaftDial=electric('DialHub','拨盘轴套',(-82,24,2))
ring(shaftDial,steel,ax,26.89,az,2.59,1.91,2.64,'Y')
dialFlex=electric('EncoderFlex','光圈拨盘信号带',(-48,21,-26))
plate(dialFlex,copper,[(-35.54,4.07),(-28.71,4.07),(-25.06,1.44),(-14.74,1.44),(-14.74,4.66),
 (-24.13,4.66),(-27.81,7.43),(-35.54,7.43)],25.66,.15,.04,axis='Y')
box(dialFlex,copper,-15.27,24,-3.71,1.06,3.31,.16,.036)
wheel=electric('ModeEncoder','模式轮编码盘',(-29,51,-22))
ring(wheel,mask,-20.2,25.67,-10.67,3.42,.88,.54,'Y')
ring(wheel,brass,-20.2,26,-10.67,3.23,2.72,.09,'Y')
wheelshaft=electric('ModeAxle','模式轮旋转轴',(-28,63,-28))
disk(wheelshaft,steel,-20.2,27.02,-10.67,.81,3.48,'Y',.097)
modeTail=electric('ModeTail','模式轮信号带',(-27,21,-38))
plate(modeTail,copper,[(-21.27,7.24),(-19.26,7.24),(-19.26,5.17),(-15.8,5.17),(-15.8,3.6),(-21.27,3.6)],25.63,.135,.04,axis='Y')
afKey=electric('LockContact','AFL 锁定触点',(-55,51,-21))
disk(afKey,mask,-28.95,28.54,-8.76,2.63,.48,'Y',.13)
ring(afKey,brass,-28.95,28.83,-8.76,2.03,1.48,.118,'Y')
disk(afKey,nickel,-28.95,29.37,-8.76,1.67,1.03,'Y',.34)
afTail=electric('AFLTail','对焦锁定引带',(-40,34,-37))
plate(afTail,copper,[(7.43,25.77),(9.53,25.77),(9.53,28.31),(9.37,28.31),(9.37,25.91),(7.43,25.91)],-28.95,2.17,.036,axis='X')
releaseSpring=electric('ReleaseSpring','快门按钮回位簧',(-21,61,11))
wire(releaseSpring,nickel,[(-28.7+2.87*cos(i*pi/12),28.66+i*.012,6.38+2.87*sin(i*pi/12)) for i in range(102)],.096)
half=electric('HalfPress','半按对焦接触簧',(-36,53,14))
plate(half,nickel,[(-32.74,-7.1),(-31.69,-7.1),(-30.25,-6.85),(-30.25,-5.86),(-32.74,-5.74)],29.46,.11,.035,axis='Y')
box(half,brass,-32.53,28.96,6.37,.39,1.01,1.27,.054)
returncontact=electric('BatterySpring','CR2 负极弹簧',(58,42,-14))
wire(returncontact,nickel,[(51.1+i*.004,cy+2.76*cos(i*pi/12),cz+2.76*sin(i*pi/12)) for i in range(100)],.094)
basewire=electric('BaseFlex','底部端子回传软板',(-12,-21,-38))
# Turn up inside the front of the rail pillar, clear of the exposed gate.
plate(basewire,copper,[(13.4,5.34),(19.69,5.34),(20.23,4.24),(20.91,4.24),(20.91,5.52),(19.76,6.23),(13.4,6.23)],-29.68,.14,.04,axis='Y')
box(basewire,copper,20.88,-26.76,-4.87,.16,5.86,1.27,.04)
box(basewire,copper,19.64,-23.85,-4.87,2.49,.15,1.27,.043)
box(basewire,copper,18.35,-3.85,-4.87,.17,40.14,1.27,.041)
plate(basewire,copper,[(2.02,2.75),(3.75,2.75),(3.75,1.97),(17.68,1.97),
 (17.68,5.51),(18.45,5.51),(18.45,.55),(2.02,.55)],16.19,.17,.04,axis='Y')
rewindSwitch=electric('RewindSwitch','中途回卷开关',(49,-63,-4))
disk(rewindSwitch,mask,41,-29.66,-7.43,1.82,.38,'Y',.07)
disk(rewindSwitch,nickel,41,-30.05,-7.43,1.24,.4,'Y',.15)
rewindFlex=electric('RewindFlex','回卷开关排线',(36,-49,-14))
plate(rewindFlex,copper,rect(27.55,6.51,27.04,1.73,.46),-29.67,.13,.037,axis='Y')
# Right shoulder directly behind the xenon tube; storage occupies the
# slender unused volume between the take-up well and the side plate.
flashboard=electric('FlashPCB','闪光驱动基板',(60,21,19))
plate(flashboard,mask,rect(37.03,21.38,18.36,8.45,.64),9.46,.46,.083)
trigger=electric('TriggerTransformer','氙气管触发变压器',(70,26,14))
box(trigger,blk,39.67,21.14,7.86,5.38,5.61,2.56,.36)
for j in range(11):disk(trigger,copper,39.67,19.81+.26*j,7.94,1.82,.239,'Y',.06,24)
flashcontrol=electric('FlashSwitch','闪光开关管封装占位',(62,35,17))
plate(flashcontrol,black,rect(31.73,21.31,4.71,4.79,.31),8.46,1.36,.12)
for u in [30.1,31.73,33.36]:box(flashcontrol,nickel,u,18.36,8.97,.53,1.39,.19,.047)
storage=electric('Capacitor','闪光储能电容',(70,-6,13))
disk(storage,steel,47.66,-5.14,5.94,3.06,34.09,'Y',.34,56)
for v in [-21.89,11.55]:ring(storage,steel,47.66,v,5.94,3.11,2.68,.49,'Y')
disk(storage,steel,47.66,11.98,5.94,2.31,.17,'Y')
powerpair=electric('FlashLeads','储能电容引线',(66,4,27))
for s in [-1,1]:
    wire(powerpair,red if s>0 else blk,[(47.66+s*1.21,11.96,5.94),(47.66+s*1.21,14.83,6.83),(45.17+s*.72,16.45,7.9),(45.17+s*.72,18.83,9.29)],.157)
    disk(flashboard,nickel,45.17+s*.72,18.83,9.17,.49,.23,b=.07)
sync=electric('FlashSync','闪光同步与充电引带',(32,52,16))
box(sync,copper,31.52,27.34,9.18,3.13,4.03,.163,.047)
box(sync,copper,31.52,29.19,8.46,3.13,.15,1.58,.041)
for i,u in enumerate([28.76,45.3]):
    terminal=electric('XenonContact'+str(i),['氙气管左电极座','氙气管右电极座'][i],(35+i*36,27,40))
    ring(terminal,nickel,u,21.38,12.89,1.97,1.74,.57,'X')
    box(terminal,nickel,u,21.38,10.47,.48,1.64,1.76,.077)

# Wires on the loose lens motor fold over the can and back to the upper flex.
focusLead=observed('LensMotorTail','镜头马达引线与焊片','focus',(-38,28,23),'21–23')
for j,m in enumerate([M['YellowLead'],jade]):
    t=2*j-1
    wire(focusLead,m,[(fx+t*1.53,fy,-2.3),(fx+t*1.53,fy+.94,-2.71),
        (fx+t*2.43,fy+1.34,-2.67),(fx+t*2.49,fy+1.58,-1.82),
        (fx+t*2.49,fy+1.58,8.14),(fx+t*2.36,fy+1.87,8.35),
        (fx+t*1.09,fy+2.39,8.42),(fx+t*1.09,fy+2.39,8.72)],.142)
    disk(focusLead,nickel,fx+t*1.53,fy,-2.14,.34,.46,b=.064)
    disk(focusLead,brass,fx+t*1.09,fy+2.39,8.79,.43,.19,b=.055)
box(focusLead,copper,fx,fy+2.39,8.91,4.35,.98,.18,.06)
box(focusLead,copper,fx,fy+2.8,7.03,4.35,.14,3.69,.048)
lcdDriver=electric('DisplayDriver','液晶驱动封装占位',(35,41,30))
plate(lcdDriver,black,rect(36.45,-8.42,13.71,2.16,.23),28.87,.58,.067,axis='Y')
for s in [-1,1]:box(lcdDriver,nickel,36.45,29.16,8.43+s*1.04,13.1,.17,.48,.022)
# Ends of the LCD elastomer strip seen through the clear window.
lcdframe=electric('DisplayClip','液晶压框',(38,54,6))
plate(lcdframe,steel,rect(36.55,-6.2,23.49,8.56,.48),29.6,.21,.038,[rect(36.55,-6.2,22.83,7.96,.24)],'Y')

# User photo 1, viewed from below, +Z at top. The tripod socket, rewind
# fork and orange film mark register the image. Only the visible layer is
# constrained. Pitch, relative speed and hidden couplings are illustrative.
baseDrive=part('GearBed','底部轮系承板与轴座',3,-62,4)
motor=part('DriveMotor','底部传动马达',19,-60,25)
winding=part('MotorFlex','底部传动马达引线与触点',32,-46,22)
bridgePlate=part('Transport','过片轮系压桥',56,-60,2)
rewindTrain=part('RewindTrain','回卷大轮、过桥轮与中央轮',-36,-84,5)
windTrain=part('WindingTrain','过片小齿轮组与摆臂',34,-81,-2)
for g in [baseDrive,rewindTrain,windTrain,motor,winding,bridgePlate]:
    g['system']='bottom'
    g['basis']='用户拆机图 1 · 轮位可见，齿数、联动与遮挡处走线推定'
alloy=finish('GearAlloy','adaeaa',.7,.42)
bodyEdge=[(-48.57,-8.86),(-47.88,-12.64),(-7.81,-12.64),(-7.81,-9.86),(1.71,-9.86),(1.71,-12.64),(36.73,-12.64),(39.12,-8.57),(39.12,-4.32),
 (46.85,-3.48),(48.65,1.37),(48.65,10.43),(40.57,11.51),(16.23,11.51),(15.1,11.43),(-5.18,11.43),(-5.18,10.81),(-14.61,10.81),(-14.61,11.52),(-46.98,11.52),(-48.57,9.42)]
holes=[(-45.63,-9.16),(-47.29,7.67),(-26.25,9.26),(-8.07,3.76),(-7.07,7.2),(-1.31,-8.18),
       (7.73,-9.64),(22.52,-6.71),(37.35,-5.18),(40.44,8.74)]
plate(baseDrive,dark,bodyEdge,-27.36,.35,.046,[circle(-19.1,6,5),circle(-36,1.06,4.56),
 motorPocket,rect(20.88,4.87,.41,1.53,.13)]+[circle(u,v,.74,24) for u,v in holes],'Y')
for u,v in holes:
    ring(baseDrive,steel,u,-28.07,-v,1.31,.77,1.09,'Y',32)
    disk(baseDrive,blk,u,-27.28,-v,.72,.13,'Y',.03,24)
# The retaining bridge follows the arc of the upper clutch wheel.
plate(bridgePlate,steel,[(21.04,-8.95),(35.68,-8.95),(39.63,-5.43),(40.86,-1.39),(40.86,4.62),
 (39.91,6.43),(39.82,2.76),(38.91,.88),(37.05,-.03)]+arc(31.5,-1.19,5.48,.207,-2.66,32)+[(21.04,-3.79)],
 -28.29,.48,.052,[circle(22.52,-6.71,1.38),circle(37.35,-5.18,1.38)],'Y')
for u,v in [(22.52,-6.71),(37.35,-5.18)]:screw(bridgePlate,u,-28.68,-v,'Y',-1,1.49)
ring(baseDrive,alloy,-19.1,-28.23,-6,5.025,4.91,1.34,'Y')
# Each wheel has a local spindle. Index the next tooth against the previous
# gap, and derive its centre and speed from the same pitch diameter.
def filmWheel(parent,name,u,v,n,phase,speed,m,ri=.68,windows=()):
    wheel=node(name,parent,(u,0,-v))
    wheel['filmRatio']=speed
    gear(wheel,u,v,-28.17,n,.49,.99,ri,phase,material=m,windows=windows)
    if ri<1:
        disk(parent,steel,u,-28.30,-v,.59,1.524,'Y',.046,32)
        ring(wheel,m,u,-28.78,-v,min(n*.134,1.28),ri,.23,'Y',32)
        disk(parent,chrome,u,-29.04,-v,.4,.15,'Y',.042,24)
    return wheel

u,v,phase=-36,1.06,0
for i,(n,row) in enumerate([(40,1.06),(26,-5.69),(24,-5.4),(34,.6)]):
    if i:
        du=sqrt(((last+n)*.245)**2-(row-v)**2)
        phase=(.5+(n+last)*atan2(row-v,du)/tau+n/2-phase)%1
        u,v=u+du,row
    last=n
    windows=[]
    if i<3:
        for j in range(6 if not i else 4):
            a=j*tau/(6 if not i else 4)+(.13 if not i else .38)
            r,w,h=(7.36,1.94,3.16) if not i else (3.81,1.23,1.83)
            windows.append([(u+a0*cos(a)-b*sin(a),v+a0*sin(a)+b*cos(a)) for a0,b in rect(r,0,w,h,.13,3)])
    g=filmWheel(rewindTrain,'RewindGear'+str(i),u,v,n,phase,(-1)**i*40/n,alloy,4.02 if not i else .68,windows)
    for loop in windows:plate(g,steel,loop,-28.26,.52,.034,axis='Y')
    if not i:
        ring(g,steel,u,-28.79,-v,4.53,3.99,.29,'Y')
        wire(g,chrome,[(u+1.99*cos(t),-28.72-.035*t,-v+1.99*sin(t)) for t in [k*tau/28 for k in range(141)]],.104)
    if i==3:
        for j in range(3):
            a=j*tau/3+.31
            q,r=u+4.74*cos(a),v+4.74*sin(a)
            ring(g,steel,q,-28.81,-r,1.21,.69,.32,'Y',32)
            disk(g,chrome,q,-28.85,-r,.51,.49,'Y',.08,24)
# The three pinions below the canister continue from the centre wheel.
for i,angle in enumerate([.803,.028,0]):
    n=9
    phase=(.5+(n+last)*angle/tau+n/2-phase)%1
    u,v=u+(last+n)*.245*cos(angle),v+(last+n)*.245*sin(angle)
    filmWheel(windTrain,'FeedGear'+str(i),u,v,n,phase,(-1)**i*40/n,steel)
    last=n
# Continue from the top clutch to the rocker and the end pinion. Resolve
# both centres and angular phase before placing the retaining arm.
u,v=31.5,-1.19
heading=pi-.65
for j,(n,q,a,m) in enumerate([(19,10,.74,steel),(14,11,.903,dark)]):
    if j:
        u,v=u+33*.245*cos(heading),v+33*.245*sin(heading)
    phase=(.5+33*heading/tau+7)%1 if j else 0
    filmWheel(windTrain,'ClutchGear'+str(j),u,v,n,phase,(-1)**(j+1)*40/n,m)
    t,w=u+(n+q)*.245*cos(a),v+(n+q)*.245*sin(a)
    endPhase=(.5+(n+q)*a/tau+q/2-phase)%1
    filmWheel(windTrain,'NylonGear'+str(j),t,w,q,endPhase,(-1)**j*40/q,ivory)
    if j:
        arm=arc(u,v,1.49,a+pi/2,a+1.5*pi,20)+arc(t,w,1.49,a-pi/2,a+pi/2,20)
        plate(windTrain,alloy,arm,-29.18,.29,.043,[circle(u,v,.72),circle(t,w,.72)],'Y')
        for cx,cv,mat in [(u,v,steel),(t,w,brass)]:disk(windTrain,mat,cx,-29.43,-cv,.87,.22,'Y',.07)
    else:
        angle=1.82
        filmWheel(windTrain,'EndPinion',t+4.9*cos(angle),w+4.9*sin(angle),10,(.5+20*angle/tau+5-endPhase)%1,-4,steel)

# Arrow in the annotated underside photograph: round motor can along Z.
# The output end is inferred from the adjacent train. No hidden worm assumed.
motor['basis']='用户底部箭头图 · 传动马达，端盖及输出轴细节推定'
cx,cy0=16.75,-26.98
driveRadius=2.88
ring(motor,alloy,cx,cy0,1.92,driveRadius,.64,11.7,n=96)
for z,mat in [(-4.29,black),(8.13,steel)]:
    ring(motor,mat,cx,cy0,z,driveRadius-.065,.61,.7,n=96)
    ring(motor,brass,cx,cy0,z,1.13,.55,1.19)
axle=node('MotorSpindle',motor,(cx,cy0,0))
disk(axle,chrome,cx,cy0,-.37,.51,18.37,b=.061)
box(axle,steel,cx+.43,cy0,-7.42,.34,.49,3.8,.05)
for z in [7.42,-3.52]:
    ring(motor,steel,cx,cy0,z,driveRadius+.074,driveRadius+.008,.21,n=96)
    # Cradle opens toward the bottom cover. Only the stationary half remains
    # on the bearing plate when the motor is lifted from its seat.
    plate(baseDrive,blk,arc(cx,cy0,3.24,0,pi,48)+arc(cx,cy0,2.98,pi,0,48),z,.96,.045)
plate(baseDrive,blk,arc(cx,cy0,3.2,.11,pi-.11,48)+arc(cx,cy0,3.06,pi-.11,.11,48),1.95,13.3,.028)
for j,m in enumerate([M['YellowLead'],blk]):
    d=j*.49
    tx=17.46+j*1.29
    box(motor,nickel,tx,-28.26,-4.79,.49,.81,.54,.07)
    disk(winding,chrome,tx,-28.76,-5.01,.33,.54,'Y',.055)
    wire(winding,m,[(44.5,-28.17,4.51),(42.31,-28.61,10.38+d),(37.26,-28.64,10.38+d),
      (13.16-d,-28.64,10.38+d),(12.44-d,-29.16,9.43+d),(12.44-d,-29.16,-3.59-d),
      (13.53-d,-28.91,-5.04-d),(tx,-28.91,-5.04-d),(tx,-28.76,-5.01)],.178)
    wire(baseDrive,m,[(-15.29,-28.83,.28+d),(-12.43,-28.94,-1.96+d),(-6.46+d,-28.94,-8.84+d),(-3.55+d,-28.94,-10.57)],.196)
    disk(baseDrive,nickel,-3.55+d,-28.93,-10.57,.48,.59,'Y',.12)
# Folded end tab and round contact on the right side of the tray.
plate(baseDrive,copper,[(42.97,-4.76),(46.28,-4.76),(46.28,1.01),(48.35,2.17),(48.35,10.11),
 (42.97,10.11)],-28.46,.17,.044,axis='Y')
disk(baseDrive,brass,45.64,-28.61,-6.61,2.02,.16,'Y',.041)
for i in range(-3,4):box(baseDrive,foil,45.64,-28.73,-6.61+.44*i,2*sqrt(3.61-(i*.44)**2),.08,.18,.026)
box(baseDrive,copper,44.64,-28.01,4.59,3.28,1.05,.16,.04)

# Only service assemblies separate. Child pivots keep the same millimetre datum.
assemblies=[
 ('FilmGate','片门与上下导片轨','GuideRails'),
 ('NameRing','Sonnar T* 铭圈与滤镜卡口','Baffles'),
 ('HingePin','铰链、侧包边与底角','HingeTrim CornerCap'),
 ('BatteryCradle','CR2 电池仓与触点','BatterySpring'),
 ('RewindKey','中途回卷键与开关','RewindSwitch RewindFlex'),
 ('ShutterCap','快门、功能键与回位簧','ReleaseSpring'),
 ('ControlFlex','顶盖按键与触点软板','AFLTail LockContact HalfPress'),
 ('Display','液晶屏与压框','DisplayClip'),
 ('DisplayRibbon','液晶驱动与排线','DisplayDriver'),
 ('Encoder','光圈拨盘编码器与电刷','DialBrush DialHub EncoderFlex'),
 ('ModeEncoder','模式轮编码器与引带','ModeAxle ModeTail'),
 ('PCB','主板、芯片与排线插座','ControlIC DriverIC BoardAux ReleaseConnector DXConnector PanelConnector ShutterConnector'),
 ('RearPCB','底部接点板与软排线','BaseFlex'),
 ('LeftFlex','DX 软板与金属压片','FlexPlate FPC'),
 ('Wiring','机身线束与底部焊点','LowerHarness'),
 ('FlashPCB','闪光驱动与触发电路','FlashSwitch TriggerTransformer FlashSync FlashWrap'),
 ('Capacitor','储能电容与引线','FlashLeads'),
 ('Xenon','氙气管与两端电极','XenonContact0 XenonContact1'),
 ('AFMask','测距窗遮罩与聚光镜','AFCondenser0 AFCondenser1 AFStop0 AFStop1'),
 ('AFBoard','自动对焦感测组件','AFSensor AFRibbon Rangefinder'),
 ('Assist','辅助灯与供电线','AssistEmitter AssistLead'),
 ('Meter','测光窗与感光电路','SPDSensor MeterPCB MeterFlex'),
 ('FinderFrame','取景框与遮光座','FrameCarrier FinderStop'),
 ('FinderHousing','取景通道与目镜座','OcularSeat FinderOcular'),
 ('FinderReadout','取景显示与合光片','Combiner FinderFlex'),
 ('LampBezel','自拍灯与灯座','TimerLED'),
 ('Takeup','双齿卷片轴、轴套与垫圈','SpoolBearing SpoolThrust'),
 ('RewindFork','回卷轴叉与联轴座','ForkBearing ForkCoupling'),
 ('LensMotor','镜头组马达、轴承与引线','LensBearing LensShaft LensMotorTail'),
 ('LensBelt','镜筒传动带与大小带轮','BeltHub MotorPulley'),
 ('LensPinion','镜筒复合减速轮组','LensCentre LensLower LensUpper LensReturn LensLarge GearPosts'),
 ('Helix','伸缩螺旋筒与导向件','HelixGuide'),
 ('Linkage','联动拨杆与支点','LeverPivot'),
 ('LimitTrack','行程触点与引线','BrushHarness LimitBrush'),
 ('Leaf','镜间快门 · 开启组与拨盘','OpenCam ShutterSeparator'),
 ('ClosingLeaf','镜间快门 · 闭合组与拨盘','CloseCam'),
 ('Diaphragm0','五片光圈与调节环','Diaphragm1 Diaphragm2 Diaphragm3 Diaphragm4 IrisRing'),
 ('Actuator','快门驱动与排线端子（推定）','LeafTerminal'),
]
for primary,title,members in assemblies:
    group=bpy.data.objects[primary]
    assert group.parent==root
    group['title']=title
    for name in members.split():
        child=bpy.data.objects[name]
        assert child.parent==root and centers[child]==centers[group]
        child.parent=group
        child['component']=child['title']
        del child['title'],child['explode']

assert len(root.children)==88, len(root.children)
print('T3 parts:',len(root.children))
export('T3')
