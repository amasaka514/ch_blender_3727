import bpy as b, os, random, math
from math import *
from mathutils import Vector
R=random.uniform
random.seed(3727)
root=os.path.dirname(os.path.abspath(__file__))
os.makedirs(root+'/renders',exist_ok=True)
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
def group(name):
 global col,parent
 col=b.data.collections.new(name);s.collection.children.link(col)
 parent=None
def put(name,data,p):
 o=b.data.objects.new(name,data);col.objects.link(o);o.location=p;o.parent=parent
 return o
def assembly(name):
 global parent
 parent=None;parent=put(name,None,(0,0,0));parent.empty_display_size=.1
def rgb(h):return tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
def mat(name,h,r=.42,m=0,e=0,grain=None):
 a=b.data.materials.new(name);a.use_nodes=True;t=a.node_tree;n=t.nodes;f=n.get('Principled BSDF').inputs
 f['Base Color'].default_value=rgb(h);f['Metallic'].default_value=m;f['Roughness'].default_value=r
 if e:f['Emission Color'].default_value=rgb(h);f['Emission Strength'].default_value=e
 if grain:
  h2,k,d=grain
  q=n.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=k;q.inputs['Detail'].default_value=4
  t.links.new(n.new('ShaderNodeTexCoord').outputs['Object'],q.inputs[0])
  ramp=n.new('ShaderNodeValToRGB');u,v=ramp.color_ramp.elements;u.position=.29;v.position=.71;u.color=rgb(h);v.color=rgb(h2)
  t.links.new(q.outputs[0],ramp.inputs[0]);t.links.new(ramp.outputs[0],f['Base Color'])
  z=n.new('ShaderNodeBump');z.inputs['Distance'].default_value=d;z.inputs['Strength'].default_value=.45;t.links.new(q.outputs[0],z.inputs['Height']);t.links.new(z.outputs[0],f['Normal'])
 return a
ink=mat('Anthracite','24313e',.3,.48);black=mat('Rubber','161b21',.63);white=mat('Ceramic white','f5f7f4',.26,.22);silver=mat('Satin aluminium','bdc7ca',.27,.78);teal=mat('Marine enamel','007e83',.28,.36);lime=mat('Signal mint','42ffbd',.28,.1,2);gold=mat('Safety amber','ffb52d');screen=mat('Display glass','071923',.16,.28);led=mat('Ice LED','dcffff',.24,0,3);red=mat('Ruby lamps','fb2921',.22,.2,.55)
road=mat('Granite asphalt','373e47',.84,grain=('727577',58,.004));cement=mat('Precast','949996',.68,grain=('ddd9cf',14,.003));paint=mat('Road marking','fffdf2',.7);bay=mat('Resin paving','227979',.74,grain=('51a39b',45,.003));wood=mat('Glulam','995229',.42,grain=('e4a365',4,.001));pv=mat('Silicon','0a1e40',.38,.34);grid=mat('Bus bars','7e9bb8',.32,.6)
cache={}
def mesh(name,V,F,a,p=(0,0,0)):
 d=b.data.meshes.new(name);d.from_pydata(V,[],F);d.update();d.materials.append(a);return put(name,d,p)
faces=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def cube(D):return [(x*D[0]/2,y*D[1]/2,z*D[2]/2) for z in (-1,1) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]]
def box(n,p,D,a,w=0,rot=(0,0,0)):
 key=(D,a)
 if key in cache:o=put(n,cache[key],p)
 else:o=mesh(n,cube(D),faces,a,p);cache[key]=o.data
 o.rotation_euler=rot
 if w:
  mod=o.modifiers.new('Edge radii','BEVEL');mod.width=w;mod.segments=3;mod.harden_normals=True
 return o
def batch(n,items,a,p=(0,0,0),angle=0):
 V=[];F=[]
 for c,D in items:
  i=len(V);V.extend([(x+c[0],y+c[1],z+c[2]) for x,y,z in cube(D)]);F.extend([tuple(j+i for j in f) for f in faces])
 o=mesh(n,V,F,a,p);o.rotation_euler.x=angle;return o
def link(o,A,B):
 v=Vector(B)-Vector(A);o.rotation_euler=v.to_track_quat('Z','Y').to_euler();return o
def beam(n,A,B,x,y,a,w=.006):
 return link(box(n,(Vector(A)+Vector(B))/2,(x,y,(Vector(A)-Vector(B)).length),a,w),A,B)
def rod(n,A,B,r,a,N=20):
 L=(Vector(B)-Vector(A)).length;p=(Vector(A)+Vector(B))/2;key=(N,r,round(L,6),a)
 if key in cache:o=put(n,cache[key],p)
 else:
  o=mesh(n,[(r*cos(i*tau/N),r*sin(i*tau/N),z) for z in (-L/2,L/2) for i in range(N)],[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)]+[tuple(reversed(range(N))),tuple(range(N,2*N))],a,p)
  for f in list(o.data.polygons)[:N]:f.use_smooth=True
  cache[key]=o.data
 return link(o,A,B)
def curve(n,P,r,a,soft=True):
 d=b.data.curves.new(n,'CURVE');d.dimensions='3D';d.bevel_depth=r;d.bevel_resolution=3;d.use_fill_caps=True
 l=d.splines.new('BEZIER' if soft else 'POLY')
 if soft:
  l.bezier_points.add(len(P)-1)
  for v,p in zip(l.bezier_points,P):v.co=p;v.handle_left_type=v.handle_right_type='AUTO'
 else:
  l.points.add(len(P)-1)
  for v,p in zip(l.points,P):v.co=(*p,1)
 d.materials.append(a);return put(n,d,(0,0,0))
def label(msg,p,size,a,flat=False):
 d=b.data.curves.new(msg,'FONT');d.body=msg;d.align_x='CENTER';d.align_y='CENTER';d.size=size;d.extrude=.0006;d.materials.append(a)
 o=put('Lettering '+msg,d,p);o.rotation_euler.x=0 if flat else pi/2
 if msg.startswith('V O L T'):o.rotation_euler.x+=ang
