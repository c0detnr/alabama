"""GAFTI-5 • V5 / pilot station • local axes and travel are relative to the parked pose."""
import bpy, math
from math import pi,sin,cos
from mathutils import Vector as V, Matrix as M
ob=bpy.data.objects

def mat(name,color,metal,rough):
    m=bpy.data.materials.new('P5 '+name)
    m.use_nodes=True
    p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    m.diffuse_color=(*color,1)
    for k,v in [('Base Color',m.diffuse_color),('Metallic',metal),('Roughness',rough)]:
        p.inputs[k].default_value=v
    return m

def drive(o,typ,axis,lo,hi,sys='station'):
    if isinstance(o,str):o=ob[o]
    for k,v in dict(interaction_id='pilot/'+o.name,control_type=typ,axis=axis,min=lo,max=hi,system=sys).items():o[k]=v
    return o

def mount(o,parent,matrix):
    col.objects.link(o)
    o.parent=parent
    o.matrix_parent_inverse=M.Identity(4)
    o.matrix_basis=matrix

class Part:
    """Rings are wound CCW looking back toward the first section."""
    def __init__(self):
        self.v=[];self.f=[];self.tags=[];self.mats=[]
    def loft(self,rings,material,smooth=False):
        if material not in self.mats:self.mats.append(material)
        idx=self.mats.index(material)
        N=len(rings[0]);start=len(self.v)
        self.v.extend(p for ring in rings for p in ring)
        self.f.extend([tuple(range(start+N-1,start-1,-1)),tuple(range(len(self.v)-N,len(self.v)))])
        self.tags.extend([(idx,False)]*2)
        for j in range(len(rings)-1):
            a=start+j*N
            for i in range(N):
                b=a+(i+1)%N
                self.f.append((a+i,b,b+N,a+i+N))
                self.tags.append((idx,smooth))
    def slab(self,pt,d,m,r=.004):
        x,y,z=pt;w,h,l=[a*.5 for a in d];r=min(r,w*.84,h*.84);e=min(.001,l*.3,r*.45)
        self.loft([[(x+i,y+j,z+dz) for i,j in [(-w+r,-h+k),(w-r,-h+k),(w-k,-h+r),(w-k,h-r),(w-r,h-k),(-w+r,h-k),(-w+k,h-r),(-w+k,-h+r)]] for dz,k in [(-l,e),(-l+e,0),(l-e,0),(l,e)]],m)
    def rod(self,a,b,r,m,n=24,t=None):
        a,b=V(a),V(b)
        w=(b-a).normalized();u=w.orthogonal().normalized();v=w.cross(u)
        ring=[u*cos(i*2*pi/n)+v*sin(i*2*pi/n) for i in range(n)]
        self.loft([[p+d*R for d in ring] for p,R in [(a,r),(b,t if t else r)]],m,n>=12)
    def bolt(self,p,r=.009,axis=(0,0,1)):
        p=V(p);d=V(axis)*r
        self.rod(p-d*.17,p+d*.15,r,black)
        self.rod(p+d*.15,p+d*.62,r*.78,steel,6)
        self.rod(p+d*.62,p+d*.65,r*.40,black,6)
    def make(self,name,parent,pt=(0,0,0),rot=None):
        if isinstance(parent,str): parent=ob[parent]
        data=bpy.data.meshes.new('P5 '+name)
        data.from_pydata(self.v,[],self.f)
        for m in self.mats:data.materials.append(m)
        for face,(i,s) in zip(data.polygons,self.tags):
            face.material_index=i;face.use_smooth=s
        data.update()
        o=ob.new(data.name,data)
        mount(o,parent,M.Translation(pt)@(rot if rot is not None else M.Identity(4)))
        return o

def label(parent,string,pt,size,rot=None,m=None):
    f=bpy.data.curves.new('P5 • '+string,'FONT')
    f.body=string;f.align_x='CENTER';f.align_y='CENTER';f.size=size;f.resolution_u=4
    if font:f.font=font
    f.materials.append(m or paint)
    o=ob.new('P5 '+string,f)
    mount(o,parent,M.Translation(pt)@(rot if rot is not None else M.Rotation(pi,4,'Z')))
    return o

