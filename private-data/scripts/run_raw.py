import os,time,json
from pathlib import Path
import circa_task as ct
from mlx_lm import load, stream_generate
from mlx_lm.sample_utils import make_sampler
w=Path(os.environ['W'])
model,tok=load(str(w/'qwen'),tokenizer_config={'trust_remote_code':False})
items=ct.load_items(os.environ["TSV"])
start=time.time()
values={}
with (w/'logs'/'qwen-raw.jsonl').open('x') as f:
 for item in items:
  prompt=tok.apply_chat_template([dict(role="user",content=item.prompt)],add_generation_prompt=True,tokenize=False,enable_thinking=False)
  output=''
  for ans in stream_generate(model,tok,prompt=prompt,max_tokens=100,sampler=make_sampler(temp=0.0)):
   output+=ans.text
  values[item.case_id]=ct.parse(output)
  f.write(json.dumps(dict(case_id=item.case_id,text=output,finish=ans.finish_reason,n_input=ans.prompt_tokens,n_output=ans.generation_tokens))+'\n')
  f.flush()
  if len(values)%20==0: print(len(values),round(time.time()-start,1),flush=True)
print(ct.summarize(items,values))
