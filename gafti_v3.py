"""Blender 5.3: blender -b -noaudio GAFTI-5-Kokpit-04.blend --python-exit-code 1 -P gafti_v3.py
V3 exterior in the original V2 assembly coordinates. Set PREVIEW=1 for a quick render only.
"""
from pathlib import Path
import re, base64, json
import bpy as b, bmesh, math, os
from mathutils import Vector as V, Matrix as M
from math import pi,sin,cos,tau
S=b.context.scene
base=Path(b.data.filepath)
assert base.name=='GAFTI-5-Kokpit-04.blend'
out=base.with_name('GAFTI-5-V3')
S.name='GAFTI-5 • V3'
b.context.preferences.filepaths.save_version=0
O=b.data.objects
pilot=S.camera
tech=O['Ölçek • 1,80 m']
stage=tech.users_collection[0]
O['Zemin'].hide_render=True
for o in stage.objects:
    if o.type=='LIGHT':o.hide_render=True
def color(rgb):
    return tuple((int(rgb[i:i+2],16)/255)**2.2 for i in [0,2,4])+(1,)
def mat(name,rgb,metal=.44,rough=.42,power=0):
    m=b.data.materials.new(name)
    m.diffuse_color=color(rgb)
    m.use_nodes=True
    p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs
    p['Base Color'].default_value=color(rgb)
    p['Metallic'].default_value=metal
    p['Roughness'].default_value=rough
    if power:
        p['Emission Color'].default_value=color(rgb)
        p['Emission Strength'].default_value=power
    return m
def coll(name):
    c=b.data.collections.new(name)
    S.collection.children.link(c)
    return c
pieces={}
def part(c,n,origin,parent=None):
    global obj
    data=b.data.meshes.new(n)
    obj=b.data.objects.new(n,data)
    c.objects.link(obj)
    pieces[obj]=[V(origin),[],[],[]]
    obj.parent=parent
    return obj

outer=[o for c in b.data.collections if c.name[:2] in ['01','02','03','04'] and ' / ' not in c.name for o in c.objects]
detail=coll('09   /   V3 dış donanım')
hangar=coll('10   /   Hangar')
def attach(n,parent,origin=None):
    p=O[parent] if isinstance(parent,str) else parent
    return part(detail,n,origin if origin else p.matrix_world.translation+V((0,0,.75)),p)

# Independent paint set leaves all original cabin materials intact.
palette=['535543','6e6e5f','414441','2f3232','17191a','a3a29c','ba8a42','dfd5b8','6d4e36','132631','514f41','aea995','4a332a','886447','24211d','977551']
paints=[]
for i,h in enumerate(palette):
    orig=next(m for m in b.data.materials if m.name.startswith('%02d |'%(i+1)))
    m=mat('V3 • '+orig.name.split('| ')[1],h,
          [.36,.4,.58,.64,.07,.84,.19,.09,.5,.48,.45,.26,.34,.29,.33,.68][i],
          [.58,.51,.47,.4,.79,.24,.59,.69,.56,.13,.52,.26,.41,.66,.78,.45][i])
    paints.append(m)
    for o in outer:
        for slot in o.material_slots:
            if slot.material==orig:slot.material=m
A,B,C,D,K,H,Y,W,R,G,L,F,T,patch,smoke,brass=paints
black=mat('V3 • İç yüzey','090909',.09,.91)
rim=mat('V3 • Kesit','79756a',.75,.36)
tech.rotation_euler.z=2.89
tech.location.x=-.15
tech.location.y=-2.73
def add(v,f,m,e=0):
    if e<.017:e=0  # Skip tiny bevels on small fittings.
    bm=bmesh.new()
    vs=[bm.verts.new(p) for p in v]
    for face in f:bm.faces.new([vs[j] for j in face])
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    if e:
        bmesh.ops.bevel(bm,geom=list(bm.edges),offset=e,segments=2,clamp_overlap=True)
    o,vert,faces,ids=pieces[obj]
    if m.name not in obj.data.materials:obj.data.materials.append(m)
    idx=obj.data.materials.find(m.name)
    bm.verts.index_update()
    base=len(vert)
    vert.extend([a.co-o for a in bm.verts])
    for face in bm.faces:
        faces.append([a.index+base for a in face.verts])
        ids.append(idx)
    bm.free()
def loft(rings,m,e=0):
    n=len(rings[0])
    z=n*(len(rings)-1)
    f=[list(range(n)),list(range(z,z+n))]
    for j in range(0,z,n):
        for i in range(n):
            a,b=j+i,j+(i+1)%n
            f.append((a,b,b+n,a+n))
    add(sum(rings,[]),f,m,e)
def plate(coords,y0,y1,m=A,e=.045,s=1):
    loft([[(s*x,y,z) for x,z in coords] for y in [y0,y1]],m,e)
def box(p,d,m=A,e=.04,rot=None):
    a,h,c=[v*.5 for v in d]
    if rot is None:rot=M.Identity(3)
    loft([[V(p)+rot@V((x,y,z)) for x,y in [(-a,-h),(a,-h),(a,h),(-a,h)]] for z in [-c,c]],m,e)
def link(a,b,w,d,m,e=.04):
    v=V(b)-V(a)
    box((V(a)+V(b))/2,(w,d,v.length),m,e,v.to_track_quat('Z','Y').to_matrix())
def rod(a,b,r,m,n=12,e=.018,r2=None):
    if r<.25:n=min(n,10)
    Q=(V(b)-V(a)).to_track_quat('Z','Y')
    loft([[V(p)+Q@V((rr*cos(tau*(j+.5)/n),rr*sin(tau*(j+.5)/n),0)) for j in range(n)] for p,rr in [(a,r),(b,r if r2 is None else r2)]],m,e)
def cy(x,y,z,r,l,m,n=16,e=.02):
    rod((x,y-l/2,z),(x,y+l/2,z),r,m,n,e)
def cz(x,y,z,r,l,m,n=16,e=.025):
    rod((x,y,z-l/2),(x,y,z+l/2),r,m,n,e)