def webbing(name,parent,pts,width,across):
    # Flat straps with contrasting double lockstitch along the selvages
    g=Part();pts=list(map(V,pts));u=V(across)
    for _ in range(2):
        pts=[pts[0]]+[a.lerp(b,t) for a,b in zip(pts,pts[1:]) for t in (.19,.81)]+[pts[-1]]
    rings=[];edge=[]
    for i,p in enumerate(pts):
        w=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
        v=w.cross(u).normalized();l=v.cross(w)
        rings.append([p+l*(width*.5*a)+v*(b*.0024) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]])
        edge.append((p,l,v))
    g.loft(rings,web)
    for a,b in zip(edge,edge[1:]):
        for side in (-1,1):
            x,y=[p+l*(width*.5-.004)*side+v*.0025 for p,l,v in (a,b)]
            n=max(1,int((x-y).length/.009))
            for i in range(n):g.rod(x.lerp(y,i/n),x.lerp(y,(i+.64)/n),.00058,thread,5)
    strap=g.make(name,parent)
    strap.data.transform(M.Translation(-pts[0]))
    strap.location=pts[0]
    return drive(strap,'harness','X',-8,8,'restraint')

def seat():
    base=ob['GAFTI • Koltuk'];back=ob['Sabit kabuk']
    drive(back,'lever','X',-74,0,'boarding')
    # Keep the composite shell on its carrier. Bring the caps inside the apron.
    for k in [6,7,8,12,13,14]:
        cap=ob['Dikme.%03d'%k]
        cap.location.x*=.89
        cap.scale.z*=.84
        cap.location.y=cap.location.z=0
    ob['G  /  05'].rotation_euler=(pi/2,0,0)
    for n in ['Tek parça kompozit sırt','Arka omurga']:
        hull=ob[n]
        for v in hull.data.vertices:
            q=v.co
            if q.z<.15:q.z=.084+.44*q.z
    # Anti-slip boarding riser below the stowed headrest
    step=Part()
    for x in [-.174,.174]:
        step.slab((x,0,.002),(.086,.238,.024),green,.015)
        step.slab((x,0,.081),(.029,.132,.138),green,.009)
        for j in [-1,1]:
            step.bolt((x,.094*j,.015),.012)
            step.rod((x,.023*j,.023),(x,.103*j,.139),.012,steel)
    step.slab((0,0,.15),(.49,.247,.024),green,.028)
    step.slab((0,.103,.164),(.425,.02,.006),amber)
    for i in range(8):
        step.slab((0,-.096+.024*i,.164),(.428,.014,.006),black)
    step.make('Biniş basamağı',base,(0,1.26,-.016))
    back['interlock']='unlatched harness'
    g=Part()
    for s in (-1,1):
        x=.248*s
        g.slab((x,.015,.076),(.068,.543,.041),green,.011)
        for j in [-1,1]:
            g.slab((x+.024*j,.015,.104),(.011,.488,.026),steel)
            g.bolt((x,.015+j*.237,.098),.014)
        g.slab((x,.015,.112),(.038,.354,.03),black)
        for a,b in [(-.147,.156),(.156,-.147)]:
            X=x+(.012*s if a>0 else -.012*s)
            g.rod((X,a,.126),(X,b,.288),.017,green)
            g.rod((X-.018,a,.126),(X+.018,a,.126),.022,steel)
            g.rod((X-.018,b,.288),(X+.018,b,.288),.022,steel)
        g.bolt((x+s*.031,.005,.206),.024,(s,0,0))
        g.rod((x,.257,.076),(x,.257,.235),.032,black)
        g.rod((x,.257,.224),(x,.257,.31),.018,steel)
        for z in [.106,.212,.301]:g.rod((x,.257,z),(x,.257,z+.012),.035,green)
        g.rod((x,.265,.305),(x,.228,.447),.028,green)
        g.rod((.189*s,.228,.447),(.30*s,.228,.447),.044,black)
        g.bolt((s*.30,.228,.447),.028,(s,0,0))
    g.make('Makas • çift sönümleyici',base)
    arm=Part()
    arm.rod((0,0,0),(.032,0,0),.018,steel)
    arm.rod((.032,0,0),(.032,.136,-.034),.009,steel)
    arm.rod((.032,.109,-.027),(.032,.185,-.046),.016,amber)
    drive(arm.make('Ön yük',base,(.28,.05,.193)),'lever','X',0,32,'seat')
    # Rear elevation of back shell, lift handle, recline release and tension carriages.
    y=.184
    shell=Part()
    for s in [-1,1]:
        x=.102*s
        shell.rod((x,.114,.076),(x,.158,.597),.023,green)
        shell.rod((x,.158,.584),(x,.158,.842),.012,steel)
        for z in [.564,.624,.674,.758]:
            shell.rod((x,.158,z),(x,.158,z+.021),.021,black)
        shell.slab((x,.097,.798),(.05,.158,.073),green,.012)
        shell.bolt((x,.177,.798),.015,(0,1,0))
        for z in [.225,.549]:
            shell.rod((x,.149,z),(.207*s,.096,z),.02,green)
            shell.rod((.207*s,.096,z),(.207*s,.19,z),.018,green)
            shell.bolt((.207*s,.19,z),.014,(0,1,0))
        shell.rod((.207*s,.178,.228),(.207*s,.178,.544),.015,steel)
        shell.rod((.207*s,.178,.26),(.207*s,.178,.508),.018,black)
        for i in range(9):
            z=.282+.025*i
            shell.rod((.207*s,.178,z),(.207*s,.178,z+.006),.019,green)
    shell.slab((0,y,.286),(.235,.025,.131),green,.01)
    shell.slab((0,y+.015,.286),(.211,.006,.108),black)
    face=M.Rotation(pi,4,'Z')@M.Rotation(pi/2,4,'X')
    for z,t,h in [(.311,'SIRT KİLİDİ',.026),(.279,'GİRİŞ   /   GERİ YATIR',.014),(.255,'MK. V     04-032',.013)]:
        label(back,t,(0,.203,z),h,face,amber if z==.311 else paint)
    for s in [-1,1]:
        for z in [.244,.33]: shell.bolt((.092*s,.202,z),.006,(0,1,0))
    shell.make('Arkalık • omuz çerçevesi',back)
    head=Part()
    head.rod((-.118,.156,.81),(.118,.156,.81),.021,green)
    for s in [-1,1]:
        head.rod((.101*s,.152,.81),(.101*s,.005,.81),.016,steel)
    h=drive(head.make('Başlık ayarı',back),'slide','Z',0,.035,'seat')
    for n in ['Anatomik başlık','Başlık kulağı','Başlık kulağı.001','G  /  05','Kenar biye.004','Kenar biye.005','Fitil.006','Fitil.007','Sırım.004','Sırım.005']:
        ob[n].parent=h
    # Shoulder assemblies remain stowed against the backrest to permit folding.
    for s in [-1,1]:
        pt=[(.104*s,-.032,.649),(.108*s,-.078,.613),(.109*s,-.137,.551),(.1*s,-.149,.475),(.088*s,-.155,.332),(.088*s,-.158,.203),(.098*s,-.17,.146)]
        o=webbing('Omuz kolon',back,pt,.051,(1,0,0))
        o['harness']='shoulder';o['system']='restraint'
        g=Part()
        for z in [.488,.429,.202,.154]:
            g.rod((-.033,0,z),(.033,0,z),.005,steel)
        for j in [-1,1]:
            g.rod((.032*j,0,.429),(.032*j,0,.488),.005,steel)
            g.rod((.032*j,0,.154),(.032*j,0,.202),.005,steel)
        g.slab((0,.005,.457),(.064,.014,.053),green)
        g.slab((0,0,.144),(.039,.011,.049),steel)
        g.slab((0,-.006,.139),(.022,.002,.016),black)
        g.make('Kayış kilidi',o,V((.096*s,-.16,0))-o.location)
        label(o,'ÇEK',V((.096*s,-.163,.457))-o.location,.015,M.Rotation(pi/2,4,'X'))
        # Lap straps rest over the side bolster.
        pt=[(.307*s,-.013,.417),(.303*s,-.036,.564),(.259*s,-.048,.619),(.205*s,-.063,.609),(.145*s,-.085,.536),(.083*s,-.099,.521),(.039*s,-.109,.519)]
        lap=webbing('Bel kolon',base,pt,.047,(0,-s,0))
        g=Part()
        g.slab((s*.065,-.105,.523),(.048,.056,.01),steel)
        for j in [-1,1]:
            g.rod((s*.086,-.105+j*.03,.522),(s*.104,-.098+j*.03,.527),.004,steel)
        g.rod((.104*s,-.128,.528),(.104*s,-.068,.528),.005,steel)
        g.slab((s*.068,-.105,.529),(.024,.032,.003),black)
        g.make('Kalça kilidi',lap,-lap.location)
    webbing('Alt kolon',base,[(0,-.319,.39),(0,-.335,.466),(0,-.292,.537),(0,-.206,.535),(0,-.111,.507)],.046,(-1,0,0))
    g=Part()
    g.slab((0,0,0),(.12,.082,.013),steel,.013)
    g.rod((0,0,.003),(0,0,.024),.046,black,42)
    g.rod((0,0,.024),(0,0,.028),.041,steel,42)
    g.make('Beş nokta',base,(0,-.112,.513))
    g=Part()
    g.rod((0,0,0),(0,0,.008),.036,red,42)
    g.slab((0,0,.011),(.079,.019,.013),red)
    release=drive(g.make('Kemer çöz',base,(0,-.112,.54)),'buckle','Z',0,68,'restraint')
    label(release,'AÇ',(0,0,.018),.014)

