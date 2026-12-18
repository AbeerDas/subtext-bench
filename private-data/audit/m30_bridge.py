import json,statistics as st
from pathlib import Path
W=Path('/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work')
def m(prov,t,k):
    r=[json.loads(l) for l in (W/'hosted'/f'{prov}-{t}-v2.jsonl').open()]
    return st.mean(x[k] for x in r if x['status']==200)
# 300 CEI full-context prompts + 200 challenge prompts, 2 settings x 2 repeats = 2,000 calls per model
for name,prov,pin,pout in [('GPT-5.4 at second.py prices 2.5/15','openai',2.5,15),('Opus 4.5 if 5/25 (unchecked)','anthropic',5,25)]:
    cin=(m(prov,'cei','input')*300+m(prov,'contrast','input')*200)/500
    cout=(m(prov,'cei','output')*300+m(prov,'contrast','output')*200)/500
    print(name,'mean in %.0f out %.1f'%(cin,cout),'2,000 calls $%.2f'%(2000*(cin*pin+cout*pout)/1e6))
print('per-model main run 2,170 calls: $%.2f to $%.2f'%(2170*0.5085/300,2170*0.6722/300))
print('scored prompts per model in pilot: ',500+599+511+200)
