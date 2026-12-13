from pathlib import Path
import gzip,hashlib,json,sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'analysis'))
from kernel import Backend
out=ROOT/'website';(out/'cases').mkdir(parents=True,exist_ok=True)
inputs=json.loads((ROOT/'inputs/cases.json').read_text());summary=json.loads((ROOT/'results/first/summary.json').read_text());index=[]
for case in inputs:
 raw=json.loads(gzip.decompress((ROOT/'results/first/cases'/f"{case['id']}.json.gz").read_bytes()));payload={'input':case,'initial_state':Backend(case['parameters']).initialize(case['initial_size']),'result':raw}
 (out/'cases'/f"{case['id']}.json.gz").write_bytes(gzip.compress((json.dumps(payload,separators=(',',':'))+'\n').encode(),mtime=0))
 index.append({'id':case['id'],'size':case['initial_size'],'seed':case['input_seed'],'family':case['family'],'first_failure':raw['arms']['printed-order']['steps'][-1]['step']})
(out/'study.json').write_text(json.dumps({'cases':index,'summary':{k:v for k,v in summary.items() if k!='cases_detail'},'source_revision':'b5a80ee','scope':'Insecure exact-algebra conformance; not secure messaging software'},separators=(',',':'))+'\n')
manifest={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in out.rglob('*') if p.is_file()};(ROOT/'WEBSITE_RELEASE.json').write_text(json.dumps(manifest,indent=2)+'\n');print(len(manifest),'runtime files;',sum(p.stat().st_size for p in out.rglob('*') if p.is_file()),'total bytes')