def pedals(s):
    pad='Sol pedal' if s>0 else 'Sağ pedal'
    base=ob[pad].parent
    o=drive(base,'slide','Y',-.016,.033,'locomotion')
    drive(pad,'pedal','X',-5,13,'locomotion')
    g=Part()
    for x in [-.11,.11]:
        g.slab((x,.058,.012),(.028,.404,.018),steel)
        g.slab((x,.058,.022),(.014,.385,.007),black)
        for y in [-.131,.246]:
            g.bolt((x,y,.022),.009)
    g.make('Ray • pedal',base.parent,base.matrix_local.translation)
    t=Part()
    for x in [-.102,.102]:
        t.rod((x,-.083,.039),(x,-.033,.165),.014,green)
        t.rod((x,-.047,.126),(x,.039,.218),.008,steel)
        t.rod((x,-.047,.126),(x,.005,.182),.012,black)
        t.rod((x*.75,.039,.218),(x*1.12,.039,.218),.015,green)
        t.bolt((x*1.12,.039,.218),.012,(x*10,0,0))
        t.bolt((x*1.18,0,.047),.022,(x*10,0,0))
        t.rod((x,-.095,.026),(x,-.085,.054),.022,black)
    t.make('Pedal bağlantısı • itici',base)
    g=Part()
    for x in [-.08,.08]:
        g.rod((x,.015,.027),(x,.016,.21),.008,green)
        for z in [.029,.205]:
            g.bolt((x,.021,z),.007,(0,1,0))
    g.make('Pedal yan pabuçları',pad)

