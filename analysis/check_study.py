"""Independent scalar reconstruction; imports neither runner nor algebra backend."""
from pathlib import Path
from copy import deepcopy
import argparse,gzip,hashlib,json
ROOT=Path(__file__).resolve().parents[1];q=65537
fields=('H','H_requests','B_shift','Com','Open','Enc','Dec')
def vecsum(vectors):return [sum(v[j] for v in vectors)%q for j in range(2)]
def v(index):return [b%7-3 for b in hashlib.shake_256(('verifier:'+str(index)).encode()).digest(3)]
def com(index,key):
 data=hashlib.shake_256(json.dumps([index,key],separators=(',',':')).encode()).digest(6)
 return [[data[3*i+j]%7-3 for j in range(3)] for i in range(2)]
def open_at(index,key,receiver):
 c=com(index,key);vector=v(receiver)
 return [((key[row] if index==receiver else 0)-sum(c[row][j]*vector[j] for j in range(3)))%q for row in range(2)]
def summed(roster):return [[sum(com(d['index'],d['pk'])[i][j] for d in roster.values())%q for j in range(3)] for i in range(2)]
def shift(seed,index):return [x%2 for x in hashlib.shake_256(f'refresh:{seed}:{index}'.encode()).digest(2)]
def moved(roster,seed):return {uid:{'index':d['index'],'pk':[(d['pk'][j]+shift(seed,d['index'])[j])%q for j in range(2)]} for uid,d in sorted(roster.items())}
def wire_for(apk,p,op):
 result=[]
 for bit,s in enumerate(op['encryption_secrets']):result.append({'c1':s,'c2':[sum(s[i]*(p['A'][i][j]+apk[i][j]) for i in range(2))%q for j in range(3)],'c3':(sum(s[i]*p['p'][i] for i in range(2))+(q//2)*((op['seed']>>bit)&1))%q})
 return result

def user_map(user,roster):
 uid=user['index'];pk=next(d['pk'].copy() for d in roster.values() if d['index']==uid);result=deepcopy(user);result.update(pk=pk,self_z=open_at(uid,pk,uid),z=vecsum([open_at(d['index'],d['pk'],uid) for d in roster.values()]),mapping=deepcopy(roster));return result

def initial(case):
 p=case['parameters'];users={}
 for uid,r in p['secrets'].items():
  index=int(uid)+1;vv=v(index);pk=[(r[j]+p['p'][j]-sum(p['A'][j][k]*vv[k] for k in range(3)))%q for j in range(2)];users[uid]={'index':index,'r':r.copy(),'pk':pk,'self_z':open_at(index,pk,index),'z':None,'apk':None,'mapping':None}
 roster={str(i):{'index':i+1,'pk':users[str(i)]['pk'].copy()} for i in range(case['initial_size'])};apk=summed(roster)
 for uid in roster:users[uid]=user_map(users[uid],roster);users[uid]['apk']=deepcopy(apk)
 return {'roster':roster,'apk':apk,'users':users}

def next_state(before,p,op,printed=False):
 state=deepcopy(before);old=before['roster'];n=len(old);kind=op['kind'];wire=None
 if kind=='refresh':
  wire=wire_for(before['apk'],p,op);once=moved(old,op['seed']);twice=moved(once,op['seed']);thrice=moved(twice,op['seed']);apk=summed(once)
  for uid in old:
   mapping=(twice if uid==op['initiator'] else thrice) if printed else once;user=state['users'][uid];delta=shift(op['seed'],user['index']);user['r']=[(user['r'][j]+delta[j])%q for j in range(2)];state['users'][uid]=user_map(user,mapping);state['users'][uid]['apk']=deepcopy(apk)
  state['roster']=twice if printed else once;state['apk']=apk
 else:
  target=op['target']
  if kind=='add':state['roster'][target]={'index':state['users'][target]['index'],'pk':state['users'][target]['pk'].copy()}
  else:del state['roster'][target];state['users'][target]['z']=None;state['users'][target]['apk']=None;state['users'][target]['mapping']=None
  state['apk']=summed(state['roster'])
  for uid in state['roster']:state['users'][uid]=user_map(state['users'][uid],state['roster']);state['users'][uid]['apk']=deepcopy(state['apk'])
 return state,wire

def cost(n,kind,arm):
 sender=dict.fromkeys(fields,0);recipients=dict.fromkeys(fields,0)
 if kind=='refresh':
  sender.update(H=n if arm in ('hash-cache','prepared') else 2*n,H_requests=n if arm=='prepared' else 2*n,B_shift=n if arm=='prepared' else 2*n,Com=n,Open=n+1,Enc=8,Dec=0 if arm=='prepared' else 8)
  recipients.update(H=n*(n-1),H_requests=n*(n-1),B_shift=n*(n-1),Open=(n+1)*(n-1),Dec=8*(n-1))
 elif kind=='add':sender.update(Com=1,Open=1);recipients['Open']=2*n-1
 else:sender.update(Com=1,Open=1);recipients['Open']=n-2
 return {f:sender[f]+recipients[f] for f in fields},{'sender':sender,'recipients':recipients}

def audit(state,p,secret):
 violations=[];roster=state['roster'];probes=[]
 if state['apk']!=summed(roster):violations.append('aggregate_public_key')
 for uid,d in sorted(roster.items()):
  user=state['users'][uid];i=user['index'];vv=v(i);expected_pk=[(user['r'][j]+p['p'][j]-sum(p['A'][j][k]*vv[k] for k in range(3)))%q for j in range(2)]
  if user['pk']!=expected_pk:violations.append(f'{uid}:individual_key')
  if user['pk']!=d['pk']:violations.append(f'{uid}:roster_key')
  if user['self_z']!=open_at(i,user['pk'],i):violations.append(f'{uid}:self_opening')
  if user['z']!=vecsum([open_at(k['index'],k['pk'],i) for k in roster.values()]):violations.append(f'{uid}:aggregate_opening')
  if user['mapping']!=roster:violations.append(f'{uid}:mapping')
  if user['apk']!=state['apk']:violations.append(f'{uid}:local_apk')
  residual=[(p['p'][j]+user['r'][j]-user['z'][j]-sum((p['A'][j][k]+state['apk'][j][k])*vv[k] for k in range(3)))%q for j in range(2)]
  if any(residual):violations.append(f'{uid}:decryption_equation')
  outputs=[]
  for bit in (0,1):
   residual_value=(sum(secret[j]*residual[j] for j in range(2))+(q//2)*bit)%q;outputs.append(int(q/4<=residual_value<3*q/4))
  probes.append({'user':uid,'residual':residual,'probe_s':secret,'decoded_bits':outputs})
 return {'consistent':not violations,'violations':violations,'probes':probes}

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--out',default='results/first');args=parser.parse_args();out=ROOT/args.out;cases=json.loads((ROOT/'inputs/cases.json').read_text());complete=json.loads((out/'COMPLETE.json').read_text());assert complete['cases']==len(cases)==128
 checked=0;probes=0
 for case in cases:
  saved=json.loads(gzip.decompress((out/'cases'/f"{case['id']}.json.gz").read_bytes()));assert saved['id']==case['id']
  for arm,data in saved['arms'].items():
   state=initial(case);totals=dict.fromkeys(fields,0);consistent=True
   for ordinal,row in enumerate(data['steps']):
    op=case['operations'][ordinal];n=len(state['roster']);assert row['step']==op['step']==ordinal
    if op['kind']=='refresh':
     for uid in state['roster']:
      for j,ct in enumerate(wire_for(state['apk'],case['parameters'],op)):
       user=state['users'][uid];raw=(ct['c3']+sum(ct['c1'][k]*(user['r'][k]-user['z'][k]) for k in range(2))-sum(ct['c2'][k]*v(user['index'])[k] for k in range(3)))%q;assert int(q/4<=raw<3*q/4)==((op['seed']>>j)&1)
    expected,wire=next_state(state,case['parameters'],op,arm=='printed-order');assert row['state']==expected,(case['id'],arm,ordinal,'state');assert row['refresh_ciphertext']==wire
    expected_audit=audit(expected,case['parameters'],op['probe_secret']);assert row['audit']==expected_audit;probes+=len(expected_audit['probes'])*2
    c,roles=cost(n,op['kind'],arm);assert row['costs']==c and row['roles']==roles,(case['id'],arm,ordinal,'cost')
    totals={f:totals[f]+c[f] for f in fields};checked+=1;state=expected
    if not expected_audit['consistent']:consistent=False;assert arm=='printed-order' and ordinal==len(data['steps'])-1
   assert data['total_costs']==totals and data['consistent_all']==consistent and data['completed_steps']==len(data['steps'])
   assert len(data['steps'])==32 if arm!='printed-order' else not consistent
  for arm in ('hash-cache','prepared'):
   assert all(a['state']==b['state'] and a['refresh_ciphertext']==b['refresh_ciphertext'] for a,b in zip(saved['arms'][arm]['steps'],saved['arms']['recompute']['steps']))
 report={'status':'independently_checked','cases':len(cases),'state_transitions_checked':checked,'message_bit_probes_checked':probes,'scope':'Exact algebraic conformance and API counts; no cryptographic security or lattice implementation validation'};(out/'independent-check.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
