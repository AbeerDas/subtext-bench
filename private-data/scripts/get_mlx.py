from pathlib import Path
import os, json, hashlib, subprocess, sys
root=Path(__file__).parent
name=sys.argv[1] if len(sys.argv)>1 else "qwen"
r=json.loads((root/(name+'-info')).read_text())
assert r['id'].startswith('mlx-community/Qwen3-')
folder=root/name
folder.mkdir(exist_ok=True,mode=0o700)
for item in sorted(r['siblings'],key=lambda i:i["size"]):
 f=item["rfilename"]
 if not f.endswith(('.json','.safetensors','.txt')) or '/' in f: continue
 dst=folder/f
 if not dst.exists():
  subprocess.run(['curl','--proto','=https','--proto-redir','=https','--retry','2','--max-time','250','-fsSL',f"https://huggingface.co/{r['id']}/resolve/{r['sha']}/{f}",'-o',str(dst)+'.partial'],check=True)
  os.replace(str(dst)+'.partial',dst)
 assert dst.stat().st_size==item["size"]
 if 'lfs' in item:
  with dst.open("rb") as stream: assert hashlib.file_digest(stream,'sha256').hexdigest()==item['lfs']['sha256']
 else:
  assert hashlib.sha1(f'blob {item["size"]}\0'.encode()+dst.read_bytes()).hexdigest()==item['blobId']
 print(f,'verified',flush=True)
