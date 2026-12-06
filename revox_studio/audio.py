"""Piper Arabic dialogue adapter; requires Piper and an external voice model."""
import argparse,csv,shutil,subprocess
from pathlib import Path
def main():
 p=argparse.ArgumentParser(); p.add_argument("--script",required=True,type=Path); p.add_argument("--model",required=True,type=Path); p.add_argument("--output",type=Path,default=Path("production/audio")); a=p.parse_args()
 exe=shutil.which("piper")
 if not exe:raise SystemExit("Piper executable missing from PATH")
 if not a.model.is_file():raise SystemExit("Arabic ONNX voice model not found")
 a.output.mkdir(parents=True,exist_ok=True); count=0
 with a.script.open(encoding="utf-8-sig",newline="") as f:
  for row in csv.DictReader(f):
   text=(row.get("text") or "").strip()
   if text:
    name=(row.get("line_id") or "line-%03d"%(count+1)).strip()
    subprocess.run([exe,"--model",str(a.model),"--output_file",str(a.output/(name+".wav"))],input=text,text=True,check=True); count+=1
 print("Generated WAV files:",count)
if __name__=="__main__":main()