def hose(points,r,m=K):
    for a,b in zip(points,points[1:]):
        v=(V(b)-V(a)).normalized()*r*.35
        rod(V(a)-v,V(b)+v,r,m,8,0)
font=b.data.fonts.load("/usr/share/fonts/liberation/LiberationSans-Bold.ttf") if Path("/usr/share/fonts/liberation/LiberationSans-Bold.ttf").exists() else next(iter(b.data.fonts))
def printmark(txt,p,w,h,m=W,s=1):
    t=b.data.curves.new('Label','FONT')
    t.body=txt
    t.font=font
    ob=b.data.objects.new('Label',t)
    S.collection.objects.link(ob)
    mesh=b.data.meshes.new_from_object(ob.evaluated_get(b.context.evaluated_depsgraph_get()))
    xs=[v.co.x for v in mesh.vertices]
    ys=[v.co.y for v in mesh.vertices]
    o,verts,faces,ids=pieces[obj]
    base=len(verts)
    for x,y in zip(xs,ys):
        verts.append(V(p)-o+V((((x-min(xs))/(max(xs)-min(xs))-.5)*w,0,((y-min(ys))/(max(ys)-min(ys))-.5)*h)))
    if m.name not in obj.data.materials:obj.data.materials.append(m)
    for f in mesh.polygons:
        faces.append([base+i for i in f.vertices])
        ids.append(obj.data.materials.find(m.name))
    b.data.objects.remove(ob,do_unlink=True)
    b.data.meshes.remove(mesh)
    b.data.curves.remove(t)

def remove_islands(o,origin,condition):
    """Remove complete disconnected elements, leaving other surfaces untouched."""
    bm=bmesh.new()
    bm.from_mesh(o.data)
    unseen=set(bm.verts)
    deleted=[]
    while unseen:
        group=[unseen.pop()]
        for v in group:
            for edge in v.link_edges:
                u=edge.other_vert(v)
                if u in unseen:
                    group.append(u)
                    unseen.remove(u)
        coords=[v.co+V(origin) for v in group]
        if condition(min(p.y for p in coords),max(p.y for p in coords),o.data.materials[group[0].link_faces[0].material_index]):
            deleted.extend(group)
    bmesh.ops.delete(bm,geom=deleted,context='VERTS')
    bm.to_mesh(o.data)
    bm.free()

def ring(x,z,profile,m,n=40,square=None):
    # A closed revolved section. The outer loops can transition to a square flange.
    vs=[]
    fs=[]
    for row,(y,r) in enumerate(profile):
        for i in range(n):
            a=tau*i/n
            c,s=cos(a),sin(a)
            u,w=r*c,r*s
            if square and row<2:
                d=max(abs(c),abs(s))
                u,w=square[0]*c/d,square[1]*s/d
            vs.append((x+u,y,z+w))
            k=(row+1)%len(profile)
            j=(i+1)%n
            fs.append((row*n+i,row*n+j,k*n+j,k*n+i))
    add(vs,fs,m)
def bezel(x,y,z,r,w,depth,m):
    e=min(.014,w*.24)
    ring(x,z,[(y+depth,r),(y+e,r),(y,r-e),(y,r-w+e),(y+e,r-w),(y+depth,r-w)],m,32)
def bolt(x,y,z,r=.044):
    cy(x,y,z,r*1.39,r*.49,D,12,0)
    cy(x,y-r*.43,z,r,r*.79,rim,6,0)
    cy(x,y-r*.85,z,r*.45,r*.08,K,6,0)
def seam(a,b,r=.014,m=K):
    rod(a,b,r,m,8,0)
def grip(x,y,z,w=.37,h=.11,m=rim):
    hose([(x-w/2,y,z),(x-w/2,y-h*.7,z),(x-w*.4,y-h,z),(x+w*.4,y-h,z),(x+w/2,y-h*.7,z),(x+w/2,y,z)],.026,m)
def hatch(x,y,z,w,h,m):
    box((x,y,z),(w,.095,h),K,.036)
    box((x,y-.05,z),(w-.061,.083,h-.068),m,.032)
    for i in [-1,1]:
        for j in [-1,1]:bolt(x+i*(w*.5-.107),y-.094,z+j*(h*.5-.103),.031)
        box((x+i*.26*w,y-.09,z+h*.5-.03),(.14,.083,.09),D,.014)
    grip(x,y-.089,z-h*.24,min(.34,w*.47),.063)
def tag(x,y,z,t,w=.39):
    box((x,y,z),(w+.066,.025,.172),D,.009)
    box((x,y-.016,z+.054),(w,.011,.025),Y,0)
    printmark(t,(x,y-.017,z-.02),w*.88,.064,W)
def brace(a,b,r):
    p,q=V(a),V(b)
    for f,d,k,m in [(.04,.024,1.04,D),(.075,.021,1.04,rim),(.16,.021,1.13,C),(.37,.029,1.14,D),(.402,.015,1.13,rim),(.55,.027,1.1,K),(.583,.01,.81,D),(.89,.021,.94,rim),(.948,.05,1.04,D)]:
        rod(p.lerp(q,f),p.lerp(q,f+d),r*k,m,24,0)
    for j in [-1,1]:
        offset=V((j*r*.68,-r*.84,0))
        seam(p.lerp(q,.11)+offset,p.lerp(q,.53)+offset,r*.083,rim)
def hinge(s,x,y,z,r,l):
    for i in range(12):
        t=i*tau/12
        a=y+cos(t)*r*.756
        h=z+sin(t)*r*.756
        p=x+s*(l*.5+.081)
        rod((p,a,h),(p+s*.07,a,h),.056*r,rim,6,0)
    rod((x+s*(l*.5+.306),y,z),(x+s*(l*.5+.347),y,z),.185*r,C,24,0)