group('01 | Forecourt')
box('Road base',(0,0,-.16),(220,220,.32),road)
box('Equipment island',(0,2.75,.09),(22,1.5,.18),cement,.045)
for j in range(7):box('Lane divider %02d'%j,((j-3)*3.4,-.9,.003),(.105,5.8,.006),paint)
for j in range(-13,14):box('Access road dash',(j*4,-7,.003),(2,.12,.006),paint)
xs=[(j-2.5)*3.4 for j in range(6)]
for j,x in enumerate(xs,1):
 assembly('Parking %02d'%j)
 box('EV coating',(x,-.9,.001),(3.18,5.8,.002),bay)
 box('Threshold',(x,-3.76,.004),(3.295,.08,.004),paint)
 label('0%d'%j,(x,-3.35,.0026),.58,paint,True)
 for h in [-1,1]:
  box('Wheel stop',(x+h*.69,1.57,.0745),(.68,.19,.145),black,.035)
  for u in [-1,1]:box('Reflector',(x+h*.69+u*.19,1.471,.0745),(.17,.008,.075),gold,.003)
 # painted plug
 outline=[(-.42,.25),(-.42,-.12),(-.24,-.34),(.24,-.34),(.42,-.12),(.42,.25),(-.42,.25)]
 V=[]
 for u,v in outline[:-1]:
  V.extend([(x+u*k,-1.76+v*k,.0021) for k in (.91,1.09)])
 mesh('Plug marking',V,[(i,i+1,(i+3)%12,(i+2)%12) for i in range(0,12,2)],paint)
 for h in [-1,1]:box('Pin marking',(x+.21*h,-1.317,.005),(.071,.296,.006),paint)
 box('Stem marking',(x,-2.265,.005),(.08,.267,.006),paint)
group('02 | Timber and steel canopy')
ang=radians(12);C=cos(ang);S=sin(ang)
def roof(n,x,y,z,D,a,w=0):return box(n,(x,.3+C*y-S*z,4.35+S*y+C*z),D,a,w,(ang,0,0))
for j,x in enumerate([-10.2,-3.4,3.4,10.2],1):
 assembly('Truss %02d'%j)
 box('Pier',(x,2.62,.39),(.62,.67,.42),cement,.045)
 box('Base shoe',(x,2.62,.65),(.5,.54,.1),ink,.012)
 for h in [-1,1]:
  for k in [-1,1]:rod('Anchor',(x+h*.205,2.62+k*.21,.7),(x+h*.205,2.62+k*.21,.746),.028,silver,6)
 def underside(y):return 4.35+(y-.3)*tan(ang)-.546/C
 def prism(n,cx,width,profile,a):
  V=[(cx+sign*width/2,y,z) for sign in (-1,1) for y,z in profile]
  o=mesh(n,V,faces,a)
  m=o.modifiers.new('Fabrication radius','BEVEL');m.width=.003;m.segments=3;m.harden_normals=True
 prism('Column cap',x,.39,[(2.404,4.185),(2.836,4.185),(2.836,underside(2.836)),(2.404,underside(2.404))],ink)
 box('Laminated column',(x,2.62,2.4425),(.34,.38,3.485),wood,.018)
 for h in [-1,1]:
  box('Gusset',(x+h*.184,2.62,3.29),(.028,.35,.68),ink,.006)
  for z in [3.08,3.48]:rod('Bolt',(x+h*.198,2.62,z),(x+h*(.33 if z<3.2 else .218),2.62,z),.043,silver,6)
  prism('Knee brace',x+h*.258,.12,[(-1.60,underside(-1.60)),(2.72,2.969),(2.72,3.205),(-1.36,underside(-1.36))],wood)
 roof('Cantilever',x,0,-.35,(.64,6.84,.34),wood,.016)
 roof('Bottom flange',x,0,-.533,(.67,6.84,.026),ink)
assembly('Purlins and ceiling')
for j in range(10):
 y=(j-4.5)*.748
 roof('Purlin',0,y,-.12,(21.75,.1,.12),ink)
 if j in (2,6):
  for x in xs:roof('Downlight',x,y,-.2,(1.32,.09,.04),led,.01)
roof('Roof deck',0,0,-.03,(21.75,6.84,.06),white)
roof('Front valance',0,-3.49,-.13,(22,.14,.46),teal,.02)
roof('Edge trim',0,-3.569,.045,(21.98,.018,.035),lime)
for h in [-1,1]:roof('Return',h*10.94,0,-.12,(.13,6.84,.4),teal,.015)
for x in [-6.8,0,6.8]:label('V O L T   /   G R O V E',(x,.3-3.5606*C+.135*S,4.35-3.5606*S-.135*C),.22,white)
for j in range(20):
 assembly('Solar string %02d'%(j+1))
 for k in range(3):
  x=(j-9.5)*1.083;y=(k-1)*2.25
  roof('Frame',x,y,.032,(1.074,2.239,.064),silver)
  roof('Module',x,y,.067,(1.039,2.204,.006),pv)
  batch('Cell contacts',[((u*.169,0,0),(.012,2.19,.001)) for u in range(-3,4)]+[((0,v*.18,0),(1.03,.012,.001)) for v in range(-6,7)],grid,(x,.3+C*y-S*.0705,4.35+S*y+C*.0705),ang)
