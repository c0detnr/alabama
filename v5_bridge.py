"""GAFTI • bridge outfitting. Coordinates in carrier rest space, metres.
Each prefabricated assembly accumulates mesh data in its own local frame.
"""
import bpy as b, bmesh
from mathutils import Vector as V, Matrix as M
from math import sin,cos,tau,pi,radians
from pathlib import Path
I=M.Identity(3)
X,Y,Z=map(V,[(1,0,0),(0,1,0),(0,0,1)])
O=b.data.objects
body=O['Gövde • Dönüş yatağı']
S=b.context.scene
def mat(name,c,metal=.35,rough=.54,glow=0):
 m=b.data.materials.new('B5 '+name)
 m.use_nodes=True
 p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs
 rgb=tuple((int(c[k:k+2],16)/255)**2.2 for k in [0,2,4])+(1,)
 p['Base Color'].default_value=m.diffuse_color=rgb
 p['Metallic'].default_value=metal
 p['Roughness'].default_value=rough
 if glow:
  p['Emission Color'].default_value=rgb
  p['Emission Strength'].default_value=glow
 return m
olive=mat('Kaplama','555a49')
sage=mat('Astar','7e826d',.24)
grey=mat('Döküm','414747',.48)
black=mat('Karbon','1d2426',.48)
steel=mat('Çelik','94938a',.84,.32)
grip=mat('Kavrama','78674a',.53,.33)
pad=mat('Keçe','494d43',0,.86)
wire=mat('Örgü','181a1b',.02,.68)
red=mat('Kilit','9f3726',.27)
yellow=mat('Uyarı','c8994c',.25)
ink=mat('Damga','d9d5bc',.05,.6,.24)
label=mat('Yazı','dfd6b9',.04,.51,.88)
light=mat('Lamba','fff0cf',.03,.28,4)
alarm=mat('Acil','ed4421',.04,.32,.05)
status=mat('Durum','a6d6b2',.05,.32,1.9)
paper=mat('Kağıt','bdb79e',.01,.83)
glass=b.data.materials['Kadran camı']
font=b.data.fonts.load('/usr/share/fonts/liberation/LiberationSans-Bold.ttf')
def col(n):
 c=b.data.collections.new('B5 '+n)
 S.collection.children.link(c)
 return c
