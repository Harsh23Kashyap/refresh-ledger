"""Separate tiny arithmetic controls; never evaluates the authored cohort."""
from kernel import Backend,commitment,opening,mv,sub,verifier,inspect_state
p={'q':65537,'A':[[1,2,-1],[-2,1,3]],'p':[3,7],'secrets':{'0':[4,7],'1':[2,9],'2':[6,2]}}
checks=0
for index in (1,2,3):
 for receiver in (1,2,3):
  t=[index*3+2,index+5];assert mv(commitment(index,t),verifier(receiver))==sub(t if index==receiver else [0,0],opening(index,t,receiver));checks+=1
op={'kind':'refresh','initiator':'0','target':None,'seed':237,'encryption_secrets':[[17+j,31+j*2] for j in range(8)],'probe_secret':[41,67]}
outputs={}
for arm in ('recompute','hash-cache','prepared','printed-order'):
 backend=Backend(p);state=backend.initialize(2);assert inspect_state(state,p,op['probe_secret'])['consistent'];new,wire,costs,roles=backend.execute(state,op,arm);audit=inspect_state(new,p,op['probe_secret']);outputs[arm]=(new,wire,costs,audit)
 if arm!='printed-order':assert audit['consistent']
assert outputs['prepared'][:2]==outputs['recompute'][:2]==outputs['hash-cache'][:2]
assert not outputs['printed-order'][3]['consistent']
assert outputs['prepared'][2]['H']==4 and outputs['recompute'][2]['H']==6 and outputs['hash-cache'][2]['H']==4
assert outputs['prepared'][2]['B_shift']==4 and outputs['hash-cache'][2]['B_shift']==6
print({'commitment_identity_controls':checks,'correct_two_member_refresh_arms':3,'printed_order_mismatch_detected':True,'cohort_loaded':False})
