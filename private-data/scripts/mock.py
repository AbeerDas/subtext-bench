from inspect_ai import eval
from inspect_ai.model import get_model, ModelOutput
import circa_task as ct
import os, pathlib, json
p=pathlib.Path(os.environ["W"])/"logs"/"mock"
t=os.environ["TSV"]
def f(messages,*args):
 assert len(messages)==1 and messages[0].role=='user'
 assert set(json.loads(messages[0].text.split("\n\n")[1]))=={'X','Y','context'}
 return ModelOutput.from_content(model="mockllm/model",content="[100,0,0,0,0,0,0,0]")
m=get_model("mockllm/model",custom_outputs=f)
r=eval(ct.circa_votes(t),model=m,log_dir=str(p),max_samples=1,display='none',log_model_api=False)[0]
print(r.status,r.results.completed_samples)
items=ct.load_items(t)
print(ct.summarize(items,ct.read_log(pathlib.Path(r.location),items)))