def pilot_controls(s):
    t=ob['Sol tabla' if s>0 else 'Sağ tabla']
    g=Part()
    x=.302*s
    g.slab((x,.127,.617),(.115,.126,.016),black,.011)
    g.slab((x,.127,.628),(.11,.12,.009),green,.01)
    for a in [-1,1]:
        for b in [-1,1]:g.bolt((x+a*.045,.127+b*.048,.632),.006)
    label(t,'PARK' if s>0 else 'ACİL KES',(x,.083,.634),.014,m=paint if s>0 else amber)
    if s>0:
        g.slab((x,.138,.635),(.046,.075,.009),black)
        for i in range(6):
            g.slab((x-.032,.11+i*.01,.634),(.013,.002,.002),paint)
        g.rod((x-.024,.14,.645),(x+.024,.14,.645),.012,steel)
        a=Part()
        a.rod((0,0,0),(0,.016,.079),.009,steel)
        a.rod((-.043,.016,.079),(.043,.016,.079),.016,black)
        for i in [-1,1]:
            a.rod((i*.03,.016,.079),(i*.036,.016,.079),.017,amber)
        drive(a.make('Park freni',t,(x,.14,.645)),'lever','X',0,33,'locomotion')
    else:
        g.rod((x,.13,.632),(x,.13,.656),.026,black,36)
        g.rod((x,.13,.65),(x,.13,.654),.027,amber,36)
        a=Part()
        a.rod((0,0,0),(0,0,.012),.014,steel)
        a.rod((0,0,.01),(0,0,.016),.021,red,36,.029)
        a.rod((0,0,.016),(0,0,.029),.029,red,36,.027)
        h=drive(a.make('Acil kesme',t,(x,.13,.655)),'push','Z',-.008,0,'emergency')
        label(h,'KES',(0,0,.0295),.016)
        for i in [-1,1]:
            X=x+.036*i
            for y in [.106,.164]:g.rod((X,y,.632),(X,y,.687),.004,steel)
            g.rod((X,.102,.686),(X,.168,.686),.004,steel)
    for i in range(8):
        a=pi*(i+.5)/4
        g.bolt((.016*s+.078*cos(a),-.236+.078*sin(a),.631),.005)
    g.make('İzinler • mekanik kilitler',t)
    # Raised rail ties into the side of the U. Handhold for entry with a non-slip sleeve.
    g=Part()
    for y in [-.34,-.058]:
        g.slab((.414*s,y,.546),(.046,.073,.086),green,.01)
        for j in [-1,1]:g.bolt((.437*s,y+j*.023,.546),.009,(s,0,0))
        g.rod((.422*s,y,.546),(.465*s,y,.584),.014,steel)
        g.rod((.465*s,y,.584),(.465*s,y,.657),.014,steel)
        g.rod((.465*s,y,.585),(.465*s,y,.61),.017,black)
    for a,b,r,m in [(-.35,-.048,.014,steel),(-.311,-.087,.018,black),(-.294,-.285,.019,amber),(-.113,-.104,.019,amber)]:
        g.rod((.465*s,a,.657),(.465*s,b,.657),r,m)
    g.make('Kabin tutamağı',t)
    stick=drive('Yön kolu' if s>0 else 'Nişan kolu','joystick','X',-10,10,'locomotion' if s>0 else 'aim')
    stick['secondary_axis']='Y';stick['secondary_min']=-10;stick['secondary_max']=10
    g=Part()
    for z,r,m in [(.03,.028,steel),(.036,.03,black),(.04,.03,green),(.044,.03,steel)]:
        g.rod((0,0,z),(0,0,z+.004),r,m,40)
    g.rod((-.015,-.053,.15),(.015,-.053,.15),.009,steel)
    for j in [-1,1]:
        g.rod((.015*j,-.028,.101),(.015*j,-.066,.106),.004,black)
        g.rod((.015*j,-.066,.106),(.015*j,-.067,.155),.004,black)
        g.rod((.015*j,-.067,.155),(.015*j,-.033,.167),.004,black)
    g.make('Tetik siperi • bilezik',stick)
    suffix='.001' if s>0 else ''
    head=ob['Başparmak modülü'+suffix]
    g=Part()
    for x0,z0 in [(-.031,-.019),(.031,-.019),(.03,.029)]:
        g.bolt((-x0*s,.027,z0),.0035,(0,1,0))
    g.make('Başlık bağlantısı',head)