group('03 | Charging hardware')
poly=mat('Graphite nylon','303943',.39,.09,grain=('404953',380,.00013))
grip=mat('Soft touch elastomer','11171e',.51,grain=('21252b',420,.00018))
alloy=mat('Bead blasted alloy','8797a1',.3,.7)
aqua=mat('Charging cyan','39dec9',.27,.2,1.1)
def connector(origin,docked):
 def p(u,v,z):
  return Vector(origin)+Vector((-v,-u,z) if docked else (-u,v,z))
 def casting(n,outline,width,a,bvl,mid=0):
  N=len(outline)
  V=[p(u,mid+v,z) for v in (-width/2,width/2) for u,z in outline]
  F=[tuple(range(N))[::-1],tuple(range(N,2*N))]+[(k,(k+1)%N,(k+1)%N+N,k+N) for k in range(N)]
  ob=mesh(n,V,F,a)
  m=ob.modifiers.new('Mould radius','BEVEL');m.width=bvl;m.segments=5;m.harden_normals=True
 for z,r in [(.034,.039),(-.044,.030)]:
  rod('Socket barrel',p(0,0,z),p(.041,0,z),r,alloy,48)
  rod('Rubber seal',p(.019,0,z),p(.036,0,z),r+.003,grip,48)
 casting('Connector housing',[(.028,-.063),(.123,-.063),(.162,-.103),(.22,-.05),(.135,.074),(.029,.074)],.106,poly,.014)
 casting('Neck band',[(.027,-.061),(.041,-.061),(.042,.073),(.027,.073)],.105,grip,.005)
 casting('Upper bridge',[(.113,.043),(.221,.043),(.237,.025),(.267,.052),(.243,.074),(.114,.074)],.063,white,.011)
 curve('Handle guard',[p(.208,0,-.046),p(.248,0,-.051),p(.283,0,-.082),p(.31,0,-.07),p(.313,0,-.041)],.012,alloy)
 A=p(.244,0,.045);B=p(.313,0,-.042)
 rod('Overmould',A,B,.027,alloy,40)
 for k in range(7):
  t=.13+k*.119
  rod('Finger ribs',A.lerp(B,t),A.lerp(B,t+.042),.0282,poly,36)
 rod('Thumb latch',p(.2,0,.074),p(.2,0,.081),.015,teal,32)
 for side in [-1,1]:
  for z in [-.009,0,.009]:
   rod('Raised fluting',p(.052,.053*side,z),p(.116,.053*side,z),.0021,alloy,12)
  for u,z in [(.063,.045),(.153,-.04)]:
   rod('Torx seat',p(u,.052*side,z),p(u,.055*side,z),.005,black)
   rod('Fastener',p(u,.055*side,z),p(u,.056*side,z),.0031,silver,6)
 A=p(.179,0,-.065);B=p(.244,0,-.144)
 rod('Cable ferrule',A,A.lerp(B,.4),.037,grip,40)
 rod('Strain relief',A.lerp(B,.4),B,.025,grip,40)
 for k in range(6):
  t=.41+.099*k
  rod('Flexible boot rib',A.lerp(B,t),A.lerp(B,t+.057),.032-k*.001,poly,36)
 return [p(.282,0,-.194),B]
for j,X in enumerate(xs,1):
 x=X-.86
 assembly('DC terminal %02d'%j)
 def panel(n,y,z,w,d,h,a,r=.008):return box(n,(x,y,z),(w,d,h),a,r)
 panel('Foot',2.68,.26,.81,.62,.16,ink,.03)
 panel('Body',2.68,1.28,.7,.51,1.88,white,.067)
 panel('Face',2.418,1.37,.56,.058,1.55,ink,.026)
 panel('Status',2.38,2.035,.39,.018,.032,lime)
 label('DC   /   0%d'%j,(x,2.3884,1.895),.097,white)
 panel('Touchscreen',2.381,1.56,.445,.022,.405,screen)
 label('CHARGING' if j==2 else 'AVAILABLE',(x,2.3694,1.709),.032,aqua)
 if j==2:
  label('68 %',(x,2.3694,1.609),.093,led)
  for i in range(25):box('Charge bar',(x+(i-12)*.014,2.3685,1.532),(.011,.003,.022),lime if i<17 else poly,.001)
  label('92 kW      /      14 min',(x,2.3694,1.457),.031,white)
  label('POWER                 LEFT',(x,2.3694,1.406),.017,alloy)
 else:
  label('READY',(x,2.3694,1.59),.089,white)
  label('PLUG TO BEGIN',(x,2.3694,1.45),.031,lime)
 panel('Screen visor',2.361,1.787,.472,.072,.018,poly,.006)
 panel('Payment plate',2.378,1.178,.472,.027,.195,poly)
 panel('Reader',2.348,1.183,.146,.046,.128,grip)
 label('TAP',(x,2.3244,1.157),.024,white)
 for r in [.014,.025,.036]:
  curve('NFC waves',[(x+r*cos(t),2.3233,1.186+r*sin(t)) for t in [pi/4+i*pi/32 for i in range(17)]],.0018,aqua)
 box('ID tag',(x-.164,2.36,1.18),(.092,.012,.102),white,.004)
 batch('Data matrix',[((x-.164+(u-7)*.005,2.353,1.18+(v-7)*.005),(.005,.002,.005)) for u in range(15) for v in range(15) if (u*v+u*u+v*v*3)%11<5 or u==0 or v==0],black)
 label('DC  /  150 kW',(x,2.3884,1.019),.03,white)
 panel('Vent recess',2.379,.81,.455,.022,.287,grip)
 for i in range(13):panel('Louvre',2.358,.68+i*.021,.423,.032,.009,alloy,.003)
 for side in [-1,1]:
  box('Service strip',(x+side*.295,2.421,1.34),(.012,.017,1.49),teal,.004)
  for z in [.65,1.31,2.066]:rod('Panel screw',(x+side*.254,2.389,z),(x+side*.254,2.384,z),.006,silver,6)
 for h in [-1,1]:
  box('Service seam',(x+h*.351,2.68,1.23),(.006,.38,1.53),silver,.002)
  for z in [.53,1.95]:rod('Latch',(x+h*.354,2.59,z),(x+h*.36,2.59,z),.015,ink,8)
 rod('Disconnect collar',(x+.195,2.39,1.18),(x+.195,2.35,1.18),.052,gold)
 rod('Emergency stop',(x+.195,2.35,1.18),(x+.195,2.31,1.18),.034,red)
 rod('Cable gland',(x-.34,2.61,1.86),(x-.435,2.61,1.86),.029,grip)
 for k in range(5):rod('Gland fin',(x-.38-.012*k,2.61,1.86),(x-.387-.012*k,2.61,1.86),.05-.004*k,poly)
 box('Holster',(x-.406,2.55,1.38),(.142,.194,.213),poly,.031)
 for z,r in [(1.414,.042),(1.336,.033)]:
  rod('Dock lip',(x-.41,2.453,z),(x-.41,2.439,z),r,alloy,36)
  rod('Dock opening',(x-.41,2.439,z),(x-.41,2.435,z),r-.005,grip,36)
 P=[(x-.435,2.61,1.86),(x-.536,2.55,1.758)]
 if j==2:
  P+=[(x-.765,2.08,.83),(X-1.633,1.69,.472),(X-1.375,1.265,.524)]
  before=set(col.objects)
  P+=connector((X-.92,1.228,.812),False)
 else:
  P+=[(x-.56,2.224,.989),(x-.477,2.205,.643),(x-.372,2.121,.497),(x-.356,2.017,.826)]
  P+=connector((x-.41,2.435,1.38),True)
 curve('Liquid cooled DC cable',P,.021,grip)
 if j==2:connected=set(col.objects)-before
 for h in [-1,1]:
  a=x+.56*h
  rod('Bollard base',(a,2.105,.18),(a,2.105,.23),.1,ink)
  rod('Guard',(a,2.105,.23),(a,2.105,.84),.063,gold)
  for z in [.64,.75]:rod('Stripe',(a,2.105,z),(a,2.105,z+.054),.064,ink)
