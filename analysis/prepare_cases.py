"""Generate the prospective authored cohort; no state transitions are evaluated."""
from pathlib import Path
import hashlib,json,random
ROOT=Path(__file__).resolve().parents[1]
cases=[]
for size in (2,4,8,16):
 for seed in range(8):
  for family in ('refresh-only','churn','grow-contract','rotating'):
   key=f'n{size}-s{seed}-{family}';rng=random.Random(int.from_bytes(hashlib.sha256(('20261219:'+key).encode()).digest()[:8],'big'))
   params={'q':65537,'A':[[rng.randrange(-3,4) for _ in range(3)] for _ in range(2)],'p':[rng.randrange(-7,8) for _ in range(2)],'secrets':{str(i):[rng.randrange(16) for _ in range(2)] for i in range(2*size)}}
   members=set(range(size));operations=[]
   for step in range(32):
    kind='refresh'
    if family=='churn':kind=('refresh','remove','refresh','add')[step%4]
    if family=='grow-contract':kind=('add','refresh','add','refresh','remove','refresh','remove','refresh')[step%8]
    if family=='rotating':kind='remove' if step%8==3 else 'add' if step%8==5 else 'refresh'
    initiator=sorted(members)[step%len(members)] if family=='rotating' else rng.choice(sorted(members));target=None
    if kind=='remove':
     targets=sorted(members-{initiator})
     if targets:target=rng.choice(targets);members.remove(target)
     else:kind='refresh'
    elif kind=='add':
     targets=sorted(set(range(2*size))-members)
     if targets:target=rng.choice(targets);members.add(target)
     else:kind='refresh'
    operations.append({'step':step,'kind':kind,'initiator':str(initiator),'target':str(target) if target is not None else None,'seed':rng.randrange(256),'encryption_secrets':[[rng.randrange(65537) for _ in range(2)] for _ in range(8)],'probe_secret':[rng.randrange(65537) for _ in range(2)]})
   cases.append({'id':key,'initial_size':size,'input_seed':seed,'family':family,'parameters':params,'operations':operations})
p=ROOT/'inputs/cases.json';p.write_text(json.dumps(cases,separators=(',',':'))+'\n')
(ROOT/'INPUT_FREEZE.json').write_text(json.dumps({'cases':len(cases),'operations':sum(len(c['operations']) for c in cases),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'generator_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'cohort_type':'authored exact-algebra conformance; no secure crypto parameters'},indent=2)+'\n')
print(len(cases),'cases;',sum(len(c['operations']) for c in cases),'unscored operations')
