"""Four stepped lighting cues stored on the timeline, no external drivers."""
import bpy as b
from mathutils import Vector as V
s=b.context.scene
body=b.data.objects['Gövde • Dönüş yatağı']
def cue(pin,field,values):
 for i,value in enumerate(values,1):
  setattr(pin,field,value)
  pin.keyframe_insert(data_path=field,frame=i)
def build(c):
 s.frame_start=1;s.frame_end=4
 for i,t in enumerate(['01   Kapalı','02   Yardımcı','03   Görev','04   Acil'],1):
  s.timeline_markers.new(t,frame=i)
 for o in list(s.objects):
  if o.type=='LIGHT':
   if o.name.startswith('Dolgu'):b.data.objects.remove(o,do_unlink=True)
   elif not o.hide_render:cue(o.data,'energy',[o.data.energy*f for f in (.074,.38,1,.18)])
 def area(p,q,w,size,color,night=False,safety=False):
  d=b.data.lights.new('Kabin • '+str(p),'AREA')
  d.shape='DISK';d.size=size
  o=b.data.objects.new('Acil' if safety else 'Çalışma',d);c.objects.link(o)
  o.parent=body;o.matrix_parent_inverse=body.matrix_world.inverted()
  o.location=p;o.rotation_euler=(V(q)-V(p)).to_track_quat('-Z','Y').to_euler()
  cue(d,'energy',[w*f for f in ((.115,.09,.004,1) if safety else ((.024,.35,1,.084) if night else (0,.19,1,.024)))])
  d.color=color
 for side in [-1,1]:
  for y in [-.42,1.42]:
   area((side*.76,y,11.09),(side*.94,y,9.35),59,1.04,(.83,.926,1),side<0)
  for y in [-1.42,.96]:
   area((side*.94,y,13.72),(side*1.4,y,11.57),66,.84,(.99,.89,.747),side<0)
  area((side*1.18,-2.75,13.11),(side*.34,-2.65,11.97),28,.697,(1,.783,.514) if side<0 else (.7,.849,1),side<0)
  area((side*.976,-2.294,13.067),(side*.3,-3.08,12.01),32,.37,(1,.036,.013),False,True)
 area((1.54,1.595,10.977),(1.626,2.151,10.853),8,.63,(1,.85,.64),True)
 area((1.56,2.29,11.88),(1.46,1.48,10.76),25,.48,(1,.63,.346),True)
 area((0,2.24,10.91),(0,.64,9.64),94,.608,(1,.052,.014),False,True)
 area((0,2.24,13.26),(0,.34,11.97),81,.48,(1,.044,.013),False,True)
 area((0,.66,13.59),(0,2.33,12.6),46,.8,(.75,.885,1))
 area((0,-2.51,12.936),(0,-3.214,12.069),36,.79,(.803,.88,1),True)
 area((0,-2.448,12.365),(0,-2.906,13.156),7,.61,(.793,.884,1),True)
 area((0,-2.698,11.849),(0,-3.214,11.549),3,.4,(.489,.712,1))
 area((.53,-1.353,13.045),(0,-2.34,12.23),44,.57,(1,.681,.395))
 area((.156,1.694,10.54),(0,-1.473,10.34),30,1.1,(1,.745,.52))
 area((0,4.279,11.637),(0,2.653,9.2),40,.65,(1,.751,.48),True)
 for m in b.data.materials:
  if not m.node_tree:continue
  p=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
  if not p:continue
  k=p.inputs['Emission Strength']
  if not k.default_value:continue
  seq=(0,.35,1,.09)
  if m.name in ['arm','optic','hull']:
   seq=(0,.55 if m.name=='hull' else 0,1,.46 if m.name=='hull' else 0)
   slot=p.inputs['Base Color']
   if slot.links:
    n=m.node_tree.nodes.new('ShaderNodeMixRGB')
    n.location=(-316,-191)
    m.node_tree.links.new(slot.links[0].from_socket,n.inputs[1])
    n.inputs[2].default_value=(.002,.004,.004,1)
    m.node_tree.links.new(n.outputs[0],slot)
    cue(n.inputs[0],'default_value',[1 if f==0 else 0 for f in seq])
   else:
    color=tuple(slot.default_value)
    cue(slot,'default_value',[color if f else (.002,.004,.004,1) for f in seq])
  if m.name in ['Uyarı','M5 Red','B5 Acil']:
   cue(k,'default_value',[.15,.38,.45,4]);continue
  if m.name in ['B5 Lamba','M5 Lamp']:seq=(0,.22,1,.002)
  if m.name in ['M5 Status','M5 Display','volt','B5 Yazı','İbre']:seq=(0,.78,1,.36)
  if m.name.startswith('Hangar'):seq=(.05,.35,1,.13)
  cue(k,'default_value',[f*k.default_value for f in seq])
 bg=next(n for n in s.world.node_tree.nodes if n.type=='BACKGROUND')
 bg.inputs[0].default_value=(.489,.672,.822,1)
 cue(bg.inputs[1],'default_value',[.16,.46,1.22,.226])
 s.frame_set(3)

def horizon():
 # A distant ridgeline visible through the open service bay. Never exported.
 from mathutils import noise
 from math import sin
 c=b.data.collections['10   /   Hangar']
 for j in range(3):
  w=451
  me=b.data.meshes.new('Sırt')
  o=b.data.objects.new('Uzak arazi',me);c.objects.link(o)
  m=b.data.materials.new('Hangar • uzak '+str(j));m.use_nodes=True
  p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
  rgb=(.098+.082*j,.161+.108*j,.186+.135*j,1)
  p.inputs['Base Color'].default_value=rgb
  p.inputs['Emission Color'].default_value=rgb
  cue(p.inputs['Emission Strength'],'default_value',[.03,.28,.74,.116])
  me.materials.append(m)
  verts=[]
  for k in range(15):
   for i in range(w):
    x=i-w//2
    t=k/14
    h=9+3*j+5*sin(x*.063+j*2)+noise.fractal(V((x*.037,j*11.3,t*1.7)),.74,2,6)*4.16
    verts.append((x,-61-45*j-18*t,h*t-3))
  me.from_pydata(verts,[],[(i,i+1,i+w+1,i+w) for i in range(14*w) if i%w<w-1])
  me.update()

def section_fill():
 c=b.data.collections['V5 • Aydınlatma']
 for y,z in [(-2.67,12.64),(.64,12.97),(.755,10.39),(1.81,12.53),(-1.18,10.09)]:
  d=b.data.lights.new('Kesit','AREA')
  d.energy=98;d.shape='DISK';d.size=1.63
  o=b.data.objects.new('Kesit ışığı',d);c.objects.link(o)
  o.location=(-.45,y,z);o.rotation_euler=V((1,0,-.24)).to_track_quat('-Z','Y').to_euler()
  o.hide_render=True