def instruments():
    front=M.Rotation(pi,4,'Z')@M.Rotation(pi/2,4,'X')
    for parent,w,index in [('Gövde',.1945,'SYS  /  02'),('Ana optik',.345,'EO  /  04'),('Silah',.1945,'WPN  /  06')]:
        t=ob[parent]
        g=Part()
        for s in [-1,1]:
            # damped screen edge + stepped reveal
            for z,r,m in [(.142,.006,black),(.147,.003,steel)]:
                g.slab((0,.021,z*s),(w*2+.022,.015,r*2),m)
            x=s*(w+.006)
            g.slab((x,.022,0),(.011,.017,.279),black)
            g.slab((x,.031,0),(.006,.002,.27),green)
            for z in (-.127,.126):
                g.bolt((x,.031,z),.004,(0,1,0))
            # OSB witness marks
            for j in range(4):
                z=.092-j*.062
                g.slab((x,.032,z),(.008,.002,.0025),paint)
        g.make('MFD • Sönümleyici • '+index,t)
        if parent!='Ana optik':
            label(t,index,(0,.012,-.210),.009,front)
    for n in ['pressure','temp','volt','rpm']:
        g=Part()
        for j in range(24):
            a=j*pi/12
            x=.067*cos(a);z=.067*sin(a)
            g.rod((x,.028,z),(x,.035,z),.0015,green if j%6 else steel,10)
        g.make('Kadran • bayonet',n+' • alet')
    # Shield carries the cover legend and therefore follows its pivot
    t=ob['Emniyet kapağı']
    g=Part()
    for j in range(3):
        g.slab((0,.079+.009*j,.065),(.053,.003,.003),black)
    g.rod((-.043,.006,.009),(.043,.006,.009),.006,steel)
    g.make('Emniyet • menteşe',t)
    label(t,'EMNİYET',(0,.043,.065),.014)
    # Caution guides and recessed lamp wells.
    g=Part()
    for j in range(6):
        x=.335-.134*j
        g.slab((x,.088,.017),(.126,.029,.006),green)
        g.slab((x,.085,-.025),(.125,.009,.003),black)
    g.make('İkaz siperleri','İkaz çerçevesi')

