"""Run on the integrated V5 blend, with doors and hatch open. Does not edit the file."""
import bpy
from mathutils import Vector as V
from math import ceil
from bpy_extras.object_utils import world_to_camera_view

scene = bpy.context.scene
dg = bpy.context.evaluated_depsgraph_get()
objects = scene.objects
tech = objects['Teknisyen • 1,80 m']
assert abs(tech.dimensions.z - 1.8) < .02
points = [v.co * (1.8 / tech.dimensions.z) for v in tech.data.vertices]
body = objects['Gövde • Dönüş yatağı']
outer = [o for c in bpy.data.collections if c.name.startswith('09   /   V3') or
         (c.name[:2] in ('01','02','03','04') and ' / ' not in c.name)
         for o in c.objects if o.type == 'MESH']
z = [(o.matrix_world @ v.co).z for o in outer for v in o.data.vertices]
print('Height %.3f m, mannequin %.3f m (scaled to 1.80 m), width %.3f m' %
      (max(z)-min(z),tech.dimensions.z,tech.dimensions.x))
assert abs(max(z)-min(z)-16.85) < .03

def ray(p,d,length=50):
    return scene.ray_cast(dg,p,d,distance=length)

def span(p,d):
    return (ray(p,d)[1] - ray(p,-V(d))[1]).length

print('Door at Y 2.76: %.3f × %.3f m' % (span((0,2.76,10),(1,0,0)),span((0,2.76,10),(0,0,1))))
print('Ladder landing width at Z 12: %.3f m' % span((1.61,1.66,12),(1,0,0)))
print('Armrests at Z 12.15: %.3f m' % span((0,-2.36,12.15),(1,0,0)))

# Sweep the technician's transverse profile along each straight section.
def samples(a,b):
    count = ceil((b-a)/.055)
    for i in range(count+1):
        yield a+(b-a)*i/count

def passage(name, start, end):
    delta = V(end)-V(start)
    d = delta.normalized()
    blocked = {}
    def check(origin, length):
        hit,point,_,_,o,_ = ray(origin,d,length)
        if hit:
            blocked.setdefault(o.name,point)
    if d.z:
        # Vertical clearance through the open hatch, torso faces the rungs.
        for x in samples(-.36,.36):
            for y in samples(-.15,.17):
                check(V(start)+V((x,y,.02)),delta.z+1.78)
    else:
        side = V((-d.y,d.x,0))
        for h in samples(.05,1.80):
            w = max(abs(p.x) for p in points if abs(p.z-h)<.105)
            for u in samples(-w,w):
                check(V(start)+side*u+V((0,0,h)),delta.length)
    print(name,blocked or 'clear',flush=True)
    return not blocked

tests = [
    ('Lift to core',(0,4.4,8.98),(0,-.52,8.98)),
    ('Ladder approach',(0,1.68,8.98),(1.61,1.68,8.98)),
    ('Climb',(1.61,1.68,8.98),(1.61,1.68,11.52)),
    ('Landing',(1.61,1.68,11.52),(1.61,.82,11.52)),
    ('Bridge',(1.61,.82,11.52),(0,.82,11.52)),
    ('To boarding step',(0,.82,11.52),(0,-.94,11.52)),
    ('Raised step',(0,-.94,11.69),(0,-1.32,11.69)),
]
clear = [passage(*test) for test in tests]

def pos(o):
    return o.matrix_world.translation

targets = [objects[k] for k in ('arm','optic','hull')]
targets += [o for o in objects if o.get('control_type')=='gauge' or
            (' • F' in o.name and o.get('control_type')=='push')]
assert len(targets)==22
for name in ('pilot','alcak','sol-goz','sag-goz'):
    cam = objects['V5 '+name]
    eye = pos(cam)
    assert ray(eye,(0,-1,0))[4].name=='Zırhlı cam'
    for target in targets:
        first = ray(eye,pos(target)-eye)[4]
        assert first == target or first.parent == target,(name,target,first)
        x,y,z = world_to_camera_view(scene,cam,pos(target))
        assert 0<x<1 and 0<y<1 and z>0,(name,target,x,y)
    print(name,'front glass and 22 sight lines clear')

# Seated anthropometric reference points relative to the pilot eye and seat base.
def reach(label,targets,origin):
    values = []
    for o in targets:
        p = pos(o)
        values.append((V((abs(p.x),p.y,p.z))-origin).length)
    print(label,'%.3f–%.3f m' % (min(values),max(values)))
    return max(values)

shoulder = pos(objects['V5 pilot']) + V((.20,.085,-.22))
hip = pos(objects['GAFTI • Koltuk']) + V((.13,0,.565))
assert reach('Stick thumb switches',[o for o in objects if o.name.startswith('Başparmak modülü')],shoulder)<.76
assert reach('Pedal pivots',[o for o in objects if o.get('control_type')=='pedal'],hip)<.99
assert reach('Overhead controls',[o for o in objects if o.get('control_type') in ('toggle','push','rotary','guard') and o.parent.name.startswith('B5 Tavan')],shoulder)<.90
reach('MFD buttons (lean required)',[o for o in objects if o.get('control_type')=='push' and o.name.startswith(('arm •','optic •','hull •'))],shoulder)
assert all(clear)

# Test both lift stops and an intermediate pose without saving a modified pose.
lift = objects['Asansör • Platform']
doors = [objects['M5 Door '+side] for side in ('port','starboard')]
from math import radians
for fraction in (0,.5,1):
    lift.location.z += lift['min']*fraction
    for door in doors:
        door.rotation_euler.z += radians(door['min']+door['max'])*fraction
    bpy.context.view_layer.update()
    for o in objects:
        if 'span' in o:
            tip = o.matrix_world @ V((0,o['span'],0))
            assert (tip-pos(objects[o['anchor']])).length<.001, o.name
    if fraction==1:
        assert min((lift.matrix_world @ v.co).z for v in lift.data.vertices)>0
        print('Lower stop tread %.3f m' % ray((0,3.9,1.8),(0,0,-1))[1].z)
    lift.location.z -= lift['min']*fraction
    for door in doors:
        door.rotation_euler.z -= radians(door['min']+door['max'])*fraction
bpy.context.view_layer.update()
print('Lift and door linkage checks passed')