for i,x in enumerate(xs,1):
 assembly('Quick guide %02d'%i)
 for h in [-1,1]:
  box('Sign post',(x+h*.293,2.59,.686),(.052,.07,.948),ink,.008)
  box('Foot plate',(x+h*.293,2.59,.196),(.143,.153,.032),silver,.005)
 box('Guide surround',(x,2.59,1.862),(.897,.103,1.414),teal,.033)
 box('Instruction panel',(x,2.5315,1.72),(.849,.014,1.082),white,.006)
 label('HOW TO CHARGE',(x,2.5379,2.413),.093,white)
 for j,(a,c) in enumerate([('PARK','Switch vehicle off'),('CONNECT','Push plug until locked'),('START','Tap card to begin'),('FINISH','Tap card and return plug')]):
  z=2.124-j*.267
  rod('Step marker',(x-.309,2.5245,z),(x-.309,2.5135,z),.085,teal,48)
  label(str(j+1),(x-.309,2.5129,z),.113,white)
  label(a,(x+.086,2.5239,z+.042),.084,teal)
  label(c,(x+.086,2.5239,z-.047),.05,ink)
  if j<3:box('Line',(x,2.523,z-.133),(.747,.003,.005),silver)
assembly('Power distribution')
x=9.44
box('Plinth',(x,2.83,.29),(.868,.95,.22),cement,.02)
box('Switchboard',(x,2.83,1.22),(.802,.78,1.64),silver,.018)
box('Drip cap',(x,2.83,2.07),(.862,.88,.06),ink,.01)
for h in [-1,1]:
 box('Door',(x+.198*h,2.42,1.22),(.382,.04,1.59),white,.01)
 box('Lock',(x+.086*h,2.374,1.24),(.045,.052,.16),ink,.01)
 for i in range(8):box('Louver',(x+.198*h,2.383,.55+.036*i),(.296,.04,.018),silver)
box('Hazard plaque',(x,2.392,1.72),(.47,.016,.153),gold)
label('!   480 V',(x,2.3834,1.72),.094,black)
group('04 | Concept coupe')
assembly('Aurora touring EV')
body=mat('Pearl frost','c2dae1',.19,.54);glass=mat('Solar control glazing','182c40',.125,.56)
X=-5.1
def car(x,y,z):return (X+x,y-.64,z)
def loft(n,rings,a,smooth=True):
 N=len(rings[0]);V=sum(rings,[]);F=[(i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j) for i in range(len(rings)-1) for j in range(N)]
 if n=='Sculpted monocoque':
  for sign,start in [(-1,0),(1,len(V)-N)]:
   prev=start
   for k in range(1,15):
    cur=len(V);scale=1-k/15
    for px,py,pz in V[start:start+N]:
     xx=(px-X)*scale;zz=.44+(pz-.44)*scale
     V.append(car(xx,endface(xx,zz,sign),zz))
    for j in range(N):
     f=(prev+j,prev+(j+1)%N,cur+(j+1)%N,cur+j)
     F.append(f if sign==1 else f[::-1])
    prev=cur
   f=tuple(range(prev,prev+N));F.append(f if sign==1 else f[::-1])
 else:F.extend([tuple(reversed(range(N))),tuple(range(len(V)-N,len(V)))])
 o=mesh(n,V,[tuple(reversed(f)) for f in F],a)
 for f in list(o.data.polygons)[:-2]:f.use_smooth=smooth
 return o
def width(y):
 return .944+.025*exp(-((y-1.55)/.69)**2)-.074*(max(0,y-1.71)/.56)**2-.086*(max(0,-y-1.52)/.78)**2
def belt(y):return .86+.04*y-.137*max(0,-y-1.22)**2+.039*exp(-((y-1.77)/.58)**2)-.1*max(0,y-1.88)**2
def arch(y):return .346+sqrt(max(0,.405**2-(abs(y)-1.42)**2)) if abs(abs(y)-1.42)<=.405 else .183
def endface(x,z,sign):
 if sign>0:
  return 2.374-.095*x*x-.135*x**6-.25*(z-.53)**2-.044*exp(-((z-.61)/.148)**2)-.042*exp(-((z-.22)/.12)**2)
 return sign*(2.36-(.137 if sign<0 else .094)*(x/.94)**4-.16*(z-.46)**2)
rings=[]
ys=sorted(set([round(-2.08+i*.04,4) for i in range(105)]+[t+h*.405 for t in [-1.42,1.42] for h in [-1,1]]))
for y,q in ( [(-2.08,i*pi/24) for i in range(12,0,-1)] + [(y,0) for y in ys]+[(2.08,i*pi/24) for i in range(1,13)] ):
 w=width(y);z=belt(y);l=arch(y)
 f=1-cos(q);w-=f*(.128 if y<0 else .19);z-=f*(.109 if y<0 else .126);l+=f*.057
 side=[(.572,.18+.054*f),(.608,l),(w-.056,l),(w-.014,l+.014),(w+.003,l+.042),(w+.012,l+(z-l)*.49),(w+.006,z-.068),(w-.008,z-.023),(w-.04,z+.009),(w-.097,z+.031),(w*.72,z+.05),(w*.39,z+.066),(w*.12,z+.07)]
 def point(x,t):
  Y=y+(endface(x,t,1 if y>0 else -1)-y)*sin(q)
  if y>1.12:
   a=min(1,(y-1.12)/.61);a=a*a*(3-2*a)
   x-=a*(.036*exp(-((t-.57)/.122)**2)+.056*max(0,(.39-t)/.22)**2+.02*max(0,(t-.85)/.16)**2)
  return car(x,Y,t)
 rings.append([point(x,t) for x,t in side]+[point(-x,t) for x,t in side[::-1]])
shell=loft('Sculpted monocoque',rings,body)
mod=shell.modifiers.new('Continuous shoulder surfaces','SUBSURF');mod.levels=2;mod.render_levels=2
profiles=[(-1.14,.865,.796),(-1,.964,.777),(-.48,1.37,.683),(-.28,1.453,.665),(0,1.492,.66),(.53,1.472,.661),(.854,1.406,.676),(1.15,1.303,.694),(1.44,1.179,.724),(1.66,1.081,.765),(1.78,1.023,.795)]
def cabin(y,t,w):
 z=belt(y);return [car(x,y,h) for x,h in [(.824,z),(.85,z+.042),(w,t-.024),(w-.046,t),(0,t+.044),(-w+.046,t),(-w,t-.024),(-.85,z+.042),(-.824,z)]]
