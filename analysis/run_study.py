"""Run the frozen authored conformance cohort; preserve partial failures."""
from pathlib import Path
import argparse,gzip,hashlib,json
from kernel import Backend,inspect_state,FIELDS
ROOT=Path(__file__).resolve().parents[1]
def save(path,data):path.write_bytes(gzip.compress((json.dumps(data,separators=(',',':'))+'\n').encode(),mtime=0))
def main():
 parser=argparse.ArgumentParser();parser.add_argument('--out',default='results/first');args=parser.parse_args();out=ROOT/args.out;out.mkdir(parents=True,exist_ok=False);(out/'cases').mkdir()
 raw=(ROOT/'inputs/cases.json').read_bytes();freeze=json.loads((ROOT/'INPUT_FREEZE.json').read_text());assert hashlib.sha256(raw).hexdigest()==freeze['sha256'];cases=json.loads(raw)
 for ordinal,case in enumerate(cases):
  result={'id':case['id'],'arms':{}};failure=False
  for arm in ('recompute','hash-cache','prepared','printed-order'):
   backend=Backend(case['parameters']);state=backend.initialize(case['initial_size']);steps=[]
   for op in case['operations']:
    state,wire,costs,roles=backend.execute(state,op,arm);audit=inspect_state(state,case['parameters'],op['probe_secret']);steps.append({'step':op['step'],'state':state,'refresh_ciphertext':wire,'audit':audit,'costs':costs,'roles':roles})
    if not audit['consistent']:
     if arm!='printed-order':failure=True
     break
   result['arms'][arm]={'steps':steps,'completed_steps':len(steps),'consistent_all':all(s['audit']['consistent'] for s in steps),'total_costs':{f:sum(s['costs'][f] for s in steps) for f in FIELDS}}
  reference=result['arms']['recompute']['steps']
  for arm in ('hash-cache','prepared'):
   if len(result['arms'][arm]['steps'])!=len(reference) or any(s['state']!=r['state'] or s['refresh_ciphertext']!=r['refresh_ciphertext'] for s,r in zip(result['arms'][arm]['steps'],reference)):failure=True
  save(out/'cases'/f"{case['id']}.json.gz",result)
  if failure:
   (out/'FAILURE.json').write_text(json.dumps({'case':case['id'],'reason':'correct-arm inconsistency or output discrepancy'},indent=2)+'\n');raise AssertionError(case['id'])
  print('completed',ordinal+1,len(cases),case['id'],flush=True)
 (out/'COMPLETE.json').write_text(json.dumps({'cases':len(cases),'operations_per_correct_arm':sum(len(c['operations']) for c in cases),'correct_arms':3,'diagnostic_arms':1,'input_sha256':freeze['sha256'],'state':'terminal'},indent=2)+'\n')
if __name__=='__main__':main()
