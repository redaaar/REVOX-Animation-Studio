"""Generate a simple animated placeholder preview in Blender.

Usage:
blender -b -P blender/create_test_scene.py -- --output production/renders/preview.mp4

This is a technical test scene, not a finished character or episode.
"""
import argparse
import sys
from pathlib import Path
import bpy
from mathutils import Vector

def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="production/renders/preview.mp4")
    output = Path(parser.parse_args(argv).output).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, location=(0, 0, 1.2))
    actor = bpy.context.object
    actor.name = "REVOX_Preview_Character"
    actor.scale = (0.65, 0.45, 0.9)
    mat = bpy.data.materials.new("REVOX_Blue")
    mat.diffuse_color = (0.025, 0.22, 0.8, 1)
    actor.data.materials.append(mat)
    bpy.ops.mesh.primitive_plane_add(size=200)
    bpy.ops.object.camera_add(location=(4, -7, 3.2))
    cam = bpy.context.object
    cam.rotation_euler = (Vector((0, 0, 1)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = cam
    bpy.ops.object.light_add(type="AREA", location=(1, -4, 6))
    bpy.context.object.data.energy = 850
    scene = bpy.context.scene
    scene.frame_start, scene.frame_end, scene.render.fps = 1, 96, 24
    scene.render.resolution_x, scene.render.resolution_y = 1280, 720
    scene.render.resolution_percentage = 50
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.render.image_settings.file_format = "FFMPEG"
    scene.render.ffmpeg.format = "MPEG4"
    scene.render.filepath = str(output)
    actor.rotation_euler.z = 0
    actor.keyframe_insert(data_path="rotation_euler", frame=1)
    actor.rotation_euler.z = 6.28318
    actor.keyframe_insert(data_path="rotation_euler", frame=96)
    bpy.ops.render.render(animation=True)
    print(f"Rendered preview: {output}")

if __name__ == "__main__":
    main()