canopy=loft('Panoramic glass',[cabin(*q) for q in profiles],glass)
for h in [-1,1]:
 V=[];F=[]
 for i,(y,t,w) in enumerate(profiles[6:]):
  z=belt(y)+.039
  V.extend([car(h*.858,y,z-.012),car(h*(w+.018),y,t+.004)])
  if i:F.append((2*i-2,2*i-1,2*i+1,2*i))
 c=mesh('Swept C pillar',V,F,body)
 c.modifiers.new('Pillar gauge','SOLIDIFY').thickness=.012
 for p in c.data.polygons:p.use_smooth=True
 curve('Quarter window edge',[car(h*.858,.87,belt(.87)+.045),car(h*.804,.88,1.146),car(h*.679,.854,1.398)],.014,ink)

for h in [-1,1]:
 curve('Roof rail',[car(h*w,y,t) for y,t,w in profiles],.033,body)
 curve('Beltline',[car(h*.856,y,belt(y)+.036) for y,t,w in profiles],.018,silver)
 for y,t,w in [profiles[4],profiles[6]]:
  beam('Pillar',car(h*.852,y,belt(y)+.045),car(h*w,y,t),.08,.046,ink)
 for y in [-.91,.23,1.06]:
  curve('Door gap',[car(h*(width(y)+dx),y,z) for dx,z in [(.001,belt(y)-.052),(.005,belt(y)-.08),(.012,(arch(y)+belt(y))/2),(-.009,arch(y)+.026)]],.004,ink)
 for y in [.024,.88]:box('Flush handle',car(h*.952,y,belt(y)-.092),(.025,.166,.033),ink,.011)
 beam('Mirror arm',car(h*.84,-.71,.909),car(h*1.022,-.71,.997),.055,.046,ink)
 box('Mirror',car(h*1.045,-.71,1.018),(.232,.15,.106),body,.048)
 box('Rocker',car(h*.915,0,.184),(.074,2.01,.096),ink,.025)
 for y in [-1.42,1.42]:
  def wheel(n,u,v,r,a):rod(n,car(h*u,y,.35),car(h*v,y,.35),r,a,64)
  wheel('Axle end',.582,.706,.081,ink)
  wheel('Tyre',.706,.934,.348,black);wheel('Rim',.934,.943,.261,silver);wheel('Inset',.943,.946,.241,ink);wheel('Motor hub',.946,.969,.069,silver)
  for k in range(10):
   q=tau*k/10
   beam('Turbine spoke',car(h*.95,y+.062*cos(q),.35+.062*sin(q)),car(h*.95,y+.241*cos(q+.21),.35+.241*sin(q+.21)),.032,.043,silver,.006)
  curve('Arch molding',[car(h*(width(y+.405*cos(q))+.001),y+.405*cos(q),.359+.405*sin(q)) for q in [i*pi/36 for i in range(37)]],.018,ink)
def fascia(n,a,b,z,height,material,sign=-1,offset=.006,rise=0):
 V=[];F=[]
 for i in range(65):
  x=a+(b-a)*i/64
  for h in [-1,1]:
   t=z+rise*(x/.8)**2+h*height*.5
   V.append(car(x,endface(x,t,sign)+sign*offset,t))
  if i:F.append((2*i-2,2*i,2*i+1,2*i-1))
 o=mesh(n,V,F,material)
 for p in o.data.polygons:p.use_smooth=True
 m=o.modifiers.new('Lens depth','SOLIDIFY');m.thickness=.012;m.offset=0
 m=o.modifiers.new('Edge polish','BEVEL');m.width=.004;m.segments=3
for h in [-1,1]:
 fascia('Headlight recess',h*.315,h*.791,.474,.088,ink,-1,.012,.047)
 fascia('Running light',h*.343,h*.786,.494,.014,led,-1,.022,.047)
 for i in range(4):fascia('Optic',h*(.47+i*.066),h*(.508+i*.066),.46,.019,led,-1,.022,.047)
fascia('Cooling duct',-.702,.702,.306,.127,ink,-1,.009,.018)
for i in range(4):fascia('Horizontal fin',-.675,.675,.265+.027*i,.009,black,-1,.02,.018)
fascia('Lower lip',-.775,.775,.225,.043,black,-1,.009,.018)
from mathutils.bvhtree import BVHTree
b.context.view_layer.update()
bvh=BVHTree.FromObject(shell,b.context.evaluated_depsgraph_get())
def hit(P,D,off=0):
 pt,n,idx,dist=bvh.ray_cast(Vector(P),Vector(D))
 if pt is None:raise ValueError((P,D))
 return pt+n*off
def trim(name,V,F,a,d=.004):
 o=mesh(name,V,F,a)
 for f in o.data.polygons:f.use_smooth=True
 if d:
  m=o.modifiers.new('Panel thickness','SOLIDIFY');m.thickness=d;m.offset=0
  m=o.modifiers.new('Soft trim edge','BEVEL');m.width=d*.35;m.segments=3
 return o
def patch(name,fn,N,M,a,d=.004):
 V=[fn(i/N,j/M) for i in range(N+1) for j in range(M+1)]
 F=[(k,k+M+1,k+M+2,k+1) for i in range(N) for j in range(M) for k in [i*(M+1)+j]]
 return trim(name,V,F,a,d)
def back(x,z,d):return hit(car(x,3,z),(0,-1,0),d)
def hatch(u,v,d=.004):
 x=(2*u-1)*(.594+.108*v-.039*(1-v)**14)
 a=.514+.052*(x/.6)**4
 # diagonal parallel projection wraps the shut line over the trunk lip
 return hit(car(x,3,a+.65*(3-2.305)+v*(1.052+.65*(2.305-1.725)-a)),(0,-1,-.65),d)
patch('Liftback outer skin',hatch,60,52,body,.005)
for f in [lambda t:hatch(t,0),lambda t:hatch(t,1),lambda t:hatch(0,t),lambda t:hatch(1,t)]:
 curve('Liftgate shut line',[f(i/64) for i in range(65)],.0036,grip,False)
# V6: cast the contact pad onto the evaluated hatch, including its sheet thickness.
b.context.view_layer.update()
deck=BVHTree.FromObject(b.data.objects['Liftback outer skin'],b.context.evaluated_depsgraph_get())
def surface(x,y):
 p=deck.ray_cast(car(x,y,1.7),(0,0,-1))[0]
 if p is None:raise RuntimeError('Spoiler extends beyond hatch')
 return p.z
