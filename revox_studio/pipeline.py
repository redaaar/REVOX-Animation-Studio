"""Build the Blender character asset on a machine with Blender installed."""
import argparse,shutil,subprocess
from pathlib import Path
def main():
 p=argparse.ArgumentParser(); p.add_argument("--blender",default="blender"); p.add_argument("--render-preview",action="store_true"); p.add_argument("--blend",type=Path,default=Path("production/assets/hero.blend")); p.add_argument("--preview",type=Path,default=Path("production/renders/hero-preview.mp4")); a=p.parse_args()
 if not shutil.which(a.blender):raise SystemExit("Blender executable not found")
 a.blend.parent.mkdir(parents=True,exist_ok=True); cmd=[a.blender,"-b","-P","blender/create_character.py","--","--output",str(a.blend)]
 if a.render_preview:cmd += ["--render-preview",str(a.preview)]
 subprocess.run(cmd,check=True)
 if not a.blend.is_file():raise SystemExit("Blender did not create the .blend")
 print("PIPELINE_OK",a.blend)
if __name__=="__main__":main()
