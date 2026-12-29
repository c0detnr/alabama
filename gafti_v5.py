"""Build the integrated model. Run with GAFTI-5-V3.blend open in a background Blender process."""
import bpy as b, os,sys,json
from mathutils import Vector as V
from pathlib import Path
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
s=b.context.scene;O=b.data.objects
body=O['Gövde • Dönüş yatağı']
views=json.loads((root/'v5_views.json').read_text())
out=root/'GAFTI-5-V5'
preview=os.getenv('DRAFT')
def group(name):
 c=b.data.collections.new(name);s.collection.children.link(c)
 return c
def cameras():
 c=group('V5 • Optikler')
 for n,(p,q,l) in views.items():
  d=b.data.cameras.new('V5 '+n)
  o=O.new('V5 '+n,d);c.objects.link(o)
  o.parent=body;o.matrix_parent_inverse=body.matrix_world.inverted()
  o.location=p;o.rotation_euler=(V(q)-V(p)).to_track_quat('-Z','Y').to_euler()
  d.lens=l;d.clip_start=.015;d.clip_end=500
  if n=='kesit':d.type='ORTHO';d.ortho_scale=13.3;d.clip_start=13.971;d.clip_end=16.43
 s.camera=O['V5 pilot']
 for a in b.context.screen.areas:
  if a.type=='VIEW_3D':
   sp=a.spaces.active;sp.camera=s.camera;sp.region_3d.view_perspective='CAMERA'
   sp.shading.color_type='TEXTURE';sp.region_3d.view_camera_zoom=5
def render():
 s.cycles.samples=int(os.getenv('SPP','2' if preview else '7'))
 s.render.resolution_percentage=100
 s.render.resolution_x=int(os.getenv('WIDTH','736' if preview else '1440'))
 s.render.resolution_y=round(s.render.resolution_x*.625)
 s.cycles.use_denoising=True
 s.cycles.max_bounces=4
 s.cycles.transparent_max_bounces=10
 s.cycles.use_adaptive_sampling=True
 s.render.use_persistent_data=True
 for n in os.getenv('VIEWS',','.join(views)+',soguk,yardimci,acil').split(','):
  frame={'soguk':1,'yardimci':2,'acil':4}.get(n,3)
  s.frame_set(frame)
  for o in s.objects:
   if o.name.startswith("Kesit ışığı"):o.hide_render=n!="kesit"
  s.camera=O['V5 '+(n if frame==3 else 'pilot')]
  s.view_settings.exposure=-1.15 if n in ('dis','arka-dis','asansor') else -.58
  s.render.filepath=('/tmp/v5-' if preview else str(out)+'-')+n+'.png'
  b.ops.render.render(write_still=True)
def build():
 assert Path(b.data.filepath)==root/'GAFTI-5-V3.blend'
 import v5_bridge,v5_pilot,v5_machinery,v5_lighting
 s.name='GAFTI-5 • V5'
 s.unit_settings.system='METRIC'
 v5_machinery.build()
 v5_pilot.build()
 v5_bridge.build()
 cameras()
 import v5_finish
 v5_finish.build()
 v5_lighting.build(group('V5 • Aydınlatma'))
 v5_lighting.horizon()
 v5_lighting.section_fill()
 s.view_settings.exposure=-.58
 s.render.resolution_x=1600;s.render.resolution_y=1000
 s.render.filepath='//GAFTI-5-V5-pilot.png'
 b.context.view_layer.update()
if __name__=='__main__':
 if not os.getenv('RENDER_ONLY'):
  build()
  if not preview:
   import v5_export
   v5_export.save(out)
 if not os.getenv('NO_RENDER'):render()
