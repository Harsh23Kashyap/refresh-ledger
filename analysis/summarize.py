"""Summarize the independently checked finite census; no significance claims."""
from pathlib import Path
import gzip,json
ROOT=Path(__file__).resolve().parents[1];out=ROOT/'results/first';assert json.loads((out/'independent-check.json').read_text())['status']=='independently_checked'
inputs=json.loads((ROOT/'inputs/cases.json').read_text());rows=[]
for case in inputs:
 result=json.loads(gzip.decompress((out/'cases'/f"{case['id']}.json.gz").read_bytes()));arms=result['arms'];record={'id':case['id'],'initial_size':case['initial_size'],'family':case['family'],'full_equivalence':all(all(x['state']==y['state'] and x['refresh_ciphertext']==y['refresh_ciphertext'] for x,y in zip(arms[a]['steps'],arms['recompute']['steps'])) for a in ('prepared','hash-cache')),'printed_first_failure':next(s['step'] for s in arms['printed-order']['steps'] if not s['audit']['consistent']),'correct_arm_costs':{a:arms[a]['total_costs'] for a in ('recompute','hash-cache','prepared')},'refresh_steps':sum(op['kind']=='refresh' for op in case['operations'])};rows.append(record)
fields=next(iter(rows[0]['correct_arm_costs'].values())).keys()
summary={'cases':len(rows),'operations_per_correct_arm':sum(len(c['operations']) for c in inputs),'equivalent_cases':sum(r['full_equivalence'] for r in rows),'printed_order_diagnostic_failures':len(rows),'refresh_operations_per_correct_arm':sum(r['refresh_steps'] for r in rows),'totals':{a:{f:sum(r['correct_arm_costs'][a][f] for r in rows) for f in fields} for a in ('recompute','hash-cache','prepared')},'scope':'Authored insecure exact-algebra conformance; call counts, not measured performance, secure lattice parameters or a confirmed upstream vulnerability','cases_detail':rows}
(out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps({k:v for k,v in summary.items() if k!='cases_detail'},indent=2))
