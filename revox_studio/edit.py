"""FFmpeg assembly of rendered shots and optional narration."""
import argparse,shutil,subprocess
from pathlib import Path
def assemble(clips,output,audio=None):
 ff=shutil.which("ffmpeg")
 if not ff:raise RuntimeError("FFmpeg is not installed")
 if not clips:raise ValueError("No input clips")
 if any(not p.is_file() for p in clips):raise FileNotFoundError("One or more clips are missing")
 output.parent.mkdir(parents=True,exist_ok=True); listing=output.with_suffix(".concat.txt")
 listing.write_text("".join("file '"+p.resolve().as_posix()+"'\n" for p in clips),encoding="utf-8")
 cmd=[ff,"-y","-f","concat","-safe","0","-i",str(listing)]
 if audio:
  if not audio.is_file():raise FileNotFoundError(audio)
  cmd += ["-i",str(audio),"-map","0:v:0","-map","1:a:0","-c:v","copy","-c:a","aac","-shortest"]
 else:cmd += ["-c","copy"]
 cmd += ["-movflags","+faststart",str(output)]; subprocess.run(cmd,check=True); return output
def main():
 p=argparse.ArgumentParser(); p.add_argument("--clips",nargs="+",required=True,type=Path); p.add_argument("--audio",type=Path); p.add_argument("--output",type=Path,default=Path("production/renders/episode.mp4")); a=p.parse_args()
 print("Created",assemble(a.clips,a.output,a.audio))
if __name__=="__main__":main()
