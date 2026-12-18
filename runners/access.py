"""No credentials in command arguments, subprocesses, logs or exception messages."""
import ssl, http.client, os, sys, json
from pathlib import Path
hosts = {'openai':'api.openai.com','anthropic':'api.anthropic.com','sail':'api.sailresearch.com','ollama':'ollama.com','google':'generativelanguage.googleapis.com'}
def get_secret(provider):
    path=Path.home()/'Library/Application Support/EQ-Evals-local/keys.json'
    for p in [path,path.parent]:
        if p.is_symlink() or p.stat().st_mode & 0o077 or p.stat().st_uid!=os.getuid(): raise RuntimeError('bad permissions')
    key=json.loads(path.read_bytes())['other' if provider=='sail' else provider]
    if not key.isascii() or not key.isprintable() or ' ' in key: raise RuntimeError('bad key')
    return key
def query(provider,endpoint,data=None,timeout=40):
    k=get_secret(provider)
    headers={'content-type':'application/json','user-agent':'SubtextBench/1.1'}
    if provider=='anthropic': headers.update({'x-api-key':k,'anthropic-version':'2023-06-01'})
    elif provider=='google': headers['x-goog-api-key']=k
    else: headers['Authorization']='Bearer '+k
    conn=http.client.HTTPSConnection(hosts[provider],timeout=timeout,context=ssl.create_default_context())
    try:
        conn.request('GET' if data is None else 'POST',endpoint,None if data is None else json.dumps(data).encode(),headers)
        r=conn.getresponse()
        text=r.read(2000000)
        if k.encode() in text: return 0,{}
        if r.status!=200: return r.status,{'error':text[:400].decode('utf-8','replace')}
        return r.status,json.loads(text)
    except Exception as e:
        print(provider,type(e).__name__,flush=True)
        return 0,{}
    finally:
        conn.close()
if __name__=='__main__':
    import re
    for p in hosts:
        code,res=query(p,'/api/tags' if p=='ollama' else '/v1/models')
        names=[i.get('id',i.get('name','')) for i in res.get('data',res.get('models',[]))]
        short=[n for n in names if re.fullmatch('[a-zA-Z0-9_:/.-]{1,80}',n) and (p!='openai' or n.startswith(('gpt-4.1','gpt-5-mini','gpt-5-nano')))]
        print(p,code,short[:40],flush=True)