for s,label in [(-1,'R'),(1,'L')]:
    x=s*6.78
    pod=O['Pod.'+label]
    remove_islands(pod,(x,0,14.74),lambda y,b,m:y< -1.67)
    attach('Kaset • '+label,pod)
    box((x,-1.59,15.63),(2.5,.19,2.35),C,.067)
    for i in [-1,1]:
        for j in [-1,1]:
            a=x+i*.541
            h=15.63+j*.505
            cy(a,-1.7,h,.49,.055,black,32,0)
            ring(a,h,[(-1.65,0),(-2.078,0),(-2.078,.458),(-1.65,.458)],D,40,(.54,.504))
            bezel(a,-2.124,h,.476,.054,.431,rim)
            bezel(a,-2.105,h,.423,.041,.39,smoke)
            bezel(a,-1.87,h,.388,.031,.16,K)
            bolt(x+i*.988,-2.079,15.63+j*.913,.042)
        box((x+i*1.147,-1.86,15.63),(.146,.56,2.21),A,.03)
        box((x,-1.86,15.63+i*1.08),(2.3,.56,.148),A,.027)
        for j in [-1,0,1]:
            bolt(x+j*.71,-2.142,15.63+i*1.08,.034)
            bolt(x+i*1.147,-2.142,15.63+j*.71,.034)
        box((x+i*.79,-.12,16.753),(.11,2.76,.092),C,.021)
        grip(x+i*.83,-2.08,14.56,.29,.16)
    for y in [-1.44,.61,1.21]:
        box((x,y,16.759),(2.27,.129,.099),C,.023)
        for j in [-1,1]:
            box((x+j*1.213,y,15.63),(.091,.129,2.13),D,.019)
    attach('Omuz • katman '+label,'Omuz.'+label)
    pts=[(5.23,12.51),(5.61,14.41),(8.21,14.09),(8.59,12.74),(7.93,12.08)]
    for f,k in [(.898,K),(.876,B)]:
        chain=[(s*(6.94+(a-6.94)*f),-2.093,13.22+(h-13.22)*f) for a,h in pts]
        hose(chain+[chain[0]],.013 if k==K else .008,k)
    for j in range(5):
        bolt(s*(5.66+j*.52),-2.099,12.54-.083*j,.033)
    tag(s*5.87,-2.095,13.23,'FS-0'+str(3+s),.345)
    for i in [-1,1]:
        box((s*(6.85+i*.77),-1.133,14.25),(.25,.61,.16),C,.025)
    attach('Kol • hidrolik '+label,'Kol.'+label)
    for i in [-1,1]:
        brace((s*(6.7+i*.65),-.87,11.81),(s*(7.48+i*.64),-1.34,9.16),.296)
        hose([(s*(6.35+i*.84),-.73,12.34),(s*(6.52+i*1.06),-1.26,11.74),(s*(6.91+i*1.13),-1.54,10.83),(s*(7.35+i*1.17),-1.58,9.27)],.067)
    x=s*7.67
    z=8.07
    origin=(x,-.53,8.86)
    gun=O['Top.'+label]
    attach('Kundak • '+label,gun,origin)
    for i in [-1,1]:
        for j in [-1,1]:
            bolt(x+i*1.057,-4.057,z+j*.97,.073)
        box((x+i*1.29,-3.38,z),(.16,.48,2.38),D,.042)
        box((x+i*1.37,-1.35,z),(.238,.15,2.41),C,.042)
        for h in [7.24,8.91]:
            for y in [-1.36,-3.38]:
                rod((x+i*1.36,y,h),(x+i*1.522,y,h),.073,rim,6,0)
        grip(x+i*.59,-3.46,9.485,.375,.162,C)
    tag(x,-3.54,9.44,'CAUTION',.46)
    hinge(s,*origin,1.1,2.53)
    if s<0:
        remove_islands(gun,origin,lambda y,b,m:y< -6.0)
        attach('Döner grup • R',gun,origin)
        for i in [-1,1]:
            for j in [-1,1]:
                a,h=x+i*.64,z+j*.555
                ring(a,h,[(-5.37,.34),(-8.49,.34),(-8.49,.25),(-5.37,.25)],C)
                ring(a,h,[(-6.1,0),(-6.563,0),(-6.563,.393),(-6.1,.393)],D,32,(.639,.554))
                bezel(a,-6.61,h,.46,.124,.49,A)
                bezel(a,-9.19,h,.415,.126,.88,rim)
                bezel(a,-9.17,h,.291,.04,.91,smoke)
                for y in [-8.48,-8.97,-9.089]:bezel(a,y,h,.423,.026,.045,D)
                bolt(x+i*1.158,-6.57,z+j*.957,.047)
        for k in range(18):
            t=1.28-k*.173
            a,h=x-.47-2.03*cos(t),7.78+1.77*sin(t)
            cy(a,-4.101,h,.146,.044,C,16,0)
            cy(a,-4.2,h,.126,.026,brass,16,0)
            seam((a,-3.62,h),(a-.32*sin(t),-3.62,h-.31*cos(t)),.088,D)
    else:
        slide=O['Top • Geri tepme kızağı']
        origin=(x,-4.12,z)
        remove_islands(slide,origin,lambda y,b,m:y< -9.79)
        attach('Isı kalkanı • L',slide,origin)
        bezel(x,-9.901,z,.766,.241,1.51,A)
        bezel(x,-10.16,z,.839,.25,.323,D)
        bezel(x,-10.182,z,.619,.125,.31,rim)
        bezel(x,-10.17,z,.501,.056,1.76,smoke)
        cy(x,-8.44,z,.48,.07,black,36,0)
        for i in range(12):
            a=tau*i/12
            bolt(x+cos(a)*.727,-10.16,z+sin(a)*.727,.043)
            rot=M.Rotation(a,3,'Y')
            for j in range(3):
                box(V((x,-8.822-j*.33,z))+rot@V((0,0,.764)),(.232,.213,.042),K,.016,rot)
        for y in [-8.679,-9.694,-7.83]:bezel(x,y,z,.783 if y< -8 else .693,.046,.089,C)
    # Plates and load-bearing joint covers are local to the moving limb.
    attach('Zırh • uyluk '+label,'Uyluk.'+label,(2.15*s,0,7.13))
    brace((s*4.38,-1.43,7.49),(s*5.21,-2.01,4.92),.302)
    for p,q in [((2.86,5.54),(2.37,7.735)),((4.61,5.51),(4.37,7.74)),((2.4,7.741),(4.37,7.741))]:
        seam((s*p[0],-2.557+(p[1]-5.34)*.386,p[1]),(s*q[0],-2.557+(q[1]-5.34)*.386,q[1]))
    for a,h in [(3.1,5.5),(4.54,5.5),(4.25,7.69),(2.51,7.71)]:
        bolt(s*a,-2.57+(h-5.34)*.386,h,.047)
    if s<0:
        for a,h in [(-2.7,7.28),(-4.02,7.28),(-4.12,6.32)]:
            bolt(a,-2.517+(h-6.17)*.382,h,.037)
    attach('Zırh • diz '+label,'Diz.'+label,(s*4.09,-1.38,4.54))
    hinge(s,s*4.09,-1.38,4.54,1.12,2.29)
    if s<0:
        plate([(3.31,4.32),(3.42,5.19),(4.75,5.19),(4.89,4.32),(4.67,4.04),(3.51,4.04)],-3.038,-2.62,D,.039,s)
        box((-4.09,-3.037,4.25),(1.34,.033,.138),Y,.01)
        tag(-4.09,-3.047,4.78,'JACK  R',.39)
        for i in [-1,1]:
            for h in [4.19,5.04]:bolt(-4.09+i*.539,-3.055,h,.056)
    else:
        tag(4.16,-3.074,5.38,'L  05',.265)
    attach('Bilek • kelepçeler '+label,'Bilek.'+label,(s*4.33,.58,2.76))
    hinge(s,s*4.33,.58,2.76,.81,2.02)
    for k in [-1,1]:
        brace((s*4.72+k*.48,-1.88,1.24),(s*4.49+k*.48,-1.09,2.88),.186)
        bolt(s*4.787+k*.69,-2.038,1.31,.052)
    for i in [-1,0,1]:
        a=s*4.75+i*1.16
        d=abs(i)*.34
        attach('Pabuç '+str(i+2)+'.'+label,'Parmak '+str(i+2)+'.'+label,(a,-1.47+d,.55))
        for k in [-1,1]:
            for j in range(6):
                box((a+k*.525,-3.28+d+.358*j,.123),(.067,.251,.196),K,.023)
            seam((a+k*.464,-3.527+d,.344),(a+k*.427,-2.767+d,.968),.017,D)
            cz(a+k*.407,-2.21+d,1.055,.048,.05,rim,6,0)
        for j in [-1,0,1]:
            box((a+.313*j,-3.571+d,.142),(.258,.092,.234),K,.023)
        for j in range(4):
            box((a,-2.43+d+.167*j,1.046),(.634,.089,.035),D,.008)

