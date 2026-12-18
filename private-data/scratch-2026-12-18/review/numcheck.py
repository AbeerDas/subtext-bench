import json, re, sys
d = json.load(open(sys.argv[1]))
doc = open(sys.argv[2]).read()
items = {x['id']: x for x in d['items']}
ver = {x['id']: x for x in d['verified']}
num = re.compile(r'(?<![\w.])[-+]?\d[\d,]*(?:\.\d+)?%?|(?<![\w\d])[-+]?\.\d+')
def norm(s):
    s = s.replace(',', '').rstrip('%')
    return s
for para in doc.split('\n'):
    ids = re.findall(r'\(?(M\d\d)\b', para)
    if not ids: continue
    src = ''
    for i in set(ids):
        x = ver.get(i) or items.get(i)
        if not x: continue
        src += json.dumps(x)
    srcn = {norm(m) for m in num.findall(src)}
    srcn |= {s.lstrip('+') for s in srcn}
    missing = []
    for m in num.findall(para):
        n = norm(m).lstrip('+')
        if n not in srcn and n.lstrip('-') not in {s.lstrip('-') for s in srcn}:
            missing.append(m)
    if missing:
        print(sorted(set(ids)), missing)