def metadata():
    for coll in list(bpy.data.collections):
        if coll.name not in ('06   /   Ana konsol','07   /   Pilot istasyonu'):continue
        for o in list(coll.objects):
            n=o.name;p=o.parent.name if o.parent else ''
            if n.startswith('Termik'):
                drive(o,'slide','Z',0,.012,'breaker')
                for x in o.parent.children:
                    if x.type=='FONT' and (o.location-x.location).length<.02:
                        x.parent=o;x.matrix_basis=o.matrix_basis.inverted()@x.matrix_basis
            elif n.startswith('Kapsül'):
                drive(o,'push','Z',-.006,0,'status')
                for x in o.parent.children:
                    if x.type=='FONT' and (o.location-x.location).length<.015:
                        x.parent=o;x.matrix_basis=o.matrix_basis.inverted()@x.matrix_basis
            elif o.type=='EMPTY':
                if ' • ibre' in n:drive(o,'gauge','Y',-95,95,'instrument')
                elif ' • kenar tuşu' in n or ' • F' in n:
                    drive(o,'push','Y',-.004,0,n.split()[0])
                    for c in o.children:
                        if c.name.startswith('Çerçeve'):
                            c.parent=o.parent;c.matrix_basis=o.matrix_basis@c.matrix_basis
                elif n.startswith(('Trim','Hat.004','Hat.010','Onay','DENGE.002','KİLİT.002')):
                    drive(o,'push','Y',-.003,0,'control')
                    for c in o.children:
                        if c.name.startswith(('Korumalık','Şalter yatağı')):
                            c.parent=o.parent;c.matrix_basis=o.matrix_basis@c.matrix_basis
                elif p.startswith('Seçici grubu') or n.startswith(('Kazanç','Kontrast','Parlaklık','Silah seçici')):
                    drive(o,'rotary','Y',-65,65,'selector')
                elif n.startswith('Tetik '):drive(o,'trigger','X',0,12,'control')
                elif n=='Emniyet kapağı':drive(o,'guard','X',0,94,'arm')
                elif n=='Hareket izni':drive(o,'lever','X',-25,0,'locomotion')
                elif n.endswith('• mandal') or n in ('Ateş izni','Güç.002','Güç.003','CAM.001','IŞIK.001','YDK.001'):
                    shut=o.rotation_euler.x<0
                    drive(o,'toggle','X',0 if shut else -42,42 if shut else 0,'systems')
    # Dedicated deck selectors, the exterior lamps and optics remain on the overhead.
    for key,text in [('GECE','PTT'),('FAR','İZOLE'),('CAM.002','HİDROLİK')]:
        ob[key].data.body=text
        obj=ob[key.split('.')[0]+' • mandal']
        obj.name=text+' • mandal'
        obj['interaction_id']='pilot/'+obj.name
    ob['Ateş izni']['interlock']='Emniyet kapağı'