body=O['Gövde • Dönüş yatağı']
nose=O['Köprü • Ön kapsül']
remove_islands(nose,(0,-2.7,12.25),lambda y,b,m:m==L and y< -5.2)
attach('Köprü • çerçeve',nose)
for s in [-1,1]:
    for j in range(5):
        x=.15+.41*j
        bolt(x*s,-5.194,14.02+x*.119,.041)
    seam((s*.05,-5.197,13.78),(s*1.81,-5.197,13.99),.023,C)
    seam((s*1.193,-4.262,12.34),(s*1.49,-4.153,13.817),.047,K)
    for j in range(6):
        bolt(s*(1.234+j*.048),-4.266+j*.019,12.389+j*.247,.032)
    for h in [10.039,11.55]:
        bolt(s*(1.108 if h>11 else .956),-4.402,h,.064)
    box((1.255*s,-4.334,10.968),(.159,.154,.63),D,.039)
    for h in [10.751,11.205]:
        cz(1.255*s,-4.408,h,.08,.165,rim,12,0)
    box((.66*s,-4.346,11.929),(1.24,.18,.091),A,.02)
    for j in range(5):
        bolt(s*(.22+j*.21),-4.287,12.281,.028)
    grip(s*.716,-4.39,10.04,.344,.076)
for j in range(3):
    box((0,-4.464,10.259+j*.168),(1.549,.116,.044),B,.011,M.Rotation(.28,3,'X'))
for a,h,r,y in [(-2.12,12.82,.344,-4.63),(2.17,12.62,.25,-4.18)]:
    bezel(a,y-.232,h,r*.928,r*.146,.16,rim)
    bezel(a,y-.245,h,r*.775,r*.13,.16,D)
    for j in range(8):
        t=tau*j/8
        bolt(a+r*.861*cos(t),y-.236,h+r*.861*sin(t),.015)
for a in [-2.521,-1.719]:
    for h in [12.099,13.077]:bolt(a,-4.599,h,.038)
attach('Gövde • bağlantılar',body)
for s in [-1,1]:
    for i in range(3):
        for a in [3.25-.09*i+.497-.1*i,3.25-.09*i-.497+.1*i]:
            bolt(s*a,-3.286,13.36+i*.19,.022)
    for h in [10.53,9.99]:
        bezel(s*3.12,-3.486,h,.204,.041,.11,C)
    for j in [-1,1]:
        for h in [9.799,10.721]:
            bolt(s*3.12+j*.331,-3.316,h,.038)
    for j in [-1,1]:
        seam((s*3.84+.354*j,-2.389,14.56),(s*3.84+.354*j,-2.412,14.856),.028,C)
    bezel(s*3.84,-2.426,14.6,.438,.071,.219,C)
    for i in [-1,0,1]:
        seam((s*3.84+i*.167,-2.438,14.26),(s*3.84+i*.167,-2.438,14.94),.019,D)
    pts=[(s*4.636,-3.086,13.32),(s*4.776,-3.118,12.309),(s*3.624,-3.333,11.562),(s*2.575,-3.161,12.05)]
    hose(pts,.026,C)
    for j in range(4):
        a=V(pts[1]).lerp(V(pts[2]),.14+.234*j)
        bolt(*a,.035)
    hatch(3.985*s,-3.072,12.691,.934,.621,A)
    tag(s*4.039,-3.178,12.757,'LIFT',.252)
    for h in [9.96,10.22]:
        seam((s*3.66,-2.883,h),(s*4.07,-2.883,h),.032,D)
    for j in range(11):
        t=.128+j*.124
        x=s*1.63*sin(t)
        y=-1.63*cos(t)
        rod((x,y,8.18),(x,y,8.404),.053,rim,6,0)
