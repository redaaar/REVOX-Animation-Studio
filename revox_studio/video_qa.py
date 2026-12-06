"""Validate that an MP4 exists, is readable, has video, and optionally audio."""
import argparse,json,shutil,subprocess,sys
from pathlib import Path
def inspect(path:Path,ffprobe="ffprobe",min_duration=0.0,require_audio=False):
 exe=shutil.which(ffprobe)
 if not exe: raise RuntimeError("ffprobe executable not found")
 if not path.is_file() or path.stat().st_size==0: raise FileNotFoundError(path)
 p=subprocess.run([exe,"-v","error","-show_entries","format=duration,size:stream=codec_type,codec_name,width,height,sample_rate,channels","-of","json",str(path)],capture_output=True,text=True,check=True)
 data=json.loads(p.stdout); streams=data.get("streams",[]); video=next((s for s in streams if s.get("codec_type")=="video"),None); audio=next((s for s in streams if s.get("codec_type")=="audio"),None)
 if not video: raise ValueError("MP4 has no video stream")
 duration=float(data.get("format",{}).get("duration",0))
 if duration<min_duration: raise ValueError(f"Video too short: {duration:.2f}s")
 if require_audio and not audio: raise ValueError("MP4 has no audio stream")
 return {"file":str(path),"bytes":path.stat().st_size,"duration_seconds":duration,"video":video,"audio":audio}
def main():
 p=argparse.ArgumentParser();p.add_argument("file",type=Path);p.add_argument("--min-duration",type=float,default=0);p.add_argument("--require-audio",action="store_true");a=p.parse_args()
 try: print(json.dumps(inspect(a.file,min_duration=a.min_duration,require_audio=a.require_audio),ensure_ascii=False,indent=2))
 except Exception as e: print("VIDEO_QA_FAILED:",e,file=sys.stderr);raise SystemExit(1)
if __name__=="__main__":main()
