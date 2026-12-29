"""Tag the exact V5 nodes before Godot sanitizes names. Preserve source and embedded resources."""
from pathlib import Path
import struct, json
root = Path(__file__).resolve().parent
raw = (root/'GAFTI-5-V5.glb').read_bytes()
end = 20 + struct.unpack_from('<I',raw,12)[0]
data = json.loads(raw[20:end])
nodes = data['nodes']
assert len(nodes)==1755 and nodes[1724]['name']=='Gövde • Dönüş yatağı'
for i,node in enumerate(nodes):
    node.setdefault('extras',{})['v5']=i
    node['extras']['original']=node['name']
# Bay 05 carries world-space pivots as local values in the V5 export.
for node in nodes[968:991]:
    x,y,z=node['translation']
    if y>9:
        node['translation']=[z-1.525,y-10,-1.595-x]
        node.pop('rotation',None)
payload=json.dumps(data,ensure_ascii=False,separators=(',',':')).encode()
payload += b' '*(-len(payload)%4)
(root/'godot/v5.glb').write_bytes(raw[:8]+struct.pack('<II',20+len(payload)+len(raw)-end,len(payload))+b'JSON'+payload+raw[end:])
