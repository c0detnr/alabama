"""Keep the Cycles source intact and export the operational pose for glTF."""
import bpy as b
import json
from v5_preview import build

def save(out):
    scene=b.context.scene
    scene.frame_set(3)
    for title,prefix in [('Dış gövde',('01   Gö','02   S','03   O','04   Y','09   /')),
                         ('İç donanım',('01   /','02   /','03   /','05   /','06   /','07   /','B5 ','M5 ','P5 '))]:
        group=b.data.collections.new('V5 • '+title)
        for c in list(scene.collection.children):
            if c.name.startswith(prefix):
                group.children.link(c)
                scene.collection.children.unlink(c)
        scene.collection.children.link(group)
    b.ops.object.select_all(action='DESELECT')
    b.ops.file.pack_all()
    b.ops.wm.save_as_mainfile(filepath=str(out)+'.blend',compress=True)
    for o in scene.objects:
        if o.type in {'MESH','FONT','CURVE','EMPTY'} and not o.hide_render and not any(
            c.name.startswith(('05   Stüdyo','10   /')) for c in o.users_collection):
            o.select_set(True)
    ids=[o['interaction_id'] for o in b.context.selected_objects if 'interaction_id' in o]
    assert len(ids)==len(set(ids))
    restore=[]
    glb=out.with_suffix('.glb')
    try:
        for m in b.data.materials:
            if not m.node_tree:continue
            for p in m.node_tree.nodes:
                if p.type!='BSDF_PRINCIPLED':continue
                for key in ('Base Color','Roughness','Normal'):
                    pin=p.inputs[key]
                    if not pin.links:continue
                    link=pin.links[0]
                    if link.from_node.type in ('TEX_IMAGE','NORMAL_MAP'):continue
                    restore.append((m.node_tree.links,pin,link.from_socket))
                    m.node_tree.links.remove(link)
                    if m.name in ('optic','arm','hull') and key=='Base Color':
                        m.node_tree.links.new(restore[-1][2].node.inputs[1].links[0].from_socket,pin)
        b.ops.export_scene.gltf(filepath=str(glb),use_selection=True,export_apply=True,
                                export_extras=True,export_animations=False)
    finally:
        for links,pin,source in restore:links.new(source,pin)
    with glb.open('rb') as f:
        assert f.read(4)==b'glTF'
        f.seek(12)
        length=int.from_bytes(f.read(4),'little')
        assert f.read(4)==b'JSON'
        data=json.loads(f.read(length))
    nodes=data['nodes']
    assert set(ids)=={o.get('extras',{}).get('interaction_id') for o in nodes}- {None}
    assert all('bufferView' in i for i in data['images'])
    assert len({data['textures'][m['normalTexture']['index']]['source'] for m in data['materials'] if 'normalTexture' in m})==5
    assert not any(o['name'].startswith(('Hangar','Teknisyen','Uzak arazi')) for o in nodes)
    tris=[sum(data['accessors'][p['indices']]['count']//3 for p in m['primitives']) for m in data['meshes']]
    print('V5 totals',len(scene.objects),'scene objects',len(nodes),'GLB nodes',
          sum(tris[o['mesh']] for o in nodes if 'mesh' in o),'triangles',
          len(data['materials']),'materials',len(data['images']),'images',len(ids),'controls')
    build(glb,json.loads(out.with_name('v5_views.json').read_text()),out.with_suffix('.html'))
