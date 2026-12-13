"""Exact, deliberately insecure algebraic backend for refresh data-flow checks."""
from collections import Counter
from copy import deepcopy
import hashlib,json
Q=65537
FIELDS=('H','H_requests','B_shift','Com','Open','Enc','Dec')
def add(a,b):return [(x+y)%Q for x,y in zip(a,b)]
def sub(a,b):return [(x-y)%Q for x,y in zip(a,b)]
def mv(matrix,vector):return [sum(x*y for x,y in zip(row,vector))%Q for row in matrix]
def dot(a,b):return sum(x*y for x,y in zip(a,b))%Q
def plus(a,b,sign=1):return [[(x+sign*y)%Q for x,y in zip(ar,br)] for ar,br in zip(a,b)]
def verifier(index):return [x%7-3 for x in hashlib.shake_256(f'verifier:{index}'.encode()).digest(3)]
def commitment(index,pk):
 raw=hashlib.shake_256(json.dumps([index,pk],separators=(',',':')).encode()).digest(6)
 return [[raw[3*r+c]%7-3 for c in range(3)] for r in range(2)]
def opening(index,pk,receiver):return sub(pk if index==receiver else [0,0],mv(commitment(index,pk),verifier(receiver)))
def sum_vectors(vectors):
 result=[0,0]
 for vector in vectors:result=add(result,vector)
 return result

def aggregate(roster):
 result=[[0]*3 for _ in range(2)]
 for uid,key in sorted(roster.items()):result=plus(result,commitment(key['index'],key['pk']))
 return result

def rounded(value):
 value%=Q
 return 0 if value<Q/4 or value>=3*Q/4 else 1