attach('Kalça • koruma','Kalça')
for s in [-1,1]:
    for j in range(4):
        bolt(s*(1.19-j*.149),-1.696,7.835-j*.476,.044)
# Grated platform: fixed to the hull outside of the bridge glazing.
attach('Servis • ızgara ve korkuluk',body)
for y in [-3.38,-4.149]:
    box((-3.775,y,11.168),(2.486,.094,.128),C,.023)
for j in range(27):
    box((-4.958+j*.091,-3.765,11.199),(.042,.75,.079),rim,.009)
for x in [-4.91,-3.94,-2.698]:
    box((x,-3.476,11.093),(.113,1.5,.141),A,.022)
    link((x,-4.12,11.044),(max(x,-4.203),-2.46,10.42),.123,.108,C,.021)
for x in [-4.936,-4.102]:
    seam((x,-4.157,11.177),(x,-4.157,12.302),.034,Y)
    for h in [11.73,12.302]:
        seam((-4.936,-4.157,h),(-4.102,-4.157,h),.033,Y)
for h in [11.73,12.302]:
    seam((-4.936,-4.157,h),(-4.936,-3.087,h),.034,Y)
seam((-4.936,-3.087,11.177),(-4.936,-3.087,12.302),.034,Y)
box((-4.541,-4.162,11.287),(.837,.067,.112),Y,.017)
for x in [-3.367,-2.817]:
    hose([(x,-3.514,11.186),(x,-3.514,13.055),(x,-3.418,13.151),(x,-2.951,13.151)],.037,Y)
    for h in [11.771,12.751]:seam((x,-3.514,h),(x,-2.944,h),.033,D)
for j in range(6):
    seam((-3.367,-3.514,11.438+j*.283),(-2.817,-3.514,11.438+j*.283),.026,rim)

# Field service details on the inward and outward faces of both arm housings.
for s,label in [(-1,'R'),(1,'L')]:
    x=s*7.67
    attach('Servis • yan kapak '+label,'Top.'+label,(x,-.53,8.86))
    a=x-s*1.462
    for dx,w,m in [(0,.077,K),(.047,.069,B)]:
        box((a-s*dx,-2.29,8.07),(w,1.968-dx*2,2.148-dx*2),m,.031)
    for y in [-3.108,-1.476]:
        for h in [7.194,8.943]:
            rod((a-s*.074,y,h),(a-s*.132,y,h),.062,rim,6,0)
        for h in [7.614,8.564]:
            box((a-s*.099,y,h),(.144,.141,.291),C,.025)
    for j in range(6):
        box((a-s*.085,-2.264,8.071+.134*j),(.049,.964,.076),D,.011)
    for k in [-1,1]:
        box((a-s*.103,-2.305+k*.186,7.55),(.068,.067,.205),C,.012)
        for j in range(4):
            bolt(x+k*1.161,-4.067,7.58+j*.317,.046)
    box((a-s*.163,-2.305,7.55),(.084,.42,.063),rim,.02)
    if s==1:
        for k in [-1,1]:
            brace((x+k*1.05,-4.29,8.5),(x+k*1.05,-6.99,8.5),.208)
            for y in [-5.1,-5.72,-6.17]:
                bezel(x+k*1.05,y,7.68,.164,.047,.089,D)
    # Coated lines between manifold and carriage.
    for j in range(2):
        a=x-s*(1.03+j*.18)
        hose([(a,-.59,10.37),(a-s*.29,-1.01,10.269),(a-s*.33,-1.46,9.82),(a-s*.31,-1.71,9.46),(a,-1.924,9.235)],.068 if j==0 else .051,K)
        cz(a,-1.924,9.405,.105,.216,rim,8,0)
    attach('Bağlama • '+label,'Omuz.'+label)
    for x in [s*5.911,s*7.895]:
        z=14.39-(abs(x)-5.78)*.114
        bezel(x,-1.21,z+.075,.179,.076,.171,C)
        box((x,-1.121,z),(.495,.355,.092),A,.024)
    for j in range(2):
        seam((s*5.448,-2.034,12.435+j*.03),(s*7.926,-2.034,12.068+j*.03),.019,rim)
    attach('Servis • sırt '+label,'Soğutma '+str(s))
    for x in [s*2.22,s*3.36]:
        z=16.49-(.41 if abs(x)>3 else 0)-(.52 if s<0 else 0)
        for j in range(12):
            t=tau*j/12
            cz(x+.551*cos(t),2.82+.551*sin(t),z-1.065,.031,.658,D,8,0)
    h=13.11 if s==1 else 11.43
    for j in [-1,0,1]:
        a=s*2.76+j*.49
        d=math.sqrt(1.04**2-(a-s*2.76)**2)
        seam((a,4.769,h-d),(a,4.769,h+d),.028,C)
        for u in [-1,1]:
            seam((a,4.769,h+d*u),(a,4.218,h+d*u),.034,D)
    for j in [-1,1]:
        bezel(s*2.76,4.729,h,.439+j*.208,.035,.052,C)
    attach('Ayak • topuk '+label,'Taban.'+label,(s*4.75,-.24,1.12))
    for k in [-1,1]:
        for j in range(5):
            box((s*4.75+k*1.184,.385+j*.395,.138),(1.099,.291,.242),K,.023)
        for h in [.459,.746]:
            seam((s*4.75+k*1.711,.289,h),(s*4.75+k*1.711,2.188,h),.026,C)
# A single human scale reference in work clothes, with the same 1.80 m overall height.
tech.hide_render=True
tech.hide_set(True)
person=part(stage,'Teknisyen • 1,80 m',(0,0,0))
person.location=tech.location
person.rotation_euler.z=-.42
coat=mat('Teknisyen • kanvas','c67d29',.02,.83)
cloth=mat('Teknisyen • tulum','30373e',.0,.86)
def ellipse(x,y,z,rx,ry,n=16):
    return [(x+rx*cos(tau*i/n),y+ry*sin(tau*i/n),z) for i in range(n)]
