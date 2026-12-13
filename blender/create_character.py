"""Generate a stylized rigged starter character in Blender."""
import argparse,sys
from pathlib import Path
# Blender does not consistently add the -P script directory to sys.path.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
from mathutils import Vector
from scene_contract import validate_character_contract
def mat(n,c,metal=0):
 m=bpy.data.materials.new(n); m.diffuse_color=(*c,1); m.use_nodes=True
 m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(*c,1)
 m.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value=metal
 return m
def ball(n,l,s,m):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20,location=l); o=bpy.context.object; o.name=n; o.scale=s
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(m)
 for f in o.data.polygons:f.use_smooth=True
 return o
def main():
 av=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
 p=argparse.ArgumentParser(); p.add_argument("--output",default="production/assets/hero.blend"); p.add_argument("--render-preview",default=""); p.add_argument("--engine",choices=["CYCLES","BLENDER_EEVEE_NEXT"],default="CYCLES"); a=p.parse_args(av)
 bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
 blue=mat("REVOX Blue",(.025,.18,.55),.35); dark=mat("Graphite",(.025,.035,.06),.2); skin=mat("Skin",(.62,.36,.23)); white=mat("Eye White",(.95,.98,1)); iris=mat("Iris",(.02,.3,.85))
 bpy.ops.object.armature_add(enter_editmode=True); rig=bpy.context.object; rig.name="REVOX_Hero_Rig"; eb=rig.data.edit_bones; eb[0].name="root"; eb[0].head=(0,0,0); eb[0].tail=(0,0,.8)
 bones={"spine":((0,0,.8),(0,0,1.45),"root"),"head":((0,0,1.45),(0,0,2.05),"spine"),"upper_arm.L":((0,0,1.35),(.48,0,1.25),"spine"),"forearm.L":((.48,0,1.25),(.82,0,.95),"upper_arm.L"),"upper_arm.R":((0,0,1.35),(-.48,0,1.25),"spine"),"forearm.R":((-.48,0,1.25),(-.82,0,.95),"upper_arm.R"),"thigh.L":((0,0,.78),(.22,0,.42),"root"),"shin.L":((.22,0,.42),(.22,0,.08),"thigh.L"),"thigh.R":((0,0,.78),(-.22,0,.42),"root"),"shin.R":((-.22,0,.42),(-.22,0,.08),"thigh.R")}
 for n,(h,t,parent) in bones.items():b=eb.new(n); b.head=h; b.tail=t; b.parent=eb[parent]
 bpy.ops.object.mode_set(mode="OBJECT"); rig.show_in_front=True
 parts=[("Torso",(0,0,1.12),(.38,.23,.48),blue,"spine"),("Neck",(0,0,1.52),(.13,.13,.16),skin,"head"),("Head",(0,0,1.78),(.31,.27,.36),skin,"head"),("Pelvis",(0,0,.76),(.3,.22,.2),dark,"root"),("ArmL",(.31,0,1.28),(.16,.17,.34),blue,"upper_arm.L"),("ForearmL",(.66,0,1.08),(.13,.14,.29),dark,"forearm.L"),("ArmR",(-.31,0,1.28),(.16,.17,.34),blue,"upper_arm.R"),("ForearmR",(-.66,0,1.08),(.13,.14,.29),dark,"forearm.R"),("ThighL",(.16,0,.48),(.17,.19,.31),dark,"thigh.L"),("ShinL",(.16,0,.17),(.13,.15,.25),blue,"shin.L"),("ThighR",(-.16,0,.48),(.17,.19,.31),dark,"thigh.R"),("ShinR",(-.16,0,.17),(.13,.15,.25),blue,"shin.R")]
 for n,l,s,m,bn in parts:o=ball(n,l,s,m); o.parent=rig; o.parent_type="BONE"; o.parent_bone=bn
 for side,x in (("L",-.12),("R",.12)):
  for n,l,s,m in [("Eye"+side,(x,-.239,1.86),(.065,.035,.075),white),("Iris"+side,(x,-.271,1.86),(.028,.018,.04),iris)]:
   o=ball(n,l,s,m); o.parent=rig; o.parent_type="BONE"; o.parent_bone="head"
 mouth=ball("Mouth",(0,-.258,1.66),(.095,.025,.025),dark); mouth.shape_key_add(name="Basis"); key=mouth.shape_key_add(name="MouthOpen")
 for v in key.data:v.co.z*=1.8
 mouth.parent=rig; mouth.parent_type="BONE"; mouth.parent_bone="head"
 scene=bpy.context.scene; scene.frame_start=1; scene.frame_end=48; scene.render.fps=24
 for f,ang in ((1,0),(24,.035),(48,0)):
  rig.pose.bones["head"].rotation_mode="XYZ"; rig.pose.bones["head"].rotation_euler[1]=ang; rig.pose.bones["head"].keyframe_insert(data_path="rotation_euler",frame=f)
 # Procedural idle pulse only; audio-driven lip-sync remains a separate feature.
 mouth_key = mouth.data.shape_keys.key_blocks["MouthOpen"]
 for frame, value in ((1, 0.0), (12, 0.12), (24, 0.0), (36, 0.08), (48, 0.0)):
  mouth_key.value = value
  mouth_key.keyframe_insert(data_path="value", frame=frame)
 scene.render.engine=a.engine; scene.render.resolution_x=1280; scene.render.resolution_y=720; scene.render.resolution_percentage=50
 if a.engine=="CYCLES": scene.cycles.device="CPU"; scene.cycles.samples=8
 bpy.ops.object.camera_add(location=(3,-6,2.2)); cam=bpy.context.object; cam.rotation_euler=(Vector((0,0,1))-cam.location).to_track_quat("-Z","Y").to_euler(); scene.camera=cam
 bpy.ops.object.light_add(type="AREA",location=(1,-4,5)); bpy.context.object.data.energy=700
 bpy.ops.object.light_add(type="AREA",location=(-3,1,2)); bpy.context.object.data.energy=450
 # Validate the facial control on the actual mouth mesh, not on any mesh in the scene.
 mouth_obj = bpy.data.objects.get("Mouth")
 shape_key_names = (
  {key.name for key in mouth_obj.data.shape_keys.key_blocks}
  if mouth_obj and mouth_obj.type == "MESH" and mouth_obj.data.shape_keys
  else set()
 )
 errors = validate_character_contract(
  [bone.name for bone in rig.data.bones],
  shape_key_names,
  scene.camera is not None,
  sum(1 for obj in scene.objects if obj.type == "LIGHT" and obj.data.type == "AREA"),
 )
 if errors:
  raise RuntimeError("Invalid REVOX starter scene: " + "; ".join(errors))
 out=Path(a.output).resolve(); out.parent.mkdir(parents=True,exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=str(out))
 if a.render_preview:
  frames=Path(a.render_preview).resolve(); frames.mkdir(parents=True,exist_ok=True)
  scene.render.image_settings.file_format="PNG"
  scene.render.filepath=str(frames / "frame_")
  bpy.ops.render.render(animation=True)
 print("REVOX_CHARACTER_BUILT",out)
if __name__=="__main__":main()
