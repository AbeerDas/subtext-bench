import os, time
import circa_task
from pathlib import Path
from mlx_lm import load, generate
from mlx_lm.sample_utils import make_sampler
model, tok = load(str(Path(os.environ['W'])/'qwen'),tokenizer_config={'trust_remote_code':False})
item=circa_task.load_items(os.environ['TSV'])[0]
prompt=tok.apply_chat_template([dict(role="user",content=item.prompt)],add_generation_prompt=True,tokenize=False,enable_thinking=False)
print('prompt',prompt)
out=generate(model,tok,prompt=prompt,max_tokens=100,sampler=make_sampler(temp=0.0),verbose=False)
print('raw', repr(out),'parsed',circa_task.parse(out))