def coords(t):
 x=.644*t
 end=1-sqrt(max(0,1-abs(t)**14))
 front=2.054-.048*t*t+.038*end
 back=2.209-.079*t*t-.053*end
 return x,front,back,1-.29*t*t-.61*end
def sweep(n,fn,a,N=192):
 sections=[fn(sin(pi*(i/N-.5))) for i in range(N+1)]
 K=len(sections[0])
 F=[(i*K+j,(i+1)*K+j,(i+1)*K+(j+1)%K,i*K+(j+1)%K) for i in range(N) for j in range(K)]
 F.extend([tuple(range(K)),tuple(reversed(range(K*N,K*(N+1))))])
 obj=mesh(n,sum(sections,[]),F,a)
 for f in list(obj.data.polygons)[:-2]:f.use_smooth=True
 return obj
def pad(t):
 x,y,Y,w=coords(t)
 row=[(v,surface(x,v)) for i in range(25) for v in [y+(Y-y)*i/24]]
 return [car(x,v,z+.0022) for v,z in row]+[car(x,v,z) for v,z in row[::-1]]
sweep('Deck lip bonding pad',pad,grip)
def section(t):
 x,y,Y,w=coords(t)
 z=surface(x,y)+.0022
 base=surface(x,Y)+.0022
 def pt(f,h):return car(x,y+(Y-y)*f,z+h*w)
 top=[pt(f,h) for f,h in [(0,0),(.007,.002),(.025,.003),(.09,.0041),(.2,.006),(.38,.011),(.6,.02),(.81,.031),(.96,.037),(1.04,.0385),(1.081,.0375),(1.106,.035),(1.115,.032),(1.115,.028),(1.115,.01),(1.104,.006),(1.075,.003)]]
 top[14:14]=[pt(1.115,.027),pt(1.115,.011)]
 for j in [14,15]:top[j]=Vector(top[j])+Vector((0,-.0029*max(0,min(1,(.27-abs(x))/.015)),0))
 return top+[car(x,Y+.005*w,(base+z)/2)]+[car(x,v,surface(x,v)+.0022) for i in range(24,0,-1) for v in [y+(Y-y)*i/24]]
wing=sweep('Hatch edge spoiler',section,body)
def lightface(u,v,depth,height,span):
 x=(u-.5)*span
 _,y,Y,w=coords(x/.644)
 return car(x,Y+.115*(Y-y)+depth,surface(x,y)+.0022+.019*w+height*(v-.5))
patch('Stop lamp bezel',lambda u,v:lightface(u,v,-.0021,.014,.49),80,3,grip,.0016)
patch('High brake light',lambda u,v:lightface(u,v,-.0006,.009,.476),80,3,red,.0014)
smoke=mat('Smoked garnet','431021',.16,.44)
def radial(t,z,d):
 v=Vector((sin(t),cos(t),0))
 return hit(Vector(car(0,1.72,z))+v*2,-v,d)
for h in [-1,1]:
 def lens(u,v,d):
  t=.46+u*.788
  z=.792+.063*u+.034*u*u+(.113+.035*sin(u*pi))*(v-.5)*(1-u**5*.9)
  return radial(h*t,z,d)
 for a,d,mx in [(ink,.009,1),(smoke,.015,.88)]:
  patch('Wraparound tail lamp',lambda u,v:lens(u,.5+mx*(v-.5),d),55,8,a,.007)
 for v in [.31,.73]:
  curve('LED light guide',[lens(i/60,v,.021) for i in range(60)],.008,red,False)
 for j in range(9):
  u=.47+j*.043
  curve('Prismatic lens',[lens(u,.36,.02),lens(u+.023,.68,.02)],.0038,red,False)
 curve('Bumper joint',[radial(h*(.91+.56*i/44),.492+.018*cos(i/44*pi),.002) for i in range(45)],.003,grip,False)
 curve('Retroreflector',[radial(h*(.89+.22*i/20),.372+.032*i/20,.006) for i in range(21)],.013,red,False)
patch('Lower valance',lambda u,v:radial((u-.5)*2.42,.232+.096*v+.024*(2*u-1)**2,.006),76,8,ink,.01)
curve('Diffuser chrome',[radial((i/80-.5)*2.36,.255+.021*(i/40-1)**2,.013) for i in range(81)],.006,silver,False)
patch('Rear registration recess',lambda u,v:back((u-.5)*.522,.557+.134*v,.012),25,10,ink,.009)
patch('Blank plate',lambda u,v:back((u-.5)*.466,.571+.105*v,.02),25,10,silver,.007)
for x in [-.213,.213]:
 p=back(x,.625,.023);rod('Plate stud',p,p+Vector((0,.005,0)),.006,ink)
curve('Tailgate release',[back(.182*(i/20-.5),.724,.012) for i in range(21)],.012,ink)
for x in [-.68,-.31,.31,.68]:
 p=back(x,.423,.001);rod('Parking sonar',p,p+Vector((0,.004,0)),.014,alloy)
# Build a rounded cutter in the YZ plane. Sample the uncut sheet for the matching lid.
cy=1.228;cz=.812
def port(u,v,z):return Vector((X-u,cy+v,cz+z))
def outline(gap=0):
 corners=[(a*.096+(.041-gap)*cos(q),b*.062+(.041-gap)*sin(q)) for i,(a,b) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]) for j in range(13) for q in [(i+j/12)*pi/2]]
 return [tuple(Vector(p).lerp(Vector(corners[(i+1)%len(corners)]),j/count)) for i,p in enumerate(corners) for count in [18 if i%13==12 else 1] for j in range(count)]
def ringmesh(n,rings,a,closed=False):
 N=len(rings[0]);V=sum(rings,[])
 F=[(i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j) for i in range(len(rings)-1) for j in range(N)]
 if closed:F.extend([tuple(range(N))[::-1],tuple(range(len(V)-N,len(V)))])
 return trim(n,V,F,a,0)