def tailored(levels,m):
    loft([ellipse(*v) for v in levels],m)
for k in [-1,1]:
    x=.134*k
    y=.057*k
    box((x,y+.043,.046),(.133,.295,.083),K,.031)
    box((x,y+.046,.099),(.127,.269,.107),D,.037)
    tailored([(x,y,.104,.072,.108),(x,y,.205,.067,.087),(x,y,.24,.089,.092),(x,y,.277,.076,.078),(x,y,.41,.083,.093),(x*.95,y,.494,.074,.079),(x*.95,y,.53,.087,.097),(x*.94,y,.56,.08,.09),(x*.8,y*.5,.726,.101,.11),(x*.68,0,.948,.112,.109)],cloth)
    box((x*1.488,y,.71),(.066,.146,.196),C,.023)
    tailored([(k*.256,.092,.889,.048,.058),(k*.274,.068,1.023,.063,.075),(k*.283,.003,1.142,.068,.076),(k*.28,0,1.179,.079,.08),(k*.254,-.016,1.308,.081,.084),(k*.211,-.016,1.424,.081,.089),(k*.17,-.01,1.478,.046,.074)],coat)
    rod((k*.269,.056,.97),(k*.265,.076,1.008),.074,W,12,0)
    rod((k*.26,.09,.936),(k*.249,.12,.80),.054,K,12,.026)
tailored([(0,0,.846,.213,.148),(0,0,.915,.22,.143),(0,0,.951,.21,.136),(0,0,.984,.219,.143),(0,0,1.064,.187,.125),(0,0,1.3,.237,.138),(0,0,1.428,.234,.115),(0,0,1.496,.124,.107)],coat)
for h,w in [(.996,.222),(1.301,.243)]:
    tailored([(0,0,h,w,.147),(0,0,h+.037,w,.147)],W)
cz(0,0,1.493,.122,.092,cloth)
cz(0,.017,1.604,.106,.189,R,16,.039)
cz(0,.031,1.69,.146,.029,Y,24,.01)
tailored([(0,.019,1.688,.132,.142),(0,.019,1.75,.118,.131),(0,.019,1.793,.073,.084),(0,.019,1.8,.044,.067)],coat)
for k in [-1,1]:
    box((k*.109,0,1.631),(.044,.093,.115),D,.021)
    link((k*.134,-.125,1.328),(k*.14,-.08,1.454),.04,.027,W,.005)