def build():
    global col,font,steel,green,black,paint,web,thread,amber,red
    col=bpy.data.collections.new('P5 • Pilot / Mk.V')
    bpy.context.scene.collection.children.link(col)
    font=ob['FAR'].data.font
    steel=mat('Brushed steel',(.33,.31,.265),.8,.36)
    green=mat('Enamel',(.081,.091,.069),.48,.46)
    black=mat('Rubber',(.018,.021,.022),.05,.64)
    paint=mat('Tampo',(.75,.716,.56),.15,.55)
    web=mat('Aramid webbing',(.093,.10,.06),.01,.82)
    thread=mat('Kevlar',(.36,.28,.155),.01,.8)
    amber=mat('Safety ochre',(.71,.315,.047),.18,.49)
    red=mat('Vermilion',(.45,.042,.019),.19,.51)
    canvas=mat('Canvas fabric',(.147,.116,.074),.01,.89)
    leather=mat('Leather',(.091,.066,.049),.01,.65)
    for o in bpy.data.collections['07   /   Pilot istasyonu'].objects:
        if o.type=='MESH' and o.active_material:
            if o.active_material.name in ('Balistik dokuma','Kahve kösele'):
                o.active_material=canvas if o.active_material.name=='Balistik dokuma' else leather
            if o.name.startswith(('Anatomik başlık','Yanal sırt desteği','Kauçuk tutamak','Çanak minder','Kafa','Uyluk desteği','Başlık kulağı','Kolçak')):
                m=o.modifiers.new('İşlenmiş yüzey','SUBSURF')
                m.levels=m.render_levels=1
                for p in o.data.polygons:p.use_smooth=True
    for i in [2,3,4,5]:
        # V4 dampers shared the space occupied by the new scissor assembly.
        bpy.data.objects.remove(ob['Dikme.%03d'%i],do_unlink=True)
    metadata()
    seat()
    for s in [-1,1]:
        pedals(s);pilot_controls(s)
    instruments()
    retrofit()
    bpy.context.view_layer.update()