def frame(u,v):return M([u,v,V(u).cross(V(v))]).transposed()
front=frame(-X,Z)
class Part:
 def __init__(self,n,c,p=(0,0,0),r=I,parent=None,motion=None):
  self.c=c
  self.m=b.data.meshes.new(n)
  self.o=o=b.data.objects.new('B5 '+n,self.m)
  c.objects.link(o)
  o.parent=parent or body
  o.matrix_parent_inverse=o.parent.matrix_world.inverted()
  o.location=p
  o.rotation_euler=r.to_euler()
  self.v=[];self.f=[];self.ids=[];self.smooth=[]
  if motion:
   typ,axis,lo,hi,sys=motion
   for k,a in zip(('interaction_id','control_type','axis','min','max','system'),(o.name,typ,axis,lo,hi,sys)):o[k]=a
 def child(self,n,p,motion=None,r=I):
  # Local coordinates of a moving component are relative to the static carrier part.
  o=Part(n,self.c,p,r,self.o,motion)
  o.o.matrix_parent_inverse=M.Identity(4)
  return o
 def raw(self,v,f,m,sm=()):
  if m.name not in self.m.materials:self.m.materials.append(m)
  ix=self.m.materials.find(m.name)
  base=len(self.v);j=len(self.f)
  self.v.extend(v)
  self.f.extend([tuple(i+base for i in face) for face in f])
  self.ids.extend([ix]*len(f))
  self.smooth.extend(j+i for i in sm)
 def loft(self,rows,m,roundside=False):
  n=len(rows[0]);d=n*(len(rows)-1)
  f=[tuple(reversed(range(n))),tuple(range(d,d+n))]
  for j in range(0,d,n):
   for i in range(n):
    a=j+i;q=j+(i+1)%n
    f.append((a,q,q+n,a+n))
  self.raw(sum(rows,[]),f,m,range(2,len(f)) if roundside else ())
 def box(self,p,size,m,e=.002,rot=I,ch=0):
  a,h,d=[u/2 for u in size];e=min(e,a*.32,h*.32,d*.42)
  def row(z,w):
   x=a-w;y=h-w
   t=min(max(e*.78,ch-w*.5),x*.8,y*.8)
   pts=[(-x,-y),(x,-y),(x,y),(-x,y)] if not t else [(-x+t,-y),(x-t,-y),(x,-y+t),(x,y-t),(x-t,y),(-x+t,y),(-x,y-t),(-x,-y+t)]
   return [V(p)+rot@V((u,v,z)) for u,v in pts]
  self.loft([row(-d,e),row(-d+e,0),row(d-e,0),row(d,e)] if e else [row(-d,0),row(d,0)],m)
 def tube(self,a,q,r,m,n=20,r2=None):
  a=V(a);q=V(q);t=(q-a).to_track_quat('Z','Y')
  self.loft([[p+t@V((rad*cos(i*tau/n),rad*sin(i*tau/n),0)) for i in range(n)] for p,rad in [(a,r),(q,r2 or r)]],m,n>8)
 def disk(self,x,y,z,r,h,m,n=32,r2=None):
  self.tube((x,y,z),(x,y,z+h),r,m,n,r2)
 def cable(self,points,r,m=wire,n=12,curve=True):
  pts=list(map(V,points))
  if curve:
   pp=[pts[0]]
   for i,t in enumerate(pts[1:-1],1):
    l=min(r*3,(t-pts[i-1]).length*.42,(t-pts[i+1]).length*.42)
    a=t+(pts[i-1]-t).normalized()*l;d=t+(pts[i+1]-t).normalized()*l
    for j in range(6):
     u=j/5;pp.append(a*(1-u)**2+t*(2*u*(1-u))+d*u*u)
   pts=pp+[pts[-1]]
  rows=[];u=None
  for i,p in enumerate(pts):
   w=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
   if u is None:u=w.orthogonal()
   v=w.cross(u).normalized();u=v.cross(w)
   rows.append([p+r*(u*cos(tau*j/n)+v*sin(tau*j/n)) for j in range(n)])
  self.loft(rows,m,True)
 def bolt(self,x,y,z,r=.009):
  self.disk(x,y,z-.001,r*1.26,r*.39,black,12)
  self.disk(x,y,z+r*.27,r,r*.54,steel,6)
  self.disk(x,y,z+r*.79,r*.48,r*.05,wire,6)
 def text(self,txt,p,h,m=label,w=1,rot=I):
  d=b.data.curves.new('Transfer','FONT')
  d.font=font;d.body=txt;d.resolution_u=3;d.align_x='CENTER';d.align_y='CENTER';d.size=h*1.42
  o=b.data.objects.new('Transfer',d)
  self.c.objects.link(o)
  o.parent=self.o;o.matrix_parent_inverse=M.Identity(4)
  o.location=p;o.rotation_euler=rot.to_euler()
  o.scale.x=min(1,w/max(.001,len(txt)*h*.94))
  d.materials.append(m);o.name='B5 • '+txt
 def finish(self):
  self.m.from_pydata(self.v,[],self.f)
  self.m.polygons.foreach_set('material_index',self.ids)
  for i in self.smooth:self.m.polygons[i].use_smooth=True
  self.m.update()
  assert not self.m.validate(),self.o.name
  return self.o
def panel(a,x,y,w,h,d,m=olive,rad=.014):
 a.box((x,y,d*.46),(w,h,d*.95),black,.003,ch=rad)
 a.box((x,y,d),(w-.01,h-.01,.014),m,.002,ch=rad)
 for i in [-1,1]:
  for j in [-1,1]:a.bolt(x+i*(w/2-.021),y+j*(h/2-.021),d+.007,.006)
def selector(a,x,y,z,name,group,knob=False):
 a.disk(x,y,z,.018,.005,black)
 a.disk(x,y,z+.005,.014,.006,steel,6)
 a.text(name,(x,y+.036,z+.001),.0095,label,.071)
 if knob:
  q=a.child(name,(x,y,z+.011),('rotary','Z',-120,120,group))
  for k in range(-3,4):
   t=k*.7
   a.box((x+.025*sin(t),y+.025*cos(t),z+.0006),(.0015,.005,.0009),ink,0,M.Rotation(-t,3,'Z'))
  q.disk(0,0,0,.021,.022,wire)
  for k in range(20):q.disk(.0207*cos(k*pi/10),.0207*sin(k*pi/10),.003,.0014,.017,grey,8)
  q.disk(0,0,.022,.018,.002,grey)
  q.box((0,.012,.024),(.003,.014,.0015),ink,0)
 else:
  q=a.child(name,(x,y,z+.01),('toggle','X',-24,24,group))
  q.disk(0,0,0,.009,.012,black,18,.004)
  q.tube((0,0,.006),(0,.011,.044),.0035,steel,16,.005)
  q.tube((0,.008,.028),(0,.012,.046),.006,grip,18,.007)
  a.disk(x,y-.024,z,.005,.002,black,16)
  a.disk(x,y-.024,z+.002,.0035,.002,status,16)
 q.finish()
