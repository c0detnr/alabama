"""GAFTI-5 V5 / sealed plant and boarding equipment. Local facades face +Y."""
import bpy
from mathutils import Vector as V, Matrix
from math import cos,sin,pi,tau
X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
def palette():
    global G,D,B,S,T,A,R,W,C,F,L,H,E,J,Glass
    def p(name,c,m=.44,r=.45,e=0):
        mat=bpy.data.materials.new('M5 '+name);mat.use_nodes=True
        shader=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        mat.diffuse_color=(*c,1)
        for k,v in [('Base Color',(*c,1)),('Roughness',r),('Metallic',m),('Emission Color',(*c,1)),('Emission Strength',e)]:shader.inputs[k].default_value=v
        return mat
    G=p('Enamel',(.16,.183,.117)); D=p('Gunmetal',(.067,.082,.081)); B=p('Rubber',(.014,.017,.017),0,.68)
    S=p('Steel',(.34,.35,.315),.79,.31); T=p('Forged steel',(.13,.14,.138),.78,.41)
    A=p('Ochre',(.62,.33,.056)); R=p('Oxide',(.39,.044,.022)); W=p('Stencil',(.75,.716,.556),.1)
    C=p('Supply',(.06,.192,.223)); F=p('Insulation',(.302,.326,.312),.5,.52)
    L=p('Lamp',(.83,.94,1),.06,.35,3); H=p('Red',(.95,.064,.012),.1,.4,1.4)
    E=p('Status',(.24,.84,.51),.1,.4,1.2); J=p('Display',(.51,.84,.79),0,.49,1.05)
    Glass=p('Gauge glass',(.76,.83,.80),.0,.18)
    Glass.diffuse_color=(.76,.83,.80,.059)
    next(n for n in Glass.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Alpha'].default_value=.059
def group(name):
    global collection
    collection=bpy.data.collections.new('M5 '+name)
    bpy.context.scene.collection.children.link(collection)
def attach(o,matrix,parent):
    collection.objects.link(o);o.parent=parent or hull
    o.matrix_parent_inverse=(parent.matrix_world if parent else hull.matrix_world).inverted()
    o.matrix_basis=matrix
    o.matrix_world=matrix
    return o
class Fabrication:
    def __init__(self,origin=(0,0,0),angle=0):
        self.tr=Matrix.Translation(origin)@Matrix.Rotation(angle,4,'Z')
        self.v=[];self.f=[];self.mat=[];self.smooth=[];self.labels=[]
    def face(self,ids,m,sm=False):
        self.f.append(ids);self.mat.append(m);self.smooth.append(sm)
    def skin(self,rings,m,smooth=False,caps=True):
        n=len(rings[0]);a=len(self.v)
        if caps:self.face(list(range(a+n-1,a-1,-1)),m)
        for i,ring in enumerate(rings):
            self.v.extend(ring)
            if i:
                for j in range(n):
                    k=(j+1)%n
                    self.face((a+j,a+k,a+n+k,a+n+j),m,smooth)
                a+=n
        if caps:self.face(list(range(a,a+n)),m)
    def box(self,x,y,z,w,d,h,m,c=0,b=0):
        # 8-sided slab in XZ, optional machined shoulder on each face
        def section(y,t):
            u=w*.5-t;v=h*.5-t;k=max(.0001,c-t*.6)
            if not c: return [(x+i*u,y,z+j*v) for i,j in [(-1,-1),(-1,1),(1,1),(1,-1)]]
            return [(x+i,y,z+j) for i,j in [(-u,-v+k),(-u,v-k),(-u+k,v),(u-k,v),(u,v-k),(u,-v+k),(u-k,-v),(-u+k,-v)]]
        self.skin([section(y-d/2,b)]+([section(y-d/2+b,0),section(y+d/2-b,0)] if b else [])+[section(y+d/2,b)],m)
    def lathe(self,p,axis,profile,m,n=32,caps=True):
        a=axis.normalized();u=a.orthogonal().normalized();v=a.cross(u);p=V(p)
        circle=[u*cos(i*tau/n)+v*sin(i*tau/n) for i in range(n)]
        self.skin([[p+a*l+q*r for q in circle] for l,r in profile],m,n>=12,caps)
    def rod(self,a,b,r,m,n=24):
        vec=V(b)-V(a)
        self.lathe(a,vec,[(0,r),(vec.length,r)],m,n)
    def pin(self,x,y,z,r,d,m,n=32):
        self.rod((x,y,z),(x,y+d,z),r,m,n)
    def caps(self,x,y,z,w,h,r=.014):
        for i in (-1,1):
            for j in (-1,1):
                self.pin(x+i*w/2,y,z+j*h/2,r*1.34,.003,T,16)
                self.pin(x+i*w/2,y+.003,z+j*h/2,r,.009,S,6)
    def pipe(self,points,r,m,bend=.15,n=16):
        pts=list(map(V,points)); path=[pts[0]]
        for a,b,c in zip(pts,pts[1:],pts[2:]):
            k=min(bend,(b-a).length*.49,(c-b).length*.49)
            p=b+(a-b).normalized()*k;q=b+(c-b).normalized()*k
            for i in range(9):
                t=i/8;path.append((1-t)**2*p+2*t*(1-t)*b+t*t*q)
        path.append(pts[-1]);rings=[];prev=None
        for i,p in enumerate(path):
            tang=(path[min(i+1,len(path)-1)]-path[max(0,i-1)]).normalized()
            u=prev.rotation_difference(tang)@u if prev is not None else tang.orthogonal().normalized()
            v=tang.cross(u);prev=tang
            rings.append([p+r*(u*cos(j*tau/n)+v*sin(j*tau/n)) for j in range(n)])
        self.skin(rings,m,True)
    def text(self,t,x,y,z,h,m=None,reverse=False):
        self.labels.append((t,x,y,z,h,m or W,reverse))
    def finish(self,name,origin=(0,0,0),movement=None,parent=None):
        me=bpy.data.meshes.new('M5 '+name);origin=V(origin)
        me.from_pydata([V(v)-origin for v in self.v],[],self.f)
        mats=list(dict.fromkeys(self.mat))
        for m in mats:me.materials.append(m)
        me.polygons.foreach_set('material_index',[mats.index(m) for m in self.mat])
        me.polygons.foreach_set('use_smooth',self.smooth);me.update()
        o=attach(bpy.data.objects.new(me.name,me),self.tr@Matrix.Translation(origin),parent)
        if movement:
            kind,axis,low,high=movement
            for k,v in dict(interaction_id=o.name,system=collection.name,control_type=kind,axis=axis,min=low,max=high).items():o[k]=v
        for t,x,y,z,h,m,rev in self.labels:
            f=bpy.data.curves.new('M5 marking','FONT');f.body=t;f.size=h;f.align_x='CENTER';f.align_y='CENTER';f.resolution_u=3;f.materials.append(m)
            tr=self.tr@Matrix.Translation((x,y,z))@Matrix.Rotation(0 if rev else pi,4,'Z')@Matrix.Rotation(pi/2,4,'X')
            attach(bpy.data.objects.new('M5 · '+t,f),tr,o)
        return o
    def sub(self):
        a=Fabrication();a.tr=self.tr;return a
    def wheel(self,x,y,z,r,m):
        self.lathe((x,y,z),Y,[(0,.047),(.018,.049),(.024,.023),(.082,.021),(.094,.016)],T)
        a=self.sub()
        a.pipe([(x+r*cos(i*tau/32),y+.10,z+r*sin(i*tau/32)) for i in range(33)],.012,m,.008,10)
        for i in range(4):
            t=i*pi/2+.36;a.rod((x,y+.10,z),(x+r*cos(t),y+.10,z+r*sin(t)),.009,m,12)
        a.pin(x,y+.08,z,.029,.04,m);a.pin(x,y+.12,z,.017,.01,S,6)
        a.finish('Handwheel',(x,y+.1,z),('valve','Y',-180,180))
    def gauge(self,x,y,z,t,v,angle=.79,parent=None):
        self.lathe((x,y,z),Y,[(0,.087),(.04,.087),(.045,.083),(.048,.083),(.055,.079)],T,64)
        self.pin(x,y+.055,z,.075,.006,S,64);self.pin(x,y+.061,z,.068,.001,W,64)
        for i in range(41):
            u=V((sin(-2.3+.115*i),0,cos(-2.3+.115*i)));c=V((x,y+.063,z))
            self.rod(c+u*(.05 if i%5 else .044),c+u*.058,.001 if i%5 else .002,R if i>33 else B,6)
        self.lathe((x,y+.062,z),Y,[(0,.075),(.012,.075),(.014,.073),(.014,.068),(.0,.068),(0,.075)],T,48,False)
        self.pin(x,y+.072,z,.068,.001,Glass,48)
        self.text(t,x,y+.064,z-.021,.016,B);self.text(v,x,y+.064,z-.038,.014,B)
        a=self.sub();a.pin(x,y+.064,z,.009,.007,B)
        a.rod((x,y+.067,z),(x+.051*sin(angle),y+.067,z+.051*cos(angle)),.0026,R,8)
        a.finish('Needle '+t,(x,y+.067,z),('needle','Y',-165,72),parent)
    def button(self,x,y,z,t,m,parent=None):
        self.pin(x,y,z,.026,.011,S);self.pin(x,y+.011,z,.023,.006,B)
        a=self.sub();a.pin(x,y+.015,z,.019,.011,m)
        a.finish(t,(x,y+.015,z),('button','Y',-.006,0),parent)
        self.text(t,x,y+.002,z-.052,.021)
    def stripes(self,x,y,z,w,h):
        self.box(x,y,z,w,.006,h,A)
        for i in range(int(w/(h*2))-1):
            a=x-w/2+i*h*2
            self.skin([[(a+u*h,d,z+v*h)for u,v in [(0,-.5),(1,.5),(2,.5),(1,-.5)]]for d in [y+.003,y+.004]],D)

def core():
    group('01 • Güç kaseti')
    a=Fabrication((0,-1.34,0))
    a.box(0,-.305,10.04,2.11,.61,2.18,D,.24,.071)
    a.box(0,-.042,10.05,2.00,.12,2.06,S,.18,.027)
    a.box(0,.011,10.05,1.94,.074,2.00,B,.165,.015)
    a.box(0,-.135,9.03,2,.44,.20,T,.04,.018)
    for s in (-1,1):
        x=s*.817
        a.box(x,.039,10.04,.268,.214,2.11,G,.11,.025)
        a.box(x,.144,10.03,.157,.042,1.83,D,.047,.016)
        for z in [9.26,9.78,10.29,10.79]:
            a.box(x,.162,z,.224,.076,.213,T,.042,.013);a.caps(x,.20,z,.144,.126,.017)
        a.pipe([(s*1.11,-.12,9.53),(s*1.11,.22,9.53),(s*1.11,.22,10.83),(s*.91,.22,10.83),(s*.91,.005,10.83)],.042,A)
        a.rod((s*1.11,-.12,9.53),(s*.86,-.12,9.53),.043,T)
        for z in (9.32,10.57):
            a.lathe((s*.698,.19,z),Z,[(-.17,.054),(-.131,.065),(.133,.065),(.168,.053)],S)
            a.box(s*.75,.155,z,.14,.11,.28,T,.024,.014)
    # Containment inspection door, captive dogs and physical viewport
    a.box(0,.07,10.02,1.36,.08,1.85,T,.13,.025)
    b=a.sub()
    b.box(0,.147,10.02,1.30,.134,1.79,G,.14,.026)
    b.box(0,.207,10.02,1.21,.038,1.67,D,.11,.01)
    b.box(0,.232,10.02,1.177,.034,1.638,G,.106,.009)
    b.box(0,.271,10.70,.91,.069,.178,D,.026,.012)
    b.caps(0,.306,10.70,.827,.103)
    b.text('03   /   KORUMA',0,.308,10.704,.087)
    for s in (-1,1):
        for z in [9.32,10.57]:
            b.box(.556*s,.202,z,.31,.097,.156,T,.023,.01)
            b.pin(.49*s,.249,z,.055,.021,S);b.pin(.49*s,.27,z,.032,.021,D,6)
    b.stripes(0,.253,9.285,.714,.056)
    b.lathe((0,.244,10.34),Y,[(0,.212),(.026,.222),(.064,.221),(.077,.202)],T,64)
    b.pin(0,.32,10.34,.169,.012,S,64);b.pin(0,.332,10.34,.155,.003,B,64)
    b.pin(0,.335,10.34,.135,.002,A,64)
    for i in range(3):
        ang=i*tau/3+pi/3
        b.skin([[(r*sin(ang+q*.10472),d,10.34+r*cos(ang+q*.10472)) for r,seq in [(.112,range(-5,6)),(.039,range(5,-6,-1))] for q in seq] for d in [.337,.339]],B)
    b.pin(0,.337,10.34,.026,.003,B)
    for i in range(12):b.pin(.19*sin(i*tau/12),.321,10.34+.19*cos(i*tau/12),.013,.011,S,6)
    b.text('IZOLE  ETMEDEN  ACMA',0,.252,10.045,.052)
    for j in range(6):
        b.box(0,.258,9.42+.046*j,.616,.044,.029,D,.01,.006)
        b.box(0,.278,9.432+.046*j,.656,.041,.013,T,.004)
    for x in (-.464,.464):
        b.pipe([(x,.22,9.57),(x,.346,9.57),(x,.346,10.24),(x,.22,10.24)],.019,S,.061)
        for z in (9.57,10.24): b.pin(x,.245,z,.039,.032,T)
    b.finish('Containment',(.698,.19,10.02),('door','Z',-85,0))
    # Hinge-side local data station is supported by a pedestal on the shell frame
    p=a.sub()
    p.box(-1.019,.10,10.112,.16,.30,.44,G,.034,.02)
    p.box(-1.019,.272,10.112,.534,.16,.862,T,.069,.028)
    p.box(-1.019,.35,10.112,.49,.037,.819,D,.047,.01)
    p.caps(-1.019,.369,10.112,.417,.734,.012)
    p.text('KONTROL  /  P-03',-1.019,.37,10.435,.037)
    p.gauge(-1.12,.369,10.266,'TEMP','°C');p.gauge(-.915,.369,10.266,'BUS','A',-.5)
    p.box(-1.019,.376,10.019,.398,.042,.248,T,.023,.008)
    p.box(-1.019,.397,10.019,.366,.01,.218,B,.01)
    for i,t in enumerate(['  DEVRE    01      HAZIR','  GUC              64 %','  SOGUTMA      081 C','  BASINC      6.2 bar']):
        p.text(t,-1.022,.403,10.088-i*.046,.026,J)
    for i,t in enumerate(['TEST','ONAY','IZOLE']):p.button(-.902-i*.116,.369,9.811,t,[W,E,R][i])
    for i in range(3):
        x=-.935-i*.077
        p.rod((x,.27,9.61),(x,.27,9.72),.033,S,8)
        p.pipe([(x,.27,9.67),(x,.27,9.12),(x,-.137,9.12),(x,-.137,9.0)],.025,B)
    p.finish('Local panel')
    a.finish('Core cradles')

def circuits():
    group('02 • Elektrik')
    a=Fabrication((-1.67,0,0),-pi/2)
    for k in range(3):
        x=1.145-.847*k
        a.box(x,-.252,10.024,.84,.523,2.126,G,.057,.019)
        a.box(x,.019,10.025,.803,.036,2.003,B,.025,.012)
        a.box(x,.035,10.021,.77,.022,1.964,D,.024,.007)
        a.box(x,.055,10.856,.69,.047,.171,T,.023,.006)
        a.text(['05    /    DC BUS','06    /    ROLE','07    /    AKU'][k],x,.08,10.858,.059)
        a.caps(x,.079,10.856,.619,.095,.01)
        for z in [9.185,9.60,10.061,10.644]:
            a.box(x+.377,.048,z,.096,.059,.127,T,.01,.006)
            a.rod((x+.38,.075,z-.08),(x+.38,.075,z+.08),.026,S)
        carrier=attach(bpy.data.objects.new('M5 Hinge %02d'%(k+5),None),a.tr@Matrix.Translation((x+.38,.075,10)),None)
        carrier.empty_display_size=.022
        for key,value in dict(interaction_id=carrier.name,control_type='door',system=collection.name,axis='Z',min=-57,max=0).items():carrier[key]=value
        b=a.sub()
        b.box(x,.074,9.923,.733,.063,1.531,G,.043,.014)
        b.caps(x,.106,9.923,.634,1.43)
        if k==0:
            b.gauge(x+.129,.105,10.499,'DC','V',.79,carrier);b.gauge(x-.129,.105,10.499,'BUS','A',-.47,carrier)
            for j in range(3):
                z=10.219-j*.239
                b.box(x,.109,z,.536,.059,.168,B,.018,.01)
                for i in range(7):
                    u=x+.213-i*.071
                    b.box(u,.15,z,.064,.047,.142,F,.007,.003)
                    b.box(u,.175,z+.05,.039,.008,.011,R if i==4 else D)
                    c=a.sub();c.box(u,.199,z,.052,.06,.026,D,.004,.005)
                    c.finish('Breaker %d.%d'%(j+1,i+1),(u,.176,z),('breaker','X',-37,37),carrier)
        elif k==1:
            for j in range(3):
                z=10.505-.335*j
                b.box(x,.124,z,.54,.107,.268,D,.019,.014)
                b.caps(x,.178,z,.483,.202,.009)
                for i in range(8):
                    u=x+.181-i*.052
                    b.pin(u,.18,z+.056,.013,.009,E if i<4 else B)
                    b.pin(u,.18,z-.055,.021,.053,S,6)
                    b.pipe([(u,.233,z-.055),(u,.32,z-.055),(u,.32,z-.184),(u,.097,z-.184)],.012,B,.044,10)
        else:
            for j in range(4):
                z=10.456-j*.248
                b.box(x,.126,z,.543,.13,.22,D,.025,.013)
                b.pipe([(x-.121,.185,z),(x-.121,.265,z),(x+.121,.265,z),(x+.121,.185,z)],.014,S,.033)
                b.pin(x+.209,.191,z,.021,.012,E)
                b.text('BATT / 0%d'%(j+1),x,.192,z+.058,.028)
        for i in range(6):b.box(x,.123,9.284+i*.043,.451,.043,.024,T,.006,.004)
        b.pipe([(x-.293,.097,9.73),(x-.293,.195,9.73),(x-.293,.195,10.102),(x-.293,.097,10.102)],.013,S,.042)
        door=b.finish('Bay %02d'%(k+5),(x+.38,.075,10),parent=carrier)
        for kid in list(carrier.children):
            if kid==door:continue
            kid.parent=door
        door.parent=hull
        door.matrix_parent_inverse=hull.matrix_world.inverted()
        for key in carrier.keys():door[key]=carrier[key]
        door['interaction_id']=door.name
        bpy.data.objects.remove(carrier,do_unlink=True)
        a.box(x,-.15,9.023,.76,.394,.24,T,.036,.018)
    a.finish('Power distribution')
    p=Fabrication((-.995,1.316,0))
    p.box(0,-.179,9.947,.68,.414,1.963,G,.078,.028)
    p.box(0,-.179,8.984,.633,.381,.165,T,.031,.011)
    p.box(0,.04,10.111,.605,.056,1.429,T,.061,.009)
    p.box(0,.078,10.115,.571,.056,1.387,D,.053,.009)
    p.caps(0,.106,10.115,.49,1.29)
    p.text('01   BATARYA',0,.107,10.669,.066)
    p.gauge(.13,.106,10.463,'AKU','V')
    for i,t in enumerate(['ANA','YEDEK','TEST']):
        p.pin(-.183,.106,10.53-.068*i,.024,.023,E if not i else B)
        p.text(t,-.083,.108,10.53-.068*i,.026)
    p.stripes(0,.111,10.305,.432,.039)
    p.box(0,.134,10.098,.415,.094,.337,G,.029,.013)
    p.pin(0,.181,10.079,.116,.036,T);p.pin(0,.217,10.079,.096,.01,A)
    p.text('0',.15,.183,10.079,.042);p.text('I',0,.183,10.226,.042)
    b=p.sub();b.pin(0,.227,10.079,.053,.081,R)
    b.box(0,.284,10.111,.068,.073,.229,R,.028,.01)
    b.finish('Battery master',(0,.23,10.079),('lever','Y',0,90))
    for i,t in enumerate(['ACIL','DEVIR','RESET']):p.button(.149-i*.149,.107,9.768,t,[H,G,W][i])
    p.text('GFT    -    B01    /    24 V',0,.111,9.536,.029)
    for i in range(7):p.box(0,.052,9.082+i*.041,.449,.076,.021,T,.007)
    p.box(0,-.05,10.921,.255,.128,.103,T,.01)
    p.box(0,-.05,10.97,.47,.197,.073,T,.027,.01)
    p.box(0,.04,10.975,.39,.036,.043,H,.013,.006)
    p.finish('Entry isolation')

def coolant():
    group('03 • Soğutma ve hidrolik')
    a=Fabrication((1.73,0,0),pi/2)
    def flange(x,y,z,r):
        a.lathe((x,y,z),Z,[(-.057,r),(-.038,r*1.12),(-.034,r*1.44),(-.006,r*1.44),(0,r*1.32),(.006,r*1.44),(.034,r*1.44),(.038,r*1.12),(.057,r)],S)
        a.lathe((x,y,z),Z,[(-.006,r*1.41),(.006,r*1.41)],B)
        for i in range(10):
            p=x+1.228*r*cos(i*tau/10);q=y+1.228*r*sin(i*tau/10)
            a.rod((p,q,z-.044),(p,q,z+.048),.012,T,6)
    for x in (-1.485,-.991,-.412,.225,.537):
        a.box(x,-.338,9.031,.157,.337,.231,T,.034,.009)
    # Port and return headers, bolted pipe supports
    a.box(-.414,-.438,10.065,2.46,.159,2.231,D,.072,.02)
    for x in [-1.587,-.72,.708]:
        a.box(x,-.327,10.081,.123,.153,2.228,G,.03,.006)
        for z in [9.106,10.887]:
            a.box(x,-.166,z,.15,.452,.136,T,.018,.007)
            a.caps(x,.061,z,.094,.061,.009)
    for x,m in [(-1.385,F),(-.973,C)]:
        a.pipe([(x,-.44,9.231),(x,.222,9.231),(x,.222,10.792),(x,-.437,10.792)],.096,m,.222,32)
        for z in [9.498,10.325,10.582]:flange(x,.222,z,.096)
        for i in range(7):
            z=10.382+.023*i
            a.lathe((x,.222,z),Z,[(0,.097),(.006,.111),(.015,.111),(.022,.097)],T)
        for z in (9.697,10.21):
            a.box(x,-.078,z,.133,.583,.089,G,.017,.008)
            a.lathe((x,.222,z),Z,[(-.031,.099),(-.028,.115),(.028,.115),(.031,.099)],T)
            a.box(x,.222,z,.292,.086,.063,S,.016,.006)
            a.caps(x,.265,z,.255,.021,.009)
        a.lathe((x,.222,9.956),Z,[(-.164,.097),(-.081,.122),(-.04,.14),(.04,.14),(.081,.122),(.164,.097)],G)
        a.pin(x,.306,9.956,.089,.101,T)
        a.wheel(x,.406,9.956,.142,A if m==C else R)
        a.pin(x,.286,10.766,.039,.095,T)
        a.gauge(x,.37,10.766,'P-1' if m==F else 'P-2','bar',.26 if m==F else -.7)
    # Stack of plate cooler and coolant circulation motor
    a.box(-.271,-.073,10.433,.603,.571,.764,C,.056,.018)
    for i in range(18):
        x=-.519+i*.029
        a.box(x,.175,10.433,.023,.162,.70,S,.008,.007)
    for x in (-.563,.019):
        a.box(x,.194,10.433,.071,.223,.813,T,.024,.01)
        for z in (10.121,10.747):a.pin(x,.304,z,.021,.016,S,6)
    a.box(-.271,.268,10.437,.515,.063,.099,D,.012,.003)
    a.text('04   /   ESANJOR',-.271,.301,10.437,.047)
    a.box(-.27,-.071,9.185,.645,.841,.132,G,.04,.015)
    for x in (-.472,-.068):
        a.box(x,-.071,9.023,.096,.722,.219,T,.013,.006)
        a.box(x,-.071,8.941,.144,.808,.067,D,.014,.006)
    a.box(-.27,-.072,9.304,.401,.625,.165,T,.042,.012)
    a.lathe((-.27,-.408,9.591),Y,[(0,.18),(.086,.216),(.506,.216),(.544,.201),(.555,.168),(.619,.168),(.644,.234),(.74,.234),(.751,.212),(.782,.209),(.811,.171)],C,48)
    for i in range(28):
        x=-.27+.216*cos(i*tau/28);z=9.591+.216*sin(i*tau/28)
        a.rod((x,-.334,z),(x,.099,z),.014,T,8)
    for i in range(12):a.pin(-.27+.198*cos(i*tau/12),.36,9.591+.198*sin(i*tau/12),.018,.022,S,6)
    a.pin(-.27,.397,9.591,.127,.034,T)
    a.pin(-.27,.428,9.591,.091,.026,S)
    a.pipe([(-.27,.445,9.591),(-.27,.613,9.591),(-.27,.613,9.997),(-.27,.102,9.997),(-.27,.102,10.177)],.065,C,.147,24)
    flange(-.27,.613,9.799,.065)
    # Two accumulators restrained to hydraulic oil reservoir
    a.box(.412,-.10,9.48,.572,.627,.891,G,.08,.021)
    a.box(.412,.211,9.482,.469,.064,.66,T,.031,.01);a.caps(.412,.243,9.482,.398,.602,.01)
    a.box(.535,.243,9.486,.108,.025,.467,B,.047,.005)
    a.box(.535,.258,9.486,.072,.013,.419,F,.026)
    a.box(.535,.266,9.419,.066,.008,.279,A,.022)
    for i in range(11):a.box(.458,.261,9.308+.036*i,.049 if i%5==0 else .029,.044,.007,W)
    a.text('H-02',.311,.247,9.66,.049)
    a.pin(.307,.244,9.498,.072,.039,D);a.pin(.307,.281,9.498,.05,.039,S,6)
    for x in (.274,.558):
        a.lathe((x,-.058,9.91),Z,[(0,.052),(.093,.052),(.105,.085),(.131,.11),(.167,.122),(.653,.122),(.695,.114),(.727,.093),(.746,.061),(.762,.041),(.796,.041)],D,40)
        for z in (10.169,10.473):
            a.lathe((x,-.058,z),Z,[(-.026,.125),(-.022,.135),(.022,.135),(.026,.125)],S)
            a.box(x,-.276,z,.107,.245,.069,G)
        a.pin(x,.044,10.331,.035,.098,T);a.gauge(x,.138,10.331,'HYD','bar',-.36)
        a.pipe([(x,-.058,10.70),(x,-.058,10.985),(x,-.37,10.985)],.032,B)
        a.rod((x,-.058,10.693),(x,-.058,10.775),.046,S,6)
    a.box(.405,.271,9.981,.634,.183,.137,T,.019,.008)
    for i in range(5):
        x=.179+i*.113
        a.rod((x,.27,9.868),(x,.27,10.109),.034,S,6)
        a.pin(x,.355,9.981,.031,.036,D,8)
        a.pipe([(x,.27,10.075),(x,.27,10.171),(x,.125,10.171),(x,.125,9.886)],.016,B,.042)
        a.pipe([(x,.27,9.893),(x,.27,9.731),(x,.173,9.731)],.018,B,.051)
    for i in range(2):
        x=.236+i*.137;a.lathe((x,.315,9.211),Z,[(0,.037),(.02,.052),(.18,.052),(.19,.056),(.231,.056)],F)
        a.pin(x,.213,9.416,.045,.102,T)
    a.finish('Pump skid')
    # Suppressant bottles and discharge rail
    a=Fabrication((1.979,0,0),pi/2)
    for x in (.99,1.278):
        a.box(x,-.199,9.72,.26,.132,1.55,D,.036,.01)
        a.lathe((x,.038,9.106),Z,[(0,.088),(.033,.111),(.071,.122),(.92,.122),(.966,.113),(.995,.096),(1.022,.052),(1.107,.042)],R,40)
        for z in (9.31,9.847):
            a.box(x,-.082,z,.102,.138,.065,G)
            a.lathe((x,.038,z),Z,[(-.032,.13),(.032,.13)],S)
            a.pin(x,.162,z,.026,.018,T,6)
        a.pin(x,.033,10.18,.031,.121,T)
        a.gauge(x,.153,10.18,'CO2','bar')
        a.pipe([(x,.038,10.2),(x,.038,11.078),(x,-.26,11.078)],.029,R)
        a.box(x,.155,9.58,.183,.032,.247,W,.012,.004)
        a.text('CO2',x,.172,9.615,.068,D);a.text('A  /  05',x,.172,9.54,.035,D)
    a.finish('Fire bottles')

def overhead():
    group('04 • Izgara ve tesisat')
    a=Fabrication()
    for x in [-1.425,-.718,0,.718,1.425]:
        a.box(x,.759,8.94,.054,3.598,.078,T)
    for i in range(6):
        a.box(0,-1.029+i*.72,8.927,2.852,.066,.051,D)
    for i in range(5):
        y=-.669+.72*i
        for x in (-1.064,-.36,.36,1.064):
            if x<-.8 and i>1:continue
            if x>.8 and i==0:continue
            for s in (-1,1):
                a.box(x,y+s*.343,8.951,.678,.034,.054,D)
            for j in range(15):a.box(x-.303+j*.0433,y,8.96,.008,.66,.037,S)
            for j in range(7):a.box(x,y-.273+j*.091,8.947,.674,.009,.022,T)
    for s in (-1,1):
        for i in range(3):
            x=s*(.346+i*.074)
            a.pipe([(x,-1.732,9.11),(x,-1.732,8.923),(x,2.52,8.923)],.022,[C,A,B][i])
        a.box(s*.699,.758,8.98,.035,3.601,.004,A)
    for i in range(4):
        y=-1.065+i*1.085
        w=4.46 if i<3 else 2.51
        x=0 if i<3 else -.185
        a.box(x,y,11.262,w,.081,.113,T)
        a.box(x,y,11.21,w,.155,.027,G)
    for s in (-1,1):
        x=s*.76
        for y,d in [(-.42,1.54),(1.42,1.21)]:
            a.box(x,y,11.204,.239,d,.099,T,.023,.011)
            a.box(x,y,11.169,.199,d-.093,.052,D,.011)
            for k in [-1,1]:a.rod((x+k*.044,y-d*.5+.084,11.148),(x+k*.044,y+d*.5-.084,11.148),.024,L)
            for i in range(8):a.box(x,y+(i-3.5)*(d-.16)/7,11.119,.196,.012,.012,S)
            for k in [-1,1]:
                a.box(x+k*.093,y,11.14,.012,d,.062,T)
                a.box(x,y+k*(d*.5-.052),11.143,.212,.066,.102,D,.014)
        # conduit trays supported on crossbeams
        for j in range(5):
            x=s*(.111+j*.072)
            a.rod((x,-1.974,11.129),(x,2.543,11.129),.031,[B,T,B,C,B][j])
        for i in range(14):
            y=-1.825+i*.326
            a.box(s*.257,y,11.084,.424,.052,.026,T)
            for x in (s*.055,s*.456):a.box(x,y,11.18,.019,.051,.215,T)
        for i in range(2):
            x=s*(1.206+i*.236)
            a.pipe([(x,-1.878,11.061),(x,.447,11.061),(x,.447,10.962),(2.245*s,.447,10.962)],.074,[G,F][i])
            for y in (-1.42,-.89,-.33,.21):
                a.pin(x,y,11.061,.091,.043,T);a.box(x,y+.023,11.202,.059,.044,.226,T)
        a.box(s*.641,2.48,10.977,.31,.135,.086,D,.018)
        a.box(s*.641,2.409,10.977,.241,.024,.047,H,.009)
    a.finish('Grating and overhead')

def access():
    group('05 • İç merdiven')
    a=Fabrication()
    for s in (-1,1):
        x=1.61+s*.388
        a.box(x,2.166,10.237,.082,.146,2.575,G,.023,.009)
        a.box(x,2.095,10.24,.051,.015,2.485,S,.011)
        a.box(x,2.164,9,.179,.284,.087,T,.012)
        for z in (9.24,10.32,11.237):
            a.box(x,2.531,z,.179,.068,.248,T,.02,.008)
            a.box(x,2.38,z,.071,.339,.096,G,.01,.004)
            a.rod((x,2.225,z+.117),(x,2.526,z-.078),.022,S)
            a.pin(x,2.078,z,.023,.039,T,6)
        a.pipe([(x,2.192,11.353),(x,2.192,12.462),(x,2.541,12.462)],.028,A,.133)
        a.pin(x,2.497,12.462,.071,.064,T)
        for z in (11.641,11.995,12.342):a.rod((x,2.192,z-.072),(x,2.192,z+.072),.031,S)
    for i in range(10):
        z=8.981+.252*(i+1)
        a.box(1.61,2.156,z-.034,.748,.184,.067,T,.013,.007)
        a.box(1.61,2.063,z-.035,.674,.022,.039,A,.007)
        for j in range(22):
            a.box(1.285+j*.031,2.155,z,.011,.137,.014,S)
        for x in [1.262,1.958]:
            a.box(x,2.156,z-.062,.042,.182,.133,G,.009,.005)
            a.pin(x,2.052,z-.082,.014,.024,S,6)
    # Open landing; the hatch swings about starboard sill, free end clear of handrails
    a.box(1.657,1.226,11.398,1.132,.087,.185,T,.017)
    a.box(1.657,1.232,11.49,1.119,.114,.018,A)
    a.box(1.065,1.855,11.438,.121,1.396,.164,T,.019)
    for y in (1.265,2.422):
        a.box(1.027,y,11.524,.153,.16,.051,D,.008)
        a.rod((1.027,y,11.525),(1.027,y,11.624),.051,S)
    a.pipe([(1.027,1.265,11.56),(1.027,1.265,12.475),(1.027,2.422,12.475),(1.027,2.422,11.56)],.027,A,.127)
    a.rod((1.027,1.265,12.004),(1.027,2.422,12.004),.023,S)
    a.rod((2.147,1.221,11.543),(2.147,2.534,11.543),.051,T)
    for y in (1.341,1.991,2.426):
        a.box(2.186,y,11.51,.108,.167,.194,G,.017)
        a.pin(2.147,y-.066,11.543,.059,.132,S)
    a.box(1.612,2.506,11.955,.558,.106,.137,T,.024,.007)
    a.box(1.612,2.444,11.955,.503,.043,.085,L,.012,.006)
    for i in range(7):a.box(1.388+.075*i,2.416,11.955,.012,.03,.122,D)
    a.box(1.612,2.536,11.747,.611,.055,.172,G,.02,.008)
    a.text('02   /   KOPRU',1.612,2.505,11.747,.073,W,True)
    a.finish('Companionway')
    b=Fabrication((2.147,1.658,0),pi/2)
    b.box(0,0,12.031,.773,.08,.961,D,.072,.015)
    b.box(0,.045,12.031,.711,.029,.897,G,.058,.008)
    for z in (11.707,12.288):b.box(0,.058,z,.636,.038,.077,T,.014,.009)
    b.caps(0,.06,12.022,.538,.371)
    b.pipe([(-.22,.057,12.398),(-.22,.132,12.398),(.22,.132,12.398),(.22,.057,12.398)],.014,A,.035)
    b.text('KAPAK  02',0,.063,12.023,.084)
    b.finish('Upper hatch',(0,0,11.543),('hatch','X',-90,0))

def boarding():
    group('06 • Arka giriş')
    def anchor(name,p,parent):
        o=attach(bpy.data.objects.new('M5 '+name,None),Matrix.Translation(p),parent)
        o.empty_display_size=.015
        return o
    def span(name,p,q,end,r,m,parent=None):
        rod=Fabrication()
        rod.rod(p,q,r,m)
        obj=rod.finish(name,p,parent=parent)
        obj.data.transform((q-p).to_track_quat('Y','Z').inverted().to_matrix().to_4x4())
        c=obj.constraints.new('STRETCH_TO')
        c.target=end;c.rest_length=(q-p).length;c.volume='NO_VOLUME'
        obj['anchor']=end.name
        obj['span']=(q-p).length
    # Doors shown at their travel stops, rotating back into the existing cut-through
    a=Fabrication()
    for s in (-1,1):
        x=s*.808
        a.box(x,2.772,9.982,.06,.417,2.094,T,.018,.006)
        a.box(x,2.964,10,.035,.029,2.053,B,.011)
        a.box(x,2.587,9.974,.071,.054,1.988,A,.012)
        for z in [9.208,10.069,10.762]:
            a.box(x,2.967,z,.184,.186,.226,G,.028,.01)
            a.lathe((x,3.061,z),Z,[(-.153,.042),(-.127,.055),(.125,.055),(.153,.042)],S)
        a.box(s*.604,2.97,11.14,.45,.128,.195,T,.021,.01)
        a.box(s*.603,3.044,11.143,.324,.044,.059,E,.011,.005)
        b=Fabrication((x,3.061,0),s*pi/2)
        u=.399*s
        b.box(u,0,9.991,.788,.141,1.974,G,.059,.024)
        for j in (-1,1):
            b.box(u,j*.074,9.995,.716,.039,1.867,B,.051,.007)
            b.box(u,j*.096,9.995,.689,.035,1.839,T,.047,.009)
            b.box(u,j*.112,9.995,.641,.034,1.783,G,.038,.01)
            for z in [9.346,10.554]:
                b.box(u,j*.128,z,.584,.05,.298,D,.043,.009)
                for i in range(3):
                    b.box(u,j*.154,z-.085+i*.085,.459,.046,.039,G,.013,.008)
            b.pipe([(.61*s,j*.12,9.804),(.61*s,j*.169,9.804),(.61*s,j*.169,10.184),(.61*s,j*.12,10.184)],.016,A,.024)
        b.caps(u,.13,9.995,.543,1.643,.016)
        b.pin(u,.127,9.981,.144,.041,T);b.pin(u,.168,9.981,.121,.021,A)
        b.pin(u,.189,9.981,.052,.034,D,8)
        b.rod((u-.103,.227,9.981),(u+.103,.227,9.981),.024,R)
        b.text('ACIL    /    KILIT',u,.132,10.218,.047)
        b.stripes(u,.136,9.137,.523,.044)
        for z in [9.208,10.069,10.762]:
            b.box(.092*s,0,z,.212,.187,.11,T,.021,.008)
        b.rod((.479*s,0,10.894),(.479*s,0,11.059),.037,T)
        door=b.finish('Door port' if s>0 else 'Door starboard',(0,0,9.991),('door','Z',0 if s>0 else -90,90 if s>0 else 0))
        p=V((s*.69,3.078,11.048));q=V((x,3.54,11.048))
        a.box(s*.69,2.999,11.052,.121,.169,.126,G,.024)
        a.rod((p.x,p.y,10.996),(p.x,p.y,11.098),.039,T)
        tip=anchor('Rod eye',q,door)
        span('Piston',p,q,tip,.021,S)
        sleeve=Fabrication()
        sleeve.lathe((0,0,0),Y,[(0,.043),(.249,.043),(.253,.048),(.28,.048),(.284,.035)],T)
        c=sleeve.finish('Closer')
        c.location=p
        c['anchor']=tip.name
        track=c.constraints.new('DAMPED_TRACK');track.target=tip;track.track_axis='TRACK_Y'
    a.box(0,2.754,8.935,1.543,.48,.086,T,.027)
    a.box(0,2.955,8.978,1.538,.076,.009,A)
    a.box(0,2.974,11.166,.731,.077,.238,G,.039,.012)
    a.text('GFT  /  GIRIS',0,3.016,11.17,.089)
    a.finish('Sill and closers')
    # Retain V3 carrier and winding drum. Add tread panels, guide shoes and guards
    deck=bpy.data.objects['Asansör • Platform']
    # A shallow torsion deck clears the ground with one 193 mm step.
    base=Fabrication()
    base.box(0,3.826,8.855,2.156,1.634,.099,G,.033,.01)
    for x in [-.984,-.482,0,.482,.984]:
        base.box(x,3.834,8.79,.112,1.593,.061,T,.014,.007)
    base.box(0,4.618,8.822,2.17,.084,.132,D,.024,.008)
    base.box(0,3.045,8.828,2.144,.083,.122,T,.022,.007)
    part=base.finish('Torsion deck',(0,3,8.9))
    deck.data=part.data
    bpy.data.objects.remove(part,do_unlink=True)
    travel=8.74
    assert 0<min((deck.matrix_world@v.co).z for v in deck.data.vertices)-travel<.025
    for k,v in dict(interaction_id='M5 lift',control_type='lift',system='Boarding',axis='Z',min=-travel,max=0.).items():deck[k]=v
    # Replace the two fixed strands inside the V3 winch mesh with extensible cables.
    import bmesh
    winch=bpy.data.objects['Asansör • Çıkrık']
    bm=bmesh.new();bm.from_mesh(winch.data)
    strand=[v for e in bm.edges if abs(e.calc_length()-3.96)<.001 and .963<abs(e.verts[0].co.x)<1.067 and .878<e.verts[0].co.y<.982 for v in e.verts]
    assert len(strand)==32,len(strand)
    bmesh.ops.delete(bm,geom=strand,context='VERTS')
    bm.to_mesh(winch.data);bm.free()
    a=Fabrication()
    for s in [-1,1]:
        top=V((s*.961,4.33,12.75));lug=V((s*.961,4.33,9.304))
        span('Hoist line',top,lug,anchor('Socket',lug,deck),.026,T)
        a.box(s*.961,4.33,8.976,.128,.181,.196,T,.018,.008)
        a.box(1.051*s,3.817,8.973,.276,.104,.224,D,.022,.008)
        a.box(1.25*s,3.822,8.975,.212,.104,.312,T,.019,.007)
        for z in (8.888,9.065):
            a.pin(s*1.25,3.782,z,.056,.107,S)
            a.pin(s*1.25,3.889,z,.024,.014,D,6)
        for y in [3.15,4.46]:
            a.rod((s*1.044,y,8.902),(s*1.044,y,9.855),.037,A)
        a.rod((s*1.044,3.15,9.855),(s*1.044,4.46,9.855),.037,A)
        for y in [3.15,4.46]:
            a.lathe((s*1.044,y,8.88),Z,[(0,.053),(.057,.053),(.095,.047),(.199,.047)],T)
        a.rod((1.044*s,3.15,9.454),(1.044*s,4.46,9.454),.032,T)
        a.box(1.044*s,3.81,9.042,.048,1.32,.139,G,.018,.006)
        a.box(s*.956,4.494,9.893,.348,.142,.263,D,.034,.012)
        a.box(s*.956,4.571,9.893,.298,.022,.212,G,.02,.005)
        a.caps(s*.956,4.582,9.893,.24,.155,.01)
        a.pin(s*.956,4.579,9.901,.037,.034,H)
        a.box(s*.956,4.51,10.061,.129,.118,.073,A,.017)
        a.rod((s*.961,4.33,9.055),(s*.961,4.33,9.334),.074,S)
        a.box(s*.961,4.327,9.155,.123,.187,.193,T,.029,.008)
        for z in [9.433,9.857]:
            a.rod((s*.88,4.461,z),(s*1.044,4.461,z),.034,T)
        a.rod((s*.887,4.461,9.015),(s*.887,4.461,9.796),.035,S)
        a.box(s*.885,4.461,8.961,.109,.129,.168,T,.018)
        a.box(s*.962,4.638,8.824,.198,.071,.096,H,.023,.012)
    for i in range(23):
        y=3.049+i*.066
        a.box(0,y,8.909,1.645,.061,.037,T)
        for j in range(18):
            a.box(-.772+j*.091+(i%2)*.026,y,8.93,.056,.024,.007,S,.002)
    a.stripes(0,4.661,8.822,1.874,.106)
    a.finish('Lift carriage',parent=deck)
    b=Fabrication((.881,4.106,0),pi/2)
    b.box(0,-.174,9.739,.371,.196,.502,G,.045,.016)
    b.box(0,-.061,9.739,.326,.048,.441,D,.028,.008)
    b.caps(0,-.037,9.739,.268,.37,.01)
    for i,t in enumerate(['YUKARI','ASAGI','DUR']):b.button(0,-.038,9.884-i*.125,t,[W,W,R][i],deck)
    b.finish('Lift control',parent=deck)
    a=Fabrication()
    for s in (-1,1):
        for z in (9.642,10.531,11.428):
            a.box(1.25*s,3.54,z,.238,.334,.129,T,.029,.008)
            a.pin(1.25*s,3.708,z,.059,.042,S,6)
        a.lathe((s*.969,3.88,12.75),X*s,[(-.074,.39),(-.067,.48),(-.041,.48),(-.029,.449),(.081,.449),(.098,.48),(.124,.48),(.133,.39)],T,48)
    a.finish('Guide locks and sheaves')

def lockers():
    group('07 • Sahra servis')
    # Shallow stowage on the cabin side of the battery bank
    a=Fabrication((-.677,1.12,0),-pi/2)
    a.box(0,.029,9.978,.344,.091,1.622,T,.039,.01)
    for z in (9.341,9.717,10.604):
        a.box(0,.082,z,.31,.049,.046,G,.012,.004)
        a.caps(0,.105,z,.262,.018,.007)
    for j in range(3):
        x=.101-j*.101
        a.rod((x,.109,9.318),(x,.109,9.784),.035,F)
        a.lathe((x,.109,9.719),Z,[(0,.037),(.041,.037),(.044,.023),(.067,.023)],S)
        a.rod((x,.109,9.481),(x,.109,9.547),.036,C)
    for z in (9.349,9.701):
        a.box(0,.153,z,.302,.015,.044,G)
        a.caps(0,.161,z,.27,.017,.007)
        for s in (-1,1):a.box(.14*s,.123,z,.021,.081,.045,T)
    for i in range(3):
        x=.096-i*.096;z=10.06+i*.061
        a.box(x,.117,z+.137,.036,.02,.327,S,.015,.003)
        a.pin(x,.105,z+.319,.038,.039,S,24)
        a.pin(x,.144,z+.319,.023,.002,B,6)
        a.lathe((x,.119,z-.102),Z,[(0,.026),(.012,.032),(.092,.027),(.13,.031),(.14,.021)],B)
        a.rod((x,.119,z+.013),(x,.119,z+.035),.026,A)
    for z in [10.101,10.321]:
        a.box(0,.153,z,.309,.022,.034,G)
        for x in (-.145,.145):a.box(x,.109,z,.015,.087,.034,T)
    a.text('BAKIM  /  11',0,.076,10.521,.036)
    a.finish('Reserve elements and hand tools')
    # Return side of the weather seal and a manual escape pull
    b=Fabrication((-.044,2.52,0),pi)
    b.box(1.084,.039,10.102,.331,.129,.717,D,.046,.011)
    b.box(1.084,.119,10.102,.291,.052,.676,G,.029,.01)
    b.caps(1.084,.146,10.102,.246,.601,.01)
    b.text('TAHLIYE',1.084,.148,10.33,.052)
    b.stripes(1.084,.149,10.246,.226,.028)
    b.box(1.084,.155,10.038,.163,.056,.299,T,.031,.006)
    b.pin(1.084,.179,10.127,.069,.041,S)
    c=b.sub();c.pin(1.084,.219,10.127,.046,.045,R)
    c.box(1.084,.243,10.031,.048,.039,.232,R,.019,.003)
    c.rod((1.006,.243,9.936),(1.162,.243,9.936),.023,R)
    c.finish('Emergency release',(1.084,.24,10.127),('lever','Y',-60,0))
    b.finish('Escape pull')

def build():
    global hull
    hull=bpy.data.objects['Gövde • Dönüş yatağı']
    for c in list(bpy.data.collections):
        if c.name.startswith('02   /   Makine'):
            for o in list(c.objects):bpy.data.objects.remove(o,do_unlink=True)
        if c.name.startswith('01   /   Geçişler'):
            for o in list(c.objects):
                if o.name.startswith(('Arka kapı','Basamak','Merdiven rayı','Mesnet','Tutamak')):
                    bpy.data.objects.remove(o,do_unlink=True)
    palette()
    core()
    circuits()
    coolant()
    overhead()
    access()
    boarding()
    lockers()
    bpy.context.view_layer.update()