glass=b.data.materials['Köprü • Lamine']
pg=next(n for n in glass.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
pg.inputs['Alpha'].default_value=.39
pg.inputs['Roughness'].default_value=.146
pg.inputs['Base Color'].default_value=(.009,.024,.032,1)
# Mesh batching keeps brackets and fasteners grouped by service assembly.
def flush():
    for ob,(_,vs,fs,ids) in pieces.items():
        me=ob.data
        me.from_pydata(vs,[],fs)
        me.polygons.foreach_set('material_index',ids)
        me.update()
        assert not me.validate(),ob.name
    pieces.clear()
    b.context.view_layer.update()
flush()

# Material masks are evaluated in local meters so the texture follows a rotating limb.
def weather(m):
    nodes=m.node_tree.nodes
    wire=m.node_tree.links.new
    def node(typ,x,y):
        n=nodes.new('ShaderNode'+typ)
        n.location=(x,y)
        return n
    def mathop(op,a,b,x,y):
        n=node('Math',x,y)
        n.operation=op
        for k,v in enumerate([a,b]):
            if isinstance(v,(int,float)):n.inputs[k].default_value=v
            else:wire(v,n.inputs[k])
        return n.outputs[0]
    p=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    p.location=(710,270)
    next(n for n in nodes if n.type=='OUTPUT_MATERIAL').location=(1010,270)
    uv=node('TexCoord',-1550,0).outputs['Object']
    def noise(scale,x,y):
        n=node('TexNoise',x,y)
        wire(uv,n.inputs[0])
        n.inputs['Scale'].default_value=scale
        n.inputs['Detail'].default_value=5
        n.inputs['Roughness'].default_value=.71
        return n.outputs[0]
    patina=noise(1.92,-1270,570)
    grain=noise(32,-1260,-120)
    tint=node('ValToRGB',-900,610)
    rgb=m.diffuse_color[:3]
    for e,pos,fac in zip(tint.color_ramp.elements,[.285,.718],[.35,1.65]):
        e.position=pos
        e.color=tuple(c*fac for c in rgb)+(1,)
    wire(patina,tint.inputs[0])
    rough=p.inputs['Roughness']
    wire(mathop('ADD',mathop('MULTIPLY',patina,.64,-438,-435),rough.default_value-.32,-187,-435),rough)
    bump=node('Bump',304,-430)
    bump.inputs['Strength'].default_value=.31
    bump.inputs['Distance'].default_value=.012 if m!=H else .002
    wire(grain,bump.inputs['Height'])
    wire(bump.outputs[0],p.inputs['Normal'])
    g=node('NewGeometry',-1260,-680)
    edge=mathop('SUBTRACT',g.outputs['Pointiness'],.5,-978,-633)
    edge=mathop('MULTIPLY',edge,1.04,-715,-645)
    mix=mathop('ADD',edge,grain,-476,-160)
    mask=node('ValToRGB',-231,112)
    wire(mix,mask.inputs[0])
    for e,x,c in zip(mask.color_ramp.elements,[.716,.926],[(0,0,0,1),(.344,.322,.291,1)]):
        e.position=x
        e.color=c
    mask.color_ramp.elements.new(.776).color=(.116,.069,.038,1)
    blend=node('MixRGB',124,363)
    blend.blend_type='ADD'
    blend.inputs[0].default_value=.55
    wire(tint.outputs[0],blend.inputs[1])
    wire(mask.outputs[0],blend.inputs[2])
    wire(blend.outputs[0],p.inputs['Base Color'])
for m in [A,B,C,D,H,Y,patch,rim,brass]:weather(m)
# Indoor service bay, with the entire set in its own collection outside the GLB.
concrete=mat('Hangar • beton','535558',.19,.314)
wall=mat('Hangar • duvar','61666b',.13,.72)
girder=mat('Hangar • çelik','373b3d',.44,.5)
pane=mat('Hangar • gökyüzü','d4e5f4',0,.3,1.41)
weather(concrete)
for n in concrete.node_tree.nodes:
    if n.type=='TEX_NOISE':n.inputs['Scale'].default_value*=.08
part(hangar,'Hangar • zemin',(0,0,0))
box((0,0,-.103),(100,110,.2),concrete,0)
for i in range(-6,7):
    for a in [0,1]:
        box((i*6*a,i*6*(1-a),-.003),(.024 if a else 90,90 if a else .024,.002),girder,0)
for s in [-1,1]:
    for j in range(-6,7):
        box((s*11.88,j*3,0),(.094,1.79,.003),Y,0)
part(hangar,'Hangar • cephe',(0,0,0))
for i in range(-5,6):
    x=i*5
    box((x,20,12),(4.973,.47,24),wall,0)
    box((x+2.5,19.56,12),(.35,.67,24),girder,.04)
    for j in range(6):
        box((x+j*.773-1.963,19.74,13),(.052,.11,21),girder,0)
    box((x,19.42,16.5),(4.55,.145,4.8),pane,.055)
    for j in range(-3,4):
        box((x+j*.75,19.3,16.5),(.074,.159,5),girder,0)
    for j in range(-2,3):
        box((x,19.3,16.5+j*1.2),(4.69,.16,.093),girder,0)
    box((x,18.6,6),(5.01,2.03,.28),girder,.028)
    for h in [6.64,7.17]:
        seam((x-2.51,17.62,h),(x+2.51,17.62,h),.045,Y)
    for j in range(5):
        seam((x+j-2,17.62,6),(x+j-2,17.62,7.17),.039,Y)
    if i%3!=0:continue
    box((x,19.18,1.39),(2.23,.55,2.77),girder,.056)
    box((x,18.88,1.24),(1.99,.13,2.47),C,.038)
    for j in [-1,1]:
        box((x+j*.49,18.806,1.737),(.65,.026,.572),K,.012)
        box((x+j*.134,18.737,1.093),(.213,.125,.076),rim,.008)
for s in [-1,1]:
    box((s*23,0,11),(.6,42,22),wall,0)
    for i in range(-4,4) if s<0 else []:
        box((s*22.57,i*5,12),(.133,4.8,17),pane,0)
        for j in range(5):
            box((s*22.39,i*5+j-2,12),(.214,.088,17),girder,0)
        for j in range(9):
            box((s*22.39,i*5,4+j*2),(.214,5.01,.124),girder,0)
box((0,0,23.88),(60,56,.45),girder,0)
for i in range(-3,5):
    y=i*4.5
    for z in [20.25,22.94]:
        box((0,y,z),(48,.28,.331),girder,.023)
    for j in range(20):
        link((-22+j*2.2,y,20.25+j%2*2.69),(-19.8+j*2.2,y,22.94-j%2*2.69),.16,.16,girder,0)
    for x in [-16,-8,0,8,16]:
        cz(x,y,20,.383,.252,girder)
        cz(x,y,19.862,.327,.055,pane)
part(hangar,'Hangar • bakım bölümü',(0,0,0))
# Hangar services stay outside the model export.
for s in [-1,1]:
    for i in range(-4,5):
        y=4.5*i
        box((s*22.46,y,11),(.55,.425,22),girder,.028)
        link((s*22.39,y,16.2),(s*18.06,y,20.33),.325,.298,girder,.017)
    for h in [5.212,5.552,12.42]:
        rod((s*22.01,-18,h),(s*22.01,19.61,h),.111,girder,12,0)
for i in range(-5,6):
    box((i*5,19.43,3.695),(5,.38,.26),girder,.015)
    for j in [-1,1]:
        box((i*5+j*1.98,19.23,3.481),(.038,.069,6.72),girder,0)
for x in [-18,-9,1,13.5,19]:
    box((x,18.33,1.558),(3.63,.551,3.116),girder,.048)
    for j in range(22):
        box((x,18.035,.066+j*.134),(3.26,.127,.118),wall,.008)
    box((x,17.983,3.076),(1.47,.188,.078),pane,.018)
    for k in [-1,1]:
        cz(x+k*1.927,17.573,.534,.052,1.068,Y,12,0)
        cz(x+k*1.927,17.573,.849,.056,.198,C,12,0)
for x,y in [(-12,9),(17,13),(19,9),(19,5),(-14,11)]:
    box((x,y,.79),(2.46,1.54,1.498),C,.077)
    for z in [.143,1.48]:
        box((x,y,z),(2.513,1.61,.116),girder,.022)
    for i in range(9):
        box((x+.261*(i-4),y-.776,.793),(.058,.071,1.322),girder,0)
    for k in [-1,1]:
        box((x+k*1.162,y-.776,.793),(.118,.102,1.322),Y,.011)
for j in range(22):
    y=9.29+j*.339
    h=.272*(j+1)
    box((20,y,h),(1.944,.362,.093),girder,.013)
    if j%3==0:
        for x in [19.085,20.915]:seam((x,y,h),(x,y,h+1.027),.042,Y)
for x in [19.085,20.915]:
    seam((x,9.29,1.3),(x,16.41,7.01),.049,Y)
    link((x,9.29,.081),(x,16.41,5.798),.163,.249,girder,.015)
box((20,17.15,5.955),(2.067,1.567,.157),girder,.021)
flush()
def aim(o,p,q):
    o.location=p
    o.rotation_euler=(V(q)-V(p)).to_track_quat('-Z','Y').to_euler()
def area(p,q,w,r,c):
    d=b.data.lights.new('Hangar','AREA')
    d.energy=w
    d.color=c
    d.shape='DISK'
    d.size=r
    o=b.data.objects.new('Hangar',d)
    hangar.objects.link(o)
    aim(o,p,q)
area((-16,-7,19),(0,0,7),15500,8,(1,.883,.737))
area((14,-12,13),(0,0,8),5350,12,(.773,.862,1))
area((8,9,19),(0,0,9),13900,9,(.81,.87,1))
area((-17,8,13),(0,0,7),7900,9,(1,.88,.758))
area((2,-19,8),(0,0,8),2350,11,(1,.954,.892))
area((0,6,15),(0,19,6),3300,15,(.73,.85,1))
def camera(name,p,q,lens):
    d=b.data.cameras.new(name)
    d.lens=lens
    o=b.data.objects.new(name,d)
    hangar.objects.link(o)
    aim(o,p,q)
    return o
hero=camera('V3 • Ön',(-12,-36.8,8.45),(.12,-1.5,8.35),50)
close=camera('V3 • Servis',(-8.6,-18.3,11.8),(-1.08,-3,11.76),57)
S.camera=hero
S.render.engine='CYCLES'
S.render.resolution_x=1920
S.render.resolution_y=1440
S.render.resolution_percentage=100
S.cycles.samples=16
S.cycles.use_denoising=True
S.cycles.max_bounces=4
S.cycles.diffuse_bounces=2
S.view_settings.exposure=-1.09
for node in S.world.node_tree.nodes:
    if node.type=='BACKGROUND':node.inputs[1].default_value=.32
S.view_settings.look='AgX - Medium High Contrast'
S.render.image_settings.file_format='PNG'
S.render.image_settings.color_mode='RGB'
S.render.film_transparent=False
S.render.use_border=False
S.render.use_crop_to_border=False
S.render.filepath=str(out)+'.png'
for a in b.context.screen.areas:
    if a.type=='VIEW_3D':
        sp=a.spaces.active
        sp.camera=hero
        sp.region_3d.view_perspective='CAMERA'
        sp.region_3d.view_camera_zoom=5
        sp.overlay.show_overlays=False
        sp.shading.color_type='MATERIAL'
        sp.shading.show_cavity=True
        sp.shading.cavity_type='WORLD'
if os.getenv('PREVIEW'):
    S.cycles.samples=3
    S.render.resolution_percentage=48
    S.render.filepath='/tmp/v3-preview.png'
    b.ops.render.render(write_still=True)
else:
    b.context.view_layer.update()
    dg=b.context.evaluated_depsgraph_get()
    assert S.ray_cast(dg,pilot.matrix_world.translation,(0,-1,0))[4].name=='Zırhlı cam'
    for name in ['hull','arm','optic']:
        target=O[name]
        eye=pilot.matrix_world.translation
        assert S.ray_cast(dg,eye,(target.matrix_world.translation-eye).normalized())[4]==target
    assert all(O[n] in body.children_recursive for n in ['Pilot','GAFTI • Koltuk','Sol pedal','Nişan kolu','Servis • ızgara ve korkuluk'])
    for o in outer:
        if o.name.startswith(('Taban.','Parmak ')):
            assert abs(min((o.matrix_world@v.co).z for v in o.data.vertices)-.01)<.002
    lo,hi=[f((o.matrix_world@v.co).z for o in outer+list(detail.objects) for v in o.data.vertices) for f in (min,max)]
    print('HEIGHT',hi-lo,'TECH',person.dimensions.z,flush=True)
    assert abs(hi-lo-16.85)<.03 and abs(person.dimensions.z-1.8)<.02
    S.render.filepath='//GAFTI-5-V3.png'
    b.ops.object.select_all(action='DESELECT')
    b.ops.wm.save_as_mainfile(filepath=str(out)+'.blend',compress=True)
    for o in S.objects:
        if o.type in ('MESH','FONT','CURVE','EMPTY') and not o.hide_render and hangar not in o.users_collection and stage not in o.users_collection:
            o.select_set(True)
    # glTF has no Cycles pointiness node. Use PBR defaults for the procedural finishes.
    restore=[]
    for m in paints+[rim]+[b.data.materials[n] for n in ['Koyu grafit • döküm','Mat siyah emaye','Gri yeşil • anotlu','Eskitilmiş bağlantı','Elastomer','Oksit kırmızı']]:
        p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        for k in ['Base Color','Roughness','Normal']:
            pin=p.inputs[k]
            for l in list(pin.links):
                restore.append((m,l.from_socket,pin))
                m.node_tree.links.remove(l)
    b.ops.export_scene.gltf(filepath=str(out)+'.glb',use_selection=True,export_apply=True)
    for m,source,pin in restore:m.node_tree.links.new(source,pin)
    data=out.with_suffix('.glb').read_bytes()
    meta=json.loads(data[20:20+int.from_bytes(data[12:16],'little')])
    assert len(meta['images'])>=5 and all('bufferView' in a for a in meta['images'])
    print('GLB',len(meta['nodes']),'nodes',sum(meta['accessors'][p['indices']]['count']//3 for m in meta['meshes'] for p in m['primitives']),'triangles',flush=True)
    src=base.with_suffix('.html').read_text()
    src=re.sub('(?<=application/octet-stream>)[^<]+',base64.b64encode(data).decode(),src)
    src=src.replace('Kokpit 04','V3').replace('KOKPİT &nbsp; / &nbsp; 04','V3 &nbsp; / &nbsp; 16,85 M')
    src=src.replace('<button>Pilot','<button>Ön</button><button>Arka</button><button>Servis</button><button>Pilot')
    src=src.replace('<button>Dış</button>','').replace(',[[-19,12.3,44],[0,8,1],36]','')
    src=src.replace('[[0,12.713','[[-13,8.45,40.5],[.69,7.99,1.5],53],[[20,13,-38],[0,8,0],42],[[-8.6,11.8,18.3],[-1.08,11.76,3],48],[[0,12.713')
    src=src.replace('max-width:1410px','max-width:1510px').replace('max-width:1090px','max-width:1230px')
    src=src.replace("Math.min(1.64,t.aspect)","(x<=2?Math.min(1.38,t.aspect):Math.min(1.64,t.aspect))")
    out.with_suffix('.html').write_text(src)
    if not os.getenv('EXPORT_ONLY'):
        b.ops.render.render(write_still=True)
        S.camera=close
        S.render.resolution_x=1600
        S.render.resolution_y=1000
        S.render.filepath='//GAFTI-5-V3-servis.png'
        b.ops.render.render(write_still=True)