class Backend:
 def __init__(self,parameters):self.p=parameters;self.count=Counter();self.role='sender';self.by_role={'sender':Counter(),'recipients':Counter()}
 def tick(self,name):self.count[name]+=1;self.by_role[self.role][name]+=1
 def counts(self):return {f:self.count[f] for f in FIELDS}
 def Com(self,index,pk):self.tick('Com');return commitment(index,pk)
 def Open(self,index,pk,receiver):self.tick('Open');return opening(index,pk,receiver)
 def H(self,seed,index,cache=None):
  self.tick('H_requests');key=(seed,index)
  if cache is not None and key in cache:return cache[key]
  self.tick('H');bits=hashlib.shake_256(f'refresh:{seed}:{index}'.encode()).digest(2);value=[x&1 for x in bits]
  if cache is not None:cache[key]=value
  return value
 def shift(self,pk,delta):self.tick('B_shift');return add(pk,mv([[1,0],[0,1]],delta))
 def Enc(self,apk,message,secret):
  self.tick('Enc');A=self.p['A'];p=self.p['p'];return {'c1':secret,'c2':[sum(secret[r]*(A[r][j]+apk[r][j]) for r in range(2))%Q for j in range(3)],'c3':(dot(secret,p)+(Q//2)*message)%Q}
 def Dec(self,user,ct):
  self.tick('Dec');return rounded(ct['c3']+dot(ct['c1'],sub(user['r'],user['z']))-dot(ct['c2'],verifier(user['index'])))
 def initialize(self,size):
  users={}
  for uid,r in self.p['secrets'].items():
   index=int(uid)+1;pk=sub(add(r,self.p['p']),mv(self.p['A'],verifier(index)));users[uid]={'index':index,'r':r.copy(),'pk':pk,'self_z':opening(index,pk,index),'z':None,'apk':None,'mapping':None}
  roster={uid:{'index':users[uid]['index'],'pk':users[uid]['pk'].copy()} for uid in map(str,range(size))};apk=aggregate(roster)
  for uid in roster:
   user=users[uid];user['z']=sum_vectors(opening(key['index'],key['pk'],user['index']) for key in roster.values());user['apk']=deepcopy(apk);user['mapping']=deepcopy(roster)
  return {'roster':roster,'apk':apk,'users':users}
 def next_mapping(self,roster,seed,cache=None):
  mapping={};deltas={}
  for uid,key in sorted(roster.items()):
   delta=self.H(seed,key['index'],cache);deltas[uid]=delta;mapping[uid]={'index':key['index'],'pk':self.shift(key['pk'],delta)}
  return mapping,deltas
 def new_user(self,user,mapping,delta):
  uid_index=user['index'];result=deepcopy(user);result['r']=add(user['r'],delta);result['pk']=next(key['pk'].copy() for key in mapping.values() if key['index']==uid_index)
  result['z']=sum_vectors(self.Open(key['index'],key['pk'],uid_index) for _,key in sorted(mapping.items()));result['self_z']=self.Open(uid_index,result['pk'],uid_index);result['mapping']=deepcopy(mapping)
  return result
 def execute(self,state,op,arm):
  start=self.count.copy();role_start=deepcopy(self.by_role);self.role='sender';state=deepcopy(state);old=deepcopy(state['roster']);wire=None;kind=op['kind'];initiator=op['initiator']
  if kind=='refresh':
   cache={} if arm=='hash-cache' else None
   wire=[self.Enc(state['apk'],(op['seed']>>j)&1,op['encryption_secrets'][j]) for j in range(8)]
   next_map,deltas=self.next_mapping(old,op['seed'],cache);apk=[[0]*3 for _ in range(2)]
   for _,key in sorted(next_map.items()):apk=plus(apk,self.Com(key['index'],key['pk']))
   if arm!='printed-order':
    assert all(state['users'][u]['mapping']==old and state['users'][u]['pk']==old[u]['pk'] for u in old), 'mixed input snapshots'
   for uid in [initiator]+[u for u in sorted(old) if u!=initiator]:
    self.role='sender' if uid==initiator else 'recipients';user=state['users'][uid]
    if arm=='prepared' and uid==initiator:mapping=deepcopy(next_map);delta=deltas[uid]
    else:
     input_map=(next_map if uid==initiator else state['users'][initiator]['mapping']) if arm=='printed-order' else old
     seed=sum(self.Dec(user,ct)<<j for j,ct in enumerate(wire));mapping,computed=self.next_mapping(input_map,seed,cache if uid==initiator else None);delta=computed[uid]
    state['users'][uid]=self.new_user(user,mapping,delta);state['users'][uid]['apk']=deepcopy(apk)
   state['apk']=apk;state['roster']=deepcopy(state['users'][initiator]['mapping'])
  else:
   target=op['target'];person=state['users'][target];index=person['index'];pk=person['pk'];sign=1 if kind=='add' else -1;apk=plus(state['apk'],self.Com(index,pk),sign)
   if kind=='add':
    state['roster'][target]={'index':index,'pk':pk.copy()}
    for uid in old:
     self.role='sender' if uid==initiator else 'recipients';user=state['users'][uid];user['z']=add(user['z'],self.Open(index,pk,user['index']))
    self.role='recipients';person['z']=add(person['self_z'],sum_vectors(self.Open(key['index'],key['pk'],index) for _,key in sorted(old.items())))
   else:
    del state['roster'][target];person['z']=None;person['apk']=None;person['mapping']=None
    for uid in state['roster']:
     self.role='sender' if uid==initiator else 'recipients';user=state['users'][uid];user['z']=sub(user['z'],self.Open(index,pk,user['index']))
   state['apk']=apk
   for uid in state['roster']:state['users'][uid]['apk']=deepcopy(apk);state['users'][uid]['mapping']=deepcopy(state['roster'])
  costs={f:self.count[f]-start[f] for f in FIELDS};roles={r:{f:self.by_role[r][f]-role_start[r][f] for f in FIELDS} for r in self.by_role}
  return state,wire,costs,roles

def inspect_state(state,parameters,secret):
 roster=state['roster'];violations=[];expected=aggregate(roster)
 if state['apk']!=expected:violations.append('aggregate_public_key')
 probes=[]
 for uid,key in sorted(roster.items()):
  user=state['users'][uid];index=user['index'];v=verifier(index);z=sum_vectors(opening(k['index'],k['pk'],index) for k in roster.values());r=user['r']
  if user['pk']!=sub(add(r,parameters['p']),mv(parameters['A'],v)):violations.append(f'{uid}:individual_key')
  if user['pk']!=key['pk']:violations.append(f'{uid}:roster_key')
  if user['self_z']!=opening(index,user['pk'],index):violations.append(f'{uid}:self_opening')
  if user['z']!=z:violations.append(f'{uid}:aggregate_opening')
  if user['mapping']!=roster:violations.append(f'{uid}:mapping')
  if user['apk']!=state['apk']:violations.append(f'{uid}:local_apk')
  residual=sub(sub(add(parameters['p'],sub(r,user['z'])),mv(parameters['A'],v)),mv(state['apk'],v))
  if residual!=[0,0]:violations.append(f'{uid}:decryption_equation')
  c2=[sum(secret[j]*(parameters['A'][j][k]+state['apk'][j][k]) for j in range(2))%Q for k in range(3)]
  outputs=[rounded(dot(secret,parameters['p'])+(Q//2)*bit+dot(secret,sub(r,user['z']))-dot(c2,v)) for bit in (0,1)]
  probes.append({'user':uid,'residual':residual,'probe_s':secret,'decoded_bits':outputs})
 return {'consistent':not violations,'violations':violations,'probes':probes}