def retrofit():
    """Panel refresh kit. Toggle boots and safety lock collars stay fixed."""
    front=M.Rotation(pi,4,'Z')@M.Rotation(pi/2,4,'X')
    for i in range(2,12):
        t=ob['Şalter.%03d'%i]
        g=Part()
        for y,a,b in [(.006,.011,.01),(.009,.011,.008),(.012,.008,.006)]:
            g.rod((0,y,0),(0,y+.003,0),a,black,20,b)
        g.make('Anahtar contası',t)
        h=next(c for c in t.children if c.name.endswith('mandal'))
        g=Part()
        g.rod((0,.025,0),(0,.04,0),.006,black,18,.007)
        g.rod((0,.04,0),(0,.043,0),.007,amber if i in (2,9,8) else paint,18,.006)
        g.make('Şalter işareti',h)
    for side,suffix in [(-1,''),(1,'.001')]:
        head=ob['Başparmak modülü'+suffix]
        hat=ob['Hat.010' if side>0 else 'Hat.004']
        g=Part()
        for k in range(4):
            a=pi*.5*k
            g.rod((.006*cos(a),.022,.006*sin(a)),(.010*cos(a),.022,.010*sin(a)),.0012,paint,8)
        g.make('Yön işaretleri',hat)
        g=Part()
        x=.016*side
        mount_fork=Part()
        for a in [-1,1]:
            mount_fork.slab((x+a*.012,.007,.047),(.008,.02,.017),green)
        mount_fork.make('Teker çatalı',head)
        g.rod((x-.011,.007,.055),(x+.011,.007,.055),.011,black)
        for i in range(14):
            a=i*pi/7
            y=.007+.011*cos(a);z=.055+.011*sin(a)
            g.rod((x-.008,y,z),(x+.008,y,z),.0012,steel if i in (3,4) else black,8)
        # Wheel has its own axle, independent of the stick and hat.
        wheel=g.make('Mesafe tekeri' if side<0 else 'Adım tekeri',head)
        d=V((x,.007,.055))
        for v in wheel.data.vertices:v.co-=d
        wheel.location=d
        drive(wheel,'rotary','X',-20,20,'aim' if side<0 else 'locomotion')
        t=ob['Dış istasyon'+suffix]
        g=Part()
        for j in [-1,1]:
            x=j*.031
            g.rod((x,.015,-.116),(x,.043,-.116),.0035,steel)
            g.rod((x,.015,-.015),(x,.043,-.015),.0035,steel)
            g.rod((x,.043,-.119),(x,.043,-.012),.0035,green)
        g.slab((0,.018,.133),(.069,.006,.024),black)
        g.make('Koruma çitleri',t)
        label(t,'A / 28 V' if side>0 else 'B / 28 V',(0,.0215,.133),.012,front,m=amber)
        t=ob['Arayüz • ikazlar'+suffix]
        g=Part()
        for j in range(6):
            x=(-.137+j*.045)*side
            y=-.093+.016*j
            g.rod((x,y,.01),(x,y,.014),.017,green)
            g.rod((x,y,.025),(x,y,.028),.013,steel,24,.012)
            g.rod((x,y,.028),(x,y,.03),.0115,amber if j<2 else black,24)
        g.make('Kesici pulları',t)
        # Control ID plate on the service flank 
        t=ob['Servis paneli'+suffix]
        g=Part()
        g.slab((-.039,.013,.001),(.205,.007,.104),green)
        g.slab((-.039,.018,.001),(.189,.005,.086),black)
        g.slab((-.039,.021,.001),(.167,.001,.003),amber)
        for k in [-1,1]:
            for l in [-1,1]:g.bolt((-.039+k*.087,.021,l*.035),.005,(0,1,0))
        g.make('Seri levhası',t)
        label(t,'GFT  /  LC-01' if side>0 else 'GFT  /  RC-02',(-.039,.022,.022),.017,front)
        label(t,'BAKIM   •   28 V',(-.039,.022,-.019),.012,front,m=amber)
    # Footwell scuff rails connected by uprights, with continuous rubber tread.
    t=ob['Pedal havuzu']
    g=Part()
    for j in [-1,1]:
        x=.283*j
        for y in [-.129,.205]:
            g.slab((x,y,.024),(.035,.073,.024),green)
            g.rod((x,y,.03),(x,y,.173),.013,green)
            g.bolt((x,y+.026,.037),.008)
        g.rod((x,-.139,.173),(x,.215,.173),.014,steel)
        g.rod((x,-.118,.173),(x,.19,.173),.018,black)
    g.make('Topuk desteği',t)
