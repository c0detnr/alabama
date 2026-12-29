"""Render the boarding position without changing the saved operational pose."""
import bpy
from math import radians
from mathutils import Vector
from pathlib import Path

scene=bpy.context.scene
objects=scene.objects
lift=objects['Asansör • Platform']
lift.location.z+=lift['min']
for side in ('port','starboard'):
    door=objects['M5 Door '+side]
    door.rotation_euler.z+=radians(door['max']+door['min'])
tech=objects['Teknisyen • 1,80 m']
tech.location=(.06,3.85,.194)
tech.rotation_euler.z=0
scene.camera=cam=objects['V5 asansor']
cam.location=(-3.28,8.43,2.08)
cam.rotation_euler=(Vector((0,3.91,1.03))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=42
scene.render.resolution_x=1280
scene.render.resolution_y=800
scene.cycles.samples=6
scene.view_settings.exposure=-.92
scene.render.filepath=str(Path(__file__).with_name('GAFTI-5-V5-binis.png'))
bpy.ops.render.render(write_still=True)