def skin(v,z):return hit(port(1.3,v,z),(1,0,0))
cutter=ringmesh('Inlet pocket tool',[[port(u,v,z) for v,z in outline()] for u in [1.22,.868]],grip,True)
cutter.hide_render=True;cutter.display_type='WIRE'
m=shell.modifiers.new('Recessed charging bay','BOOLEAN');m.operation='DIFFERENCE';m.solver='EXACT';m.object=cutter
b.context.view_layer.objects.active=shell
for modifier in list(shell.modifiers):b.ops.object.modifier_apply(modifier=modifier.name)
b.data.objects.remove(cutter,do_unlink=True)
def surfNormal(p):
 y=p.y-cy;z=p.z-cz;d=.004
 return (skin(y,z+d)-skin(y,z-d)).cross(skin(y+d,z)-skin(y-d,z)).normalized()
def match_surface(ob,origin):
 normals=[]
 for face in ob.data.polygons:
  for idx in face.vertices:
   p=ob.data.vertices[idx].co+origin
   if abs(p.y-cy)<.181 and abs(p.z-cz)<.128 and p.x<X-.89 and face.normal.x<-.52:
    normals.append(surfNormal(p))
   else:normals.append((0,0,0))
 ob.data.normals_split_custom_set(normals)
match_surface(shell,Vector())

ringmesh('Inlet seal',[[skin(v,z)+Vector((d,0,0)) for v,z in outline(g)] for g,d in [(0,.004),(.004,.009),(.009,.014)]]+[[port(.883,v,z) for v,z in outline(.01)]],grip)
ringmesh('Inlet tub',[[port(u,v,z) for v,z in outline(.009)] for u in [.887,.872]],poly,True)
for z,r in [(.034,.043),(-.044,.034)]:
 rod('Socket rim',port(.887,0,z),port(.912,0,z),r,black,48)
 rod('DC inlet',port(.912,0,z),port(.92,0,z),r-.005,alloy,48)
for v in [-.097,.097]:
 for z in [-.067,.067]:rod('Socket screw',port(.887,v,z),port(.892,v,z),.005,silver,6)
box('Indicator housing',port(.914,-.085,0),(.054,.023,.117),grip,.006)
for i in range(5):box('Charge indicator',port(.942,-.085,.048-i*.024),(.002,.011,.017),aqua if i<4 else ink,.001)
pivot=port(.919,.084,0)
rod('Hinge spindle',pivot-Vector((0,0,.052)),pivot+Vector((0,0,.052)),.008,alloy)
for z in [-.038,.038]:beam('Fixed hinge',port(.889,.084,z),port(.919,.084,z),.013,.013,ink)
mount=put('Charge lid | offset hinge',None,pivot);mount.empty_display_size=.04
def lid(n,gap,depth,a):
 loops=[]
 for i in range(19):
  f=1-i/19
  loops.append([skin(v*f,z*f)+Vector((depth,0,0))-pivot for v,z in outline(gap)])
 N=len(loops[0]);V=sum(loops,[])
 F=[(i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j) for i in range(len(loops)-1) for j in range(N)]
 F.append(tuple(range(len(V)-N,len(V))))
 o=trim(n,V,[f[::-1] for f in F],a,0)
 match_surface(o,pivot)
 o.parent=mount
 m=o.modifiers.new('Sheet thickness','SOLIDIFY');m.thickness=.003;m.offset=0
 return o
lid('Flush painted cover',.003,.0015,body)
lid('Inner weather shield',.011,.0045,grip)
for z in [-.036,.036]:
 o=beam('Lid clevis',(0,0,z),skin(.101,z)+Vector((.0045,0,0))-pivot,.012,.012,poly);o.parent=mount
def set_lid(opened):
 mount.rotation_euler.z=radians(-115 if opened else 0)
 mount.location=pivot+(Vector((-.118,.041,0)) if opened else Vector())
set_lid(True)
for zz in [-.038,.038]:
 linkarm=beam('Swing link',pivot+Vector((0,0,zz)),mount.location+Vector((0,0,zz)),.014,.014,ink)
 connected.add(linkarm)
for h in [-1,1]:
 for i in range(5):
  q=tau*i/5
  rod('Wheel lug',car(h*.969,1.42+.04*cos(q),.35+.04*sin(q)),car(h*.975,1.42+.04*cos(q),.35+.04*sin(q)),.009,ink,6)
group('05 | Landscape')
soil=mat('Mulch','4f3727',.8,grain=('856046',22,.008));bark=mat('Bark','544234',.8,grain=('887055',6,.01))
leaves=[mat('Leaf '+h,h,.65) for h in ['335533','578039','739544','94a944','a6bf54']]
def foliage(n,clusters,count,size):
 V=[];F=[];idx=[]
 for x,y,z,r,h in clusters:
  for i in range(count):
   q=R(0,tau);t=R(-1,1);l=R(.3,1)**.5;rr=r*l*sqrt(1-t*t)
   p=Vector((x+rr*cos(q),y+rr*sin(q),z+t*l*h))
   a=q+R(-1,1);u=Vector((cos(a),sin(a),R(-.9,1.2)))*size;v=Vector((-sin(a),cos(a),R(-.7,.7)))*size*.53
   k=len(V);V.extend([p-u,p-v,p+u,p+v,p+Vector((0,0,size*.32))])
   for j in range(4):F.append((k+j,k+(j+1)%4,k+4))
   idx.extend([max(0,min(4,int(1.9+t+R(-1.65,1.65))))]*4)
 o=mesh(n,V,F,leaves[0])
 for a in leaves[1:]:o.data.materials.append(a)
 o.data.polygons.foreach_set('material_index',idx)
 return o
for j,(x,y,w,d) in enumerate([(0,6.20,26,5.04),(-12.2,-.14,1.6,7.1),(12.2,-.14,1.6,7.1)],1):
 assembly('Garden %02d'%j)
 box('Bed',(x,y,.088),(w,d,.176),soil)
 for h in [-1,1]:
  box('Curb',(x,y+h*(d+.12)/2,.113),(w+.24,.12,.226),cement,.016)
  box('End',(x+h*(w+.12)/2,y,.113),(.12,d,.226),cement,.016)
 foliage('Hedges',[(x+R(-w/2+.36,w/2-.36),y+R(-d/2+.36,d/2-.36),.43,.42,R(.24,.47)) for i in range(int(w*d*3))],130,.079)