def overhead(c):
 # Positive local Y points aft and up. Normal looks down and aft.
 R=frame(-X,V((0,.81,.58643)).normalized())
 a=Part('Tavan • dağıtım ve yangın',c,(0,-2.84,13.093),R)
 a.box((0,0,-.07),(1.245,.37,.14),grey,.012,ch=.056)
 a.box((0,0,-.012),(1.25,.369,.028),black,.006,ch=.04)
 for x in [-.598,-.265,.265,.598]:
  a.cable([(x,-.128,0),(x,-.128,.064),(x,.128,.064),(x,.128,0)],.009,steel)
 for i,(x,group,keys) in enumerate([(-.431,'DC BUS',['BAT 1','BAT 2','APU','LINK','DC TIE','TEST']),(.431,'KABİN',['TELSİZ','FAN','CAM','KABİN','HARİTA','ACİL'])]):
  panel(a,x,0,.302,.318,.015,grey)
  a.text(group,(x,.126,.023),.012,ink)
  for j,n in enumerate(keys):selector(a,x+.086*(j%3-1),.054-.128*(j//3),.022,n,group,i==1 and j in [1,3,4])
 panel(a,0,0,.505,.318,.015,olive)
 for i,x in enumerate([-.168,.168]):
  y=.051
  for z,r,h,m in [(.022,.069,.009,black),(.031,.063,.006,steel),(.037,.061,.008,black),(.045,.054,.001,wire)]:
   a.disk(x,y,z,r,h,m,64)
  for k in range(31):
   t=(k/30-.5)*4.34
   a.box((x+.046*sin(t),y+.046*cos(t),.0467),(.0014,.009 if k%5==0 else .004,.0008),red if k>26 else ink,0,M.Rotation(-t,3,'Z'))
   if k%5==0:a.text(str(k if not i else 4*k),(x+.033*sin(t),y+.033*cos(t),.047),.006,ink)
  a.text(['V DC','A'][i],(x,y-.021,.047),.007)
  q=a.child(['BAT • V','APU • A'][i],(x,y,.048),('needle','Z',-124,124,'DC BUS'))
  q.disk(0,0,0,.006,.003,grip)
  q.box((0,.015,.0015),(.002,.057,.002),ink,0)
  q.o.rotation_euler.z=[-1.7,.49][i];q.finish()
  a.disk(x,y,.053,.054,.002,glass,64)
  for k in range(5):
   t=x+(k-2)*.027
   a.disk(t,-.078,.022,.012,.008,steel,6)
   q=a.child('CB %02d'%(k+i*5+1),(t,-.078,.03),('push','Z',-.006,0,'DC BUS'))
   q.disk(0,0,0,.009,.019,wire,16)
   q.disk(0,0,.019,.008,.002,ink,16)
   q.finish()
  a.text(['CB   /   DC','CB   /   AUX'][i],(x,-.118,.023),.008)
 a.text('YANGIN',(0,.125,.023),.013,yellow)
 for x,n in [(-.045,'GÜÇ'),(.045,'HİD')]:
  selector(a,x,.044,.022,n,'YANGIN')
  a.tube((x-.033,.07,.037),(x+.033,.07,.037),.008,steel)
  for s in (-1,1):a.box((x+s*.03,.07,.03),(.011,.018,.022),black)
  q=a.child('Koruma '+n,(x,.07,.037),('guard','X',-115,0,'YANGIN'))
  q.box((0,-.038,.043),(.057,.082,.009),red,.002,ch=.005)
  for s in [-1,1]:q.box((s*.026,-.038,.021),(.005,.08,.044),red)
  q.box((0,-.063,.048),(.048,.006,.001),ink,0)
  q.finish()
 for i,t in enumerate(['BAKIM','HAZIR']):
  y=-.06-i*.044
  a.box((0,y,.028),(.12,.034,.014),black)
  a.text(t,(0,y,.036),.011,status if i else yellow)
 a.finish()
def glazing(c):
 a=Part('Siper • buz çözücü',c)
 for s in (-1,1):
  x=1.111*s
  a.box((x,-3.895,12.36),(.18,.152,.118),grey,.012,ch=.026)
  for k in range(7):a.box((x+.019*(k-3),-3.889,12.42),(.01,.099,.007),wire,.002)
  for z in [12.515,12.72]:
   a.box((s*1.241,-3.835,z),(.073,.083,.052),black,.006)
  q=a.child('Cam tahliye',(s*1.241,-3.805,12.515),('lever','X',-45,0,'CAM'))
  q.cable([(0,0,0),(0,.075,0),(0,.075,.205),(0,0,.205)],.012,yellow)
  q.tube((0,.075,.037),(0,.075,.168),.014,grip);q.finish()
  # Outside screen: blade parallel to the sloping laminate.
  x=s*1.07
  a.tube((x,-4.018,12.979),(x,-4.19,12.979),.045,black)
  q=a.child('Silecek',(x,-4.183,12.979),('wiper','Y',min(0,83*s),max(0,83*s),'CAM'))
  q.tube((0,.02,0),(0,-.031,0),.029,steel,16)
  q.tube((0,-.016,0),(-.053*s,.01,-.44),.011,grey)
  q.tube((0,-.016,0),(-.033*s,.01,-.44),.007,black)
  q.cable([(-.045*s,.049,-.18),(-.045*s,.005,-.38),(-.045*s,.005,-.49),(-.045*s,.019,-.72)],.009,black)
  q.tube((-.045*s,.071,-.132),(-.045*s,.014,-.802),.012,wire)
  q.finish()
 a.finish()
def lamp(a,x,y,w,h,z):
 a.box((x,y,z),(w,h,.066),grey,.009,ch=.033)
 a.box((x,y,z+.033),(w-.028,h-.027,.019),wire,.004,ch=.022)
 a.box((x,y,z+.044),(w-.056,h-.049,.012),light,.004,ch=.018)
 for i in [-1,0,1]:
  t=y+i*.32*h
  a.cable([(x-w*.44,t,z+.034),(x-w*.42,t,z+.06),(x+w*.42,t,z+.06),(x+w*.44,t,z+.034)],.004,steel)
def air(a,x,y,z):
 for r,h,m in [(.112,.018,wire),(.102,.033,steel),(.094,.042,grey),(.082,.044,wire)]:a.disk(x,y,z,r,h,m,48)
 rotor=a.child('Havalandırma',(x,y,z+.047),('fan','Z',0,360,'HVAC'))
 for i in range(7):
  r=M.Rotation(i*tau/7,3,'Z')
  rotor.box(r@V((0,.045,0)),(.024,.068,.004),grey,.001,r@M.Rotation(.35,3,'Y'),.009)
 rotor.disk(0,0,-.005,.024,.019,steel)
 rotor.finish()
 q=a.child('Menfez',(x,y,z+.066),('vent','Z',-90,90,'HVAC'))
 for i in range(-3,4):q.box((0,i*.021,0),(2*(.083**2-(i*.021)**2)**.5,.006,.02),sage,.001,M.Rotation(.22,3,'X'))
 q.finish()
def structure(c):
 # Only the walking surfaces are raised. The foot control bed remains at 11.53.
 f=Part('Köprü • sökülebilir döşeme',c)
 for i in range(-2,3):
  x=.832*i
  for j in range(5):
   if j>=3 and i>0:continue
   y=-1.527+.873*j
   f.box((x,y,11.507),(.826,.864,.019),grey,.003,ch=.03)
   f.box((x,y,11.516),(.734,.786,.004),black,.001,ch=.025)
   for k in range(-6,7):
    for s in [-1,1]:
     f.box((x+s*.176,y+.055*k,11.518),(.31,.009,.004),grey,.001,M.Rotation(s*.13,3,'Z'))
   for s in [-1,1]:
    for t in [-1,1]:f.bolt(x+s*.385,y+t*.385,11.516,.009)
  if i==1:
   f.box((.712,1.575,11.507),(.571,1.875,.019),grey,.004)
   f.box((1.547,.898,11.507),(1.068,.517,.019),grey,.004)
   for j in range(9):f.box((1.549,.699+j*.05,11.516),(.936,.016,.005),black,.001)
   for j in range(34):f.box((.713,.692+j*.053,11.516),(.489,.016,.005),black,.001)
 for s in [-1,1]:
  x=1.027*s
  f.box((x,-.265,11.52),(.041,2.843,.002),yellow,.0004)
  for k in range(26):f.box((1.438*s,-2.694+k*.047,11.532),(.513,.018,.006),black,.002)
  for x in (1.141,1.736):f.box((x*s,-2.107,11.537),(.042,1.59,.016),grey,.003)
 f.finish()
 a=Part('Köprü • tavan kasetleri',c,(0,0,13.939),frame(-X,Y))
 for j in range(5):
  y=-1.45+j*.884
  for x in [-1.38,0,1.38]:
   a.box((x,y,.033),(1.357,.859,.071),pad,.012,ch=.05)
   a.box((x,y,.068),(1.203,.743,.025),olive,.008,ch=.07)
  for h,w,m in [(.055,.118,black),(.106,.052,grey),(.134,.13,grey)]:
   a.box((0,y-.436,h),(4.48,w,.042 if h>.1 else .09),m,.004)
  for s in [-1,1]:
   if j%2==0:lamp(a,.95*s,y,.19,.687,.113)
   a.box((1.804*s,y,.137),(.342,.884,.154),grey,.01)
   for k in range(4):
    x=s*(1.69+.071*k)
    a.tube((x,y-.444,.229),(x,y+.444,.229),.032,wire if k!=1 else grip)
   a.box((s*1.804,y,.261),(.356,.051,.022),steel,.004)
 for s in [-1,1]:
  a.box((.297*s,.267,.119),(.122,4.454,.111),black,.007)
  for k in range(3):
   x=s*(.257+.04*k)
   a.tube((x,-1.964,.187),(x,2.49,.187),.018,wire if k else olive)
  for i in range(5):a.box((.297*s,-1.51+i*.882,.203),(.144,.048,.013),grey)
 a.finish()
 a=Part('Ön kapsül • kemer',c,(0,-2.942,13.27),frame(-X,Y))
 for x in [-1.45,-.82,0,.82,1.45]:
  a.box((x,0,.018),(.71 if not x else .559,1.748,.052),pad,.006,ch=.043)
 for s in [-1,1]:
  for x in [.735,1.64]:
   a.box((x*s,0,.062),(.117,1.74,.155),grey,.008)
   a.box((x*s,0,.14),(.133,1.75,.022),black,.004)
   for k in range(5):a.bolt(x*s,-.757+k*.371,.151)
  lamp(a,s*1.187,.144,.164,.806,.083)
  a.box((s*.913,-.496,.067),(.254,.446,.103),olive,.01,ch=.05)
  air(a,s*.913,-.496,.122)
  for k in range(4):
   x=s*(.379+.057*k)
   a.cable([(x,.94,-.083),(x,.789,.079),(x,.416,.08),(x,.29,.156)],.023,wire if k!=2 else grey)
  a.box((s*.465,.59,.101),(.253,.053,.038),olive)
  a.box((s*.983,.652,.058),(.188,.121,.072),black,.007)
  a.disk(s*.983,.652,.09,.048,.02,alarm)
 a.box((0,-.802,.114),(3.07,.143,.234),grey,.013,ch=.04)
 a.box((0,-.801,.23),(3.07,.173,.022),black,.005)
 a.finish()
def radio(a):
 panel(a,0,0,1.36,.64,.093,grey)
 for i in range(2):
  y=.134-i*.259
  panel(a,-.148,y,.76,.241,.128,black)
  a.box((-.205,y,.144),(.382,.139,.024),wire,.005)
  a.text(['UHF   352.70','VHF    69.25'][i],(-.205,y,.158),.042,status)
  for k,t in enumerate(['MODE','SQL','VOL']):selector(a,-.463+.556*(k>0)+.084*(k==2),y,.135,t,'COM',True)
  for k in range(5):
   a.box((.305,y+.023*(k-2),.105),(.099,.01,.018),black)
  for s in [-1,1]:a.cable([(-.598,y-.083,.099),(-.598,y-.083,.178),(-.598,y+.083,.178),(-.598,y+.083,.099)],.011,steel)
 a.text('RT  /  507     •     INTERCOM',(-.211,.282,.101),.018)
 for j in [-1,1]:a.box((.498,.145*j,.151),(.118,.074,.116),black,.01)
 a.box((.498,0,.221),(.055,.296,.048),wire,.011)
 for j in [-1,1]:
  a.disk(.498,.145*j,.197,.061,.06,wire,36,.053)
  a.disk(.498,.145*j,.257,.042,.009,grey)
  for k in range(5):a.box((.498,.145*j+.012*(k-2),.266),(.049,.004,.003),black,.0005)
 p=[(.498,-.184,.223),(.498,-.235,.237)]+[(.498+.018*cos(i*.53),-.248-.00061*i,.237+.018*sin(i*.53)) for i in range(171)]+[(.486,-.374,.23),(.425,-.401,.213),(.39,-.373,.164),(.39,-.232,.103)]
 a.cable(p,.005,wire,10,False)
 # Headset and sprung hook
 a.cable([(.017,.447,.011),(.017,.447,.226),(.017,.487,.226)],.012,steel)
 for d in (.116,.153):
  a.cable([(.017+.156*cos(t*pi/24),.301+.168*sin(t*pi/24),d) for t in range(25)],.012,wire)
 for s in [-1,1]:
  a.tube((.017+s*.112,.294,.135),(.017+s*.192,.294,.135),.069,olive,36)
  a.tube((.017+s*.091,.294,.135),(.017+s*.119,.294,.135),.073,wire,36)
  a.box((.017+s*.154,.366,.135),(.026,.134,.057),grey,.006)
 a.cable([(-.174,.296,.157),(-.189,.224,.242),(-.103,.218,.331),(-.02,.275,.353)],.005,wire)
 a.box((-.011,.275,.353),(.053,.024,.022),wire,.004)
def chart(a):
 panel(a,0,0,1.451,.805,.087,olive)
 a.box((0,.003,.098),(1.296,.684,.028),black,.007)
 a.box((0,.003,.115),(1.231,.618,.008),wire,.002)
 for i in range(-5,6):a.box((.1*i,0,.12),(.001,.583,.001),grey,0)
 for i in range(-2,3):a.box((0,.1*i,.12),(1.19,.001,.001),grey,0)
 for k in range(7):
  a.cable([(-.59+.037*j,-.132+.037*k+.053*sin(j*.41+.07*k)+.061*sin(j*.69+.21*k),.121) for j in range(33)],.0015,olive,6,False)
 path=[(-.504,-.188,.123),(-.36,.071,.123),(-.16,.182,.123),(.144,.037,.123),(.38,-.12,.123),(.565,-.064,.123)]
 a.cable(path,.003,yellow,8,False)
 for i,(x,y,z) in enumerate(path):
  a.disk(x,y,z,.012,.003,status,16)
  a.text('%02d'%(i+1),(x,y+.039,z),.018,ink)
 a.text('ROTA   04     /     K 12',(-.396,.264,.122),.022,status)
 a.text('2 km    |——|',(.45,-.26,.122),.018,status)
 for s in [-1,1]:
  for j in [-1,1]:selector(a,.675*s,j*.236,.094,'PAN' if j<0 else 'ZOOM','NAV',True)
def wall(c,s):
 a=Part('Köprü • '+('Seyir' if s>0 else 'İletişim'),c,(s*2.244,-.405,12.68),frame(-s*Y,Z))
 for j in range(-1,2):
  x=.844*j
  a.box((x,0,.019),(.833,2.273,.042),pad,.008,ch=.04)
  for y in [-.664,.462]:panel(a,x,y,.806,.968,.049,olive if j else sage)
 for j in range(-2,2):
  x=(j+.5)*.844
  a.box((x,0,.056),(.068,2.337,.114),grey,.005)
  a.box((x,0,.114),(.099,2.331,.014),black,.003)
 for i in range(4):
  y=.827+.047*i
  a.cable([(-1.686,y,.169),(-1.515,y,.169),(1.361,y,.169),(1.361,1.139,.169)],.021,wire if i else grip)
 for x in [-1.177,-.652,0,.652,1.177]:
  a.box((x,.89,.127),(.05,.234,.143),grey,.004)
 a.box((0,.19,.122),(1.666,.988,.16),grey,.009,ch=.084)
 q=Part('Konsol • NAV' if s>0 else 'Konsol • COM',c,(s*2.049,-.405,12.87),frame(-s*Y,Z))
 (chart if s>0 else radio)(q)
 q.finish()
 a.box((0,-.357,.332),(1.747,.091,.671),black,.013,ch=.076)
 a.box((0,-.303,.34),(1.702,.028,.617),grey,.009,ch=.043)
 a.box((0,-.339,.661),(1.516,.012,.027),grip)
 for i in [-1,1]:
  x=.414*i
  panel(a,x,-.777,.81,.713,.324)
  a.cable([(x-.131,-.568,.332),(x-.131,-.568,.401),(x+.131,-.568,.401),(x+.131,-.568,.332)],.015,steel)
  a.text('TK   0'+str(i+2),(x,-.787,.334),.042,ink)
  a.cable([(i*.836,-.322,.581),(i*.836,-.92,.151)],.027,grey)
  x=1.052*i
  air(a,x,.524,.059)
  a.cable([(x,-.421,.054),(x,-.421,.218),(x,.285,.218),(x,.285,.054)],.019,yellow)
  a.tube((x,-.322,.218),(x,.186,.218),.022,grip)
  panel(a,x,-.785,.322,.496,.104,grey)
  for j in range(8):a.box((x,-.632-.039*j,.115),(.247,.017,.018),black,.002,M.Rotation(.38,3,'X'))
 if s>0:
  a.box((.21,-.281,.476),(.365,.008,.249),paper,.001)
  a.box((.21,-.275,.476),(.003,.002,.249),grey,0)
  for i in [-1,1]:
   a.box((.21+i*.087,-.275,.391),(.131,.002,.023),red,0)
   for k in range(9):a.box((.21+i*.087,-.275,.422+.018*k),(.121-.01*(k%3),.001,.004),grey,0)
  a.tube((-.08,-.272,.38),(-.164,-.272,.553),.007,yellow)
  # Pilot's vacuum flask in a bolted retaining cup beside the chart.
  x=-.584
  for y,h,r,r2,m in [(-.292,.008,.067,.067,steel),(-.284,.046,.054,.054,black),(-.238,.163,.046,.046,olive),(-.075,.024,.046,.034,steel),(-.051,.009,.034,.034,wire),(-.042,.048,.042,.044,grip),(.006,.005,.044,.039,steel)]:
   a.tube((x,y,.455),(x,y+h,.455),r,m,40,r2)
  for i in range(5):
   y=-.039+.009*i
   a.tube((x,y,.455),(x,y+.003,.455),.045,wire,40)
  a.cable([(x-.041,-.104,.455),(x-.087,-.104,.455),(x-.087,-.204,.455),(x-.041,-.204,.455)],.007,steel)
  a.text('05',(x,-.138,.502),.022,ink)
 a.finish()
 # Forward shoulder bays
 a=Part('Ön kapsül • yan taşıyıcı',c,(1.949*s,-2.495,12.414),frame(-s*Y,Z))
 a.box((0,0,.02),(1.257,1.709,.069),pad,.009,ch=.086)
 for i in [-1,1]:
  x=i*.289
  panel(a,x,.142,.539,1.161,.078,olive)
  panel(a,x,-.622,.552,.305,.119,grey)
  for k in range(6):a.box((x,-.694+k*.028,.128),(.381,.012,.02),black,.002)
  for v in [0,1,2]:a.bolt(x,.556-v*.403,.087)
 for i in [-1,0,1]:
  x=i*.573
  a.box((x,0,.089),(.065,1.721,.177),grey,.007)
  a.box((x,0,.18),(.095,1.721,.022),black,.004)
  a.cable([(x,.52,.179),(x,.52,.275),(x,-.183,.275),(x,-.183,.179)],.017,grip)
 for k in range(4):
  y=-.422+k*.051
  a.cable([(-.61,y,.221),(.61,y,.221),(.61,.771,.163)],.021,wire if k!=2 else grey)
 a.box((.534,.586,.219),(.19,.366,.166),grey,.01)
 for x in [-.501,-.125,.329]:a.box((x,-.346,.174),(.037,.238,.159),olive,.004)
 air(a,-.297,.25,.086)
 a.text('BLEED  /  0'+str(s+2),(-.297,.451,.087),.024,ink)
 a.finish()
def aft(c):
 a=Part('Kıç perde • tahliye',c,(0,2.559,12.658),frame(X,Z))
 for j in range(3):
  x=-1.661+j*1.049
  a.box((x,0,.037),(1.034,2.275,.082),pad,.012,ch=.081)
  panel(a,x,.164,.939,1.777,.096,olive,.062)
  a.box((x-.517,0,.091),(.104,2.367,.193),grey,.01)
  a.box((x-.517,0,.192),(.138,2.372,.023),black,.005)
  panel(a,x,-.914,.957,.36,.126,grey)
  for k in range(8):a.box((x,-1.024+.032*k,.138),(.714,.015,.023),black)
 a.box((.926,0,.089),(.104,2.369,.189),grey,.009)
 for k in range(4):a.tube((-2.214,.722+.059*k,.225),(.954,.722+.059*k,.225),.026,wire if k else steel)
 for x in [-2.145,-1.135,-.095,.947]:a.box((x,.809,.228),(.044,.261,.053),grey)
 a.box((.394,.446,.138),(.768,.32,.085),black,.01,ch=.034)
 a.text('TAHLİYE   ›',(.384,.497,.183),.067,label)
 a.text('01   KİLİDİ AÇ    /    02   İN',(.398,.373,.183),.024,ink)
 a.box((.407,.615,.148),(.588,.047,.057),alarm,.007)
 # Retained fire bottle, collar, safety pin, hose, nozzle and service card
 x=.356
 a.box((x,-.246,.147),(.333,.784,.101),grey,.012)
 for z,r,r2,h,m in [(-.656,.111,.124,.035,black),(-.621,.115,.115,.506,red),(-.116,.115,.101,.041,red),(-.075,.101,.046,.044,red),(-.031,.046,.031,.012,red),(-.019,.033,.033,.075,grip)]:
  a.tube((x,z,.299),(x,z+h,.299),r,m,36,r2)
 for y in [-.548,-.208]:
  a.tube((x,y,.299),(x,y+.044,.299),.119,steel,40)
  a.box((x,y+.022,.422),(.08,.032,.024),black)
 a.box((x,-.353,.414),(.131,.165,.01),paper)
 a.text('KKT',(x,-.33,.42),.038,red)
 a.text('05 - B',(x,-.391,.42),.02,black)
 for i in [0,1]:a.tube((x,.044,.303),(x-.155,.03+i*.065,.308),.014,black)
 a.cable([(x,.028,.302),(x+.17,.169,.311),(x+.21,.03,.293),(x+.187,-.253,.281)],.014)
 a.tube((x+.187,-.238,.281),(x+.187,-.402,.281),.019,black,20,.034)
 a.disk(x,.028,.314,.031,.038,steel);a.disk(x,.028,.352,.026,.003,ink)
 panel(a,-.603,.184,.623,.54,.294,sage)
 for w,h in [(.235,.065),(.065,.236)]:a.box((-.603,.215,.303),(w,h,.004),ink,0)
 a.text('İLK YARDIM',(-.603,.011,.303),.029,ink)
 for x in [-.827,-.379]:a.box((x,-.072,.317),(.046,.095,.026),steel)
 for j in [0,1]:
  y=-.283-j*.263
  panel(a,-.609,y,.848,.247,.331,grey)
  a.cable([(-.722,y,.337),(-.722,y,.4),(-.498,y,.4),(-.498,y,.337)],.012,grip)
  a.text(['TAKIM','YEDEK'][j],(-.895,y,.341),.024)
 a.tube((-.221,.039,.179),(-.221,.369,.179),.035,wire)
 for y in [.079,.274]:a.box((-.221,y,.157),(.083,.039,.12),olive)
 a.tube((-.221,.369,.179),(-.221,.425,.179),.036,grey,32,.061)
 a.tube((-.221,.425,.179),(-.221,.451,.179),.061,grip,32)
 a.tube((-.221,.451,.179),(-.221,.453,.179),.052,ink,32)
 for j in [-1,1]:
  x=-1.661+.215*j
  panel(a,x,-.031,.413,1.335,.307,grey)
  for i in range(6):a.box((x,.375+i*.026,.317),(.222,.011,.017),black)
  a.text('E - 0'+str(j+2),(x,.238,.317),.042)
  a.cable([(x-.082,-.016,.311),(x-.082,-.016,.391),(x+.082,-.016,.391),(x+.082,-.016,.311)],.014,steel)
  for i in [-1,1]:a.box((x+.202*j,i*.45,.313),(.046,.117,.033),grip)
 a.finish()
def build():
 for o in list(b.data.collections['03   /   Köprü'].objects):
  if o.name.startswith(('Kabin ışığı','Harita','Telsiz','Tabla','Veri')):b.data.objects.remove(o,do_unlink=True)
 c=col('11 • Kabin')
 overhead(col('12 • Üst panel'))
 glazing(c);structure(c);aft(c)
 for s in (-1,1):wall(c,s)
 service(c)
 b.context.view_layer.update()
def service(c):
 for s in [-1,1]:
  # Raised terminal boxes with conduit entering cable trunk above the rear access.
  a=Part('Kıç • bağlantı bloğu',c,(s*2.244,1.674,12.686),frame(-s*Y,Z))
  panel(a,0,.718,1.617,.668,.077,grey)
  for j in range(5):
   x=s*(.026+j*.057)
   a.cable([(x,.433,.116),(x,.806,.117),(s*.371,.806+.046*j,.128),(s*.874,.806+.046*j,.148)],.019,wire if j<3 else grip)
  panel(a,-.027,.552,.627,.318,.196)
  a.text('JT - 4'+str(s+4),(-.027,.552,.204),.044,ink)
  for x in [-.609,.579]:
   a.box((x,.749,.122),(.067,.574,.117),olive)
  if s<0:
   for j in range(2):
    x=-.376+j*.72
    panel(a,x,-.357,.706,1.343,.214,grey)
    for y in [.098,-.297,-.681]:
     panel(a,x,y,.591,.324,.263,olive)
     for k in range(5):
      u=x-.189+k*.094
      a.disk(u,y,.27,.029,.021,black)
      a.disk(u,y,.291,.017,.008,steel,8)
     a.text('BUS    /    '+str(j+1),(x,y+.084,.272),.024,ink)
    a.cable([(x-.233,-.787,.27),(x-.233,-.787,.365),(x+.233,-.787,.365),(x+.233,-.787,.27)],.016,steel)
  a.finish()
 # A pocket, blank inspection label, and spare grease pencil on the pilot side.
 a=Part('Hızlı başvuru',c,(1.055,-3.665,12.208),front)
 a.box((0,0,0),(.181,.299,.082),grey,.008,ch=.022)
 a.box((0,.037,.043),(.16,.226,.014),paper)
 a.text('GFT  05',(0,.117,.051),.023,black)
 for k,t in enumerate(['BAT   /   APU','BASINÇ','KÖPRÜ','DENGE']):
  a.text(t,(0,.076-.026*k,.051),.011,black)
 a.box((0,-.075,.061),(.181,.132,.027),olive,.008,ch=.019)
 a.text('LISTE',(0,-.062,.076),.016)
 for s in [-1,1]:a.bolt(s*.059,-.106,.075)
 a.box((0,0,-.149),(.056,.166,.245),black,.006)
 a.finish()
