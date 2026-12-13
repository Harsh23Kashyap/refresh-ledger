from pathlib import Path
import gzip,hashlib,json,sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'analysis'))
from check_study import initial
for p,h in json.loads((ROOT/'EVIDENCE_SEAL.json').read_text())['files'].items():assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h,p
manifest=json.loads((ROOT/'WEBSITE_RELEASE.json').read_text());assert set(manifest)=={str(p.relative_to(ROOT)) for p in (ROOT/'website').rglob('*') if p.is_file()}
for p,h in manifest.items():assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h,p
cases=json.loads((ROOT/'inputs/cases.json').read_text());index=json.loads((ROOT/'website/study.json').read_text());summary=json.loads((ROOT/'results/first/summary.json').read_text());assert index['summary']=={k:v for k,v in summary.items() if k!='cases_detail'}
assert {c['id'] for c in index['cases']}=={c['id'] for c in cases};transitions=0
for case in cases:
 payload=json.loads(gzip.decompress((ROOT/'website/cases'/f"{case['id']}.json.gz").read_bytes()));assert payload['input']==case;assert payload['initial_state']==initial(case)
 result=json.loads(gzip.decompress((ROOT/'results/first/cases'/f"{case['id']}.json.gz").read_bytes()));assert payload['result']==result;transitions+=sum(len(a['steps']) for a in result['arms'].values())
 item=next(c for c in index['cases'] if c['id']==case['id']);assert item=={'id':case['id'],'size':case['initial_size'],'seed':case['input_seed'],'family':case['family'],'first_failure':result['arms']['printed-order']['steps'][-1]['step']}
assert transitions==12452
print(len(manifest),'runtime files,128 complete case/input projections,12452 transitions and all scientific seals verified')