for j,(x,y) in enumerate([(x,7.64) for x in [-11.6,-7,-2,3,7.6,11.6]]+[(i*5,17.25+R(-.65,.65)) for i in range(-7,8)]+[(h*16,i*4.62) for h in [-1,1] for i in range(-3,3)]):
 assembly('Broadleaf %02d'%j)
 H=R(5.4,7.8);rod('Trunk',(x,y,.176 if j<6 else .16 if 13<=abs(y)<=19 else 0),(x,y,H*.66),.138,bark)
 if 13<=abs(y)<=19:
  rod('Tree grate',(x,y,.148),(x,y,.16),.555,ink,36)
  for rr in [.25,.35,.46]:
   curve('Tree grate ring',[(x+rr*cos(k*tau/40),y+rr*sin(k*tau/40),.16) for k in range(41)],.006,alloy,False)
 clusters=[]
 for i in range(13):
  q=i*2.4;r=R(.42,1.92);p=(x+r*cos(q),y+r*sin(q),H-r*.78+R(-.45,.45))
  if j>=3:
   _,xx,yy,hh,pattern=templates[j%3];px,py,pz,*_=pattern[i];p=(x+px-xx,y+py-yy,H+pz-hh)
  rod('Branch',(x,y,H*R(.37,.63)),p,.054,bark,9);clusters.append((*p,R(.93,1.45),1.3))
 if j<3:tree=foliage('Crown',clusters,420,.133);templates=globals().get('templates',[])+[(tree,x,y,H,clusters)]
 else:
  obj,xx,yy,hh,_=templates[j%3];put('Crown instance',obj.data,(x-xx,y-yy,H-hh))
group('06 | District')
wall=mat('Stone cladding','b6afa2',.74,grain=('eee5d6',4,.003));window=mat('Reflective curtain wall','46647b',.16,.65)
for j in range(-5,6):
 x=j*12;y=R(34,50);H=random.randint(2,4)*3.4
 assembly('Office %02d'%(j+6))
 box('Masonry',(x,y,H/2),(11.8,11,H),wall,.055)
 box('Parapet',(x,y,H+.16),(11.98,11.2,.32),silver)
 box('Plant room',(x,y,H+1.15),(6,5,1.66),cement)
 for k in range(round(H/3.4)):
  z=k*3.4+1.77
  for h in [-1,1]:
   box('Window ribbon',(x,y+h*5.5225,z),(11.42,.045,2.18),window)
   box('Side window',(x+h*5.924,y,z),(.048,10.5,2.18),window)
   box('Brise soleil',(x,y+h*5.725,z+1.137),(11.76,.45,.094),white)
   for i in range(-5,6):box('Mullion',(x+i*1.09,y+h*5.59,z),(.069,.09,2.18),silver)
for h in [-1,1]:
 assembly('Sidewalk north' if h==1 else 'Sidewalk south')
 box('Sidewalk',(0,h*16,.074),(104,6,.148),cement,.027)
 for i in range(-5,6):
  if h<0 and abs(i)<3:continue
  x=i*9+(.8 if h==1 else 0)
  assembly('Street light %s %02d'%('N' if h>0 else 'S',i+6))
  rod('Streetlight',(x,h*13.5,.148),(x,h*13.5,5.945),.072,ink)
  box('Luminaire',(x,h*12.86,6),(.31,1.47,.11),ink,.04)
  box('Lens',(x,h*12.5,5.9362),(.22,.61,.018),white)
group('07 | Daylight and optics')
s.world=b.data.worlds.new('Clear day');s.world.use_nodes=True
t=s.world.node_tree;bg=t.nodes.get('Background');sky=t.nodes.new('ShaderNodeTexSky');sky.sky_type='NISHITA' if b.app.version<(5,0,0) else 'MULTIPLE_SCATTERING'
sky.sun_elevation=radians(39);sky.sun_rotation=radians(135);sky.sun_disc=False
t.links.new(sky.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.32
mix=t.nodes.new('ShaderNodeMixShader');skyview=t.nodes.new('ShaderNodeBackground');skyview.inputs[0].default_value=(.32,.64,1,1);skyview.inputs[1].default_value=1.55
t.links.new(t.nodes.new('ShaderNodeLightPath').outputs[0],mix.inputs[0]);t.links.new(bg.outputs[0],mix.inputs[1]);t.links.new(skyview.outputs[0],mix.inputs[2]);t.links.new(mix.outputs[0],t.nodes.get('World Output').inputs[0])
sun=b.data.lights.new('Afternoon','SUN');sun.energy=5.6;sun.angle=.085;sun.color=(1,.899,.76)
put('Sun',sun,(0,0,20)).rotation_euler=Vector((.54,.65,-.92)).to_track_quat('-Z','Y').to_euler()
def camera(n,p,T,l):
 d=b.data.cameras.new(n);d.lens=l;o=put(n,d,p);o.rotation_euler=(Vector(T)-Vector(p)).to_track_quat('-Z','Y').to_euler();return o
cams=[camera('main',(-13,-24,5.95),(-.93,.3,2.23),38),camera('detail',(-7.27,-.69,1.4),(-6.19,1.69,1.058),33)]
cams.append(camera('rear',(-6.48,2.342,1.77),(-5.28,1.276,.711),21))
cams.append(camera('connection',(-7.055,.445,1.033),(-6.126,1.244,.781),55))
cams.append(camera('equipment',(7.98,-6.15,1.18),(3.06,2.32,2.16),25))
cams.append(camera('structure',(15,-15,15),(1,.45,2),34))
cams.append(camera('spoiler',(-4.024,2.318,1.353),(-5.01,1.474,1.009),32))
closed_cam=camera('closed',(-7.6,1.87,1.12),(-6,1.19,.813),63)
s.camera=cams[0];s.render.engine='CYCLES';s.cycles.samples=48;s.cycles.max_bounces=4;s.cycles.use_denoising=True
try:
 pref=b.context.preferences.addons['cycles'].preferences;pref.compute_device_type='OPTIX';pref.get_devices()
 for d in pref.devices:d.use=d.type=='OPTIX'
 if any(d.use for d in pref.devices):s.cycles.device='GPU'
except Exception as ex:print(ex)
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
s.render.image_settings.file_format='PNG';s.render.filepath='//renders/main.png';s.render.use_file_extension=True
print('Objects:',len(b.data.objects),'Materials:',len(b.data.materials),'Device:',s.cycles.device,flush=True)

b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=root+'/result.blend')
for cam in cams:
 s.camera=cam;s.render.filepath=root+'/renders/'+cam.name+'.png';b.ops.render.render(write_still=True)







# Static fit check, rendered only after saving the connected scene.
set_lid(False)
for ob in connected: ob.hide_render=True
s.camera=closed_cam
s.render.filepath=root+'/renders/closed.png'
b.ops.render.render(write_still=True)



