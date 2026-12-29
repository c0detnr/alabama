"""Object-space box UVs and packed tangent normals. Wear masks are source-only."""
import bpy as b
import numpy as np
from math import tau
from pathlib import Path
def uv(me):
 if me.uv_layers or not me.polygons:return
 def read(a,field,d,dtype):
  tmp=np.empty(len(a)*d,dtype=dtype)
  a.foreach_get(field,tmp)
  return tmp.reshape(-1,d)
 coords=read(me.vertices,'co',3,np.float32)
 norm=read(me.polygons,'normal',3,np.float32)
 axes=np.argmax(np.abs(norm),axis=1)
 lengths=read(me.polygons,'loop_total',1,np.int32).flatten()
 loops=read(me.loops,'vertex_index',1,np.int32).flatten()
 a=np.repeat(axes,lengths)
 p=coords[loops]
 i=np.arange(len(a))
 u=p[i,(a+1)%3]*np.repeat(np.where(norm[np.arange(len(norm)),axes]<0,-1.,1.),lengths)
 v=p[i,(a+2)%3]
 layer=me.uv_layers.new(name='Surface')
 layer.data.foreach_set('uv',np.column_stack([u,v]).astype('f').ravel()*2.5)
 me.update()
def normal_maps():
 # All maps repeat every 400 mm. Separate warp, weft, brushed line and elastomer grain.
 n=512
 rng=np.random.default_rng(121)
 y,x=np.mgrid[0:n,0:n]*tau/n
 weave=np.sin(x*96)*np.cos(y*96)
 noise=rng.normal(size=x.shape)
 scratches=np.zeros_like(x)
 for _ in range(110):
  i,j=rng.integers(0,n,2)
  length=rng.integers(6,81);r=np.arange(length)
  scratches[(i+(r*rng.normal(0,.34)).astype(int))%n,(j+r)%n]-=np.sin(r*np.pi/length)*.7
 fields={'canvas':.43*weave+.074*noise,'steel':.086*rng.standard_normal((n,1))+.024*noise+.17*scratches,
 'rubber':.134*noise+.032*np.sin(x*160),'armor':.059*noise+.36*scratches,'glass':.041*scratches}
 results={}
 for k,f in fields.items():
  vec=np.stack([(np.roll(f,1,q)-np.roll(f,-1,q))*.5 for q in (1,0)]+[np.ones_like(f)],axis=-1)
  vec/=np.linalg.norm(vec,axis=-1,keepdims=True)
  rgba=np.concatenate([.5+.5*vec,np.ones((n,n,1))],axis=2)
  im=b.data.images.new('V5_'+k+'_normal',width=n,height=n,alpha=False)
  im.colorspace_settings.name='Non-Color'
  im.pixels.foreach_set(rgba.astype('f').ravel())
  im.filepath_raw='//V5_'+k+'_normal.png';im.file_format='PNG'
  im.pack();results[k]=im
 return results
def build():
 maps=normal_maps()
 def family(name):
  if name.startswith(('B5 ','M5 ','P5 ')):
   if any(k in name for k in ('Keçe','Canvas','webbing','Örgü','Insulation')):return 'canvas'
   if any(k in name for k in ('Steel','steel','Çelik','Kavrama')):return 'steel'
   if any(k in name for k in ('Rubber','Leather')):return 'rubber'
   if any(k in name for k in ('Enamel','Döküm','Kaplama','Karbon','Gunmetal','Astar','Oxide','Supply','Ochre','ochre','Uyarı','Kilit')):return 'armor'
  if name=='Köprü • Lamine':return 'glass'
  if name in ['Gri yeşil • anotlu','Koyu grafit • döküm','Mat siyah emaye','Saha grisi','Meneviş']:return 'armor'
  if name in ['Elastomer','Kauçuk','EPDM']:return 'rubber'
  if name in ['Çelik','Alüminyum','Eskitilmiş bağlantı']:return 'steel'
 for o in b.context.scene.objects:
  if o.type=='MESH' and any(m and family(m.name) for m in o.data.materials):uv(o.data)
 for m in b.data.materials:
  k=family(m.name)
  if not k:continue
  tree=m.node_tree;nodes=tree.nodes;wire=tree.links.new
  p=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
  def node(t,x,y):
   n=nodes.new('ShaderNode'+t);n.location=(p.location.x+x,p.location.y+y)
   return n
  tex=node('TexImage',-646,-965);tex.image=maps[k]
  norm=node('NormalMap',-278,-757)
  norm.inputs[0].default_value=.74 if k=='canvas' else .53
  wire(tex.outputs[0],norm.inputs['Color']);wire(norm.outputs[0],p.inputs['Normal'])
  if not m.name.startswith(('B5 ','M5 ','P5 ')):continue
  coord=node('TexCoord',-1617,250)
  noise=node('TexNoise',-1385,244)
  wire(coord.outputs['Object'],noise.inputs[0])
  noise.inputs['Scale'].default_value={'armor':7,'steel':18,'canvas':28,'rubber':37}[k]
  noise.inputs['Detail'].default_value=5
  noise.inputs['Roughness'].default_value=.69
  patina=node('ValToRGB',-963,437)
  for e,at,gain in zip(patina.color_ramp.elements,[.274,.729],[.54,1.36]):
   e.position=at;e.color=tuple(v*gain for v in m.diffuse_color[:3])+(1,)
  wire(noise.outputs[0],patina.inputs[0]);rgb=patina.outputs[0]
  variable=node('MapRange',-645,-224)
  r=p.inputs['Roughness'].default_value
  for a,v in zip([1,2,3,4],[.236,.781,min(.98,r+.16),max(.16,r-.106)]):variable.inputs[a].default_value=v
  wire(noise.outputs[0],variable.inputs[0]);wire(variable.outputs[0],p.inputs['Roughness'])
  if k=='armor':
   edge=node('NewGeometry',-1391,-144)
   pat=node('Math',-976,-161);pat.operation='MULTIPLY_ADD'
   wire(edge.outputs['Pointiness'],pat.inputs[0]);pat.inputs[1].default_value=1.47
   wire(noise.outputs[0],pat.inputs[2])
   fleck=node('ValToRGB',-623,192)
   for e,t in zip(fleck.color_ramp.elements,[1,1]):e.position=t
   bias=node('Math',-821,-127);bias.operation='SUBTRACT';bias.inputs[1].default_value=.717
   wire(pat.outputs[0],bias.inputs[0]);wire(bias.outputs[0],fleck.inputs[0])
   for e,t,col in zip(fleck.color_ramp.elements,[.724,.921],[(0,0,0,1),(.328,.311,.273,1)]):e.position=t;e.color=col
   fleck.color_ramp.elements.new(.788).color=(.079,.047,.022,1)
   mix=node('MixRGB',-273,264);mix.blend_type='ADD';mix.inputs[0].default_value=.62
   wire(rgb,mix.inputs[1]);wire(fleck.outputs[0],mix.inputs[2]);rgb=mix.outputs[0]
  wire(rgb,p.inputs['Base Color'])
