#!/usr/bin/env python3
from __future__ import annotations
import copy, hashlib, random, unittest
from recovered_record_binding import *
RID=b"organizer-note-1"; PRIOR=Record(RID,1,"Prior","Known") ; CAND=Record(RID,2,"Candidate","Recovered","closed")
class BindingTests(unittest.TestCase):
 def fresh(self):
  m=Medium(PRIOR);s=Service(m);return m,s,s.open(),encode(CAND)
 def test_injected_uncertain_needs_new_session(self):
  for phase in ("bank","flush_bank","descriptor","flush_descriptor","readback"):
   m,s,h,b=self.fresh(); outcome,t=s.commit(h,b,phase);self.assertEqual(outcome,Commit.UNCERTAIN);self.assertFalse(saved(outcome));self.assertEqual(s.query(h,t),(None,None));n=Service(m);q,r=n.query(n.open(),t);self.assertIn(q,{Query.RESOLVED_COMMITTED,Query.RESOLVED_NOT_COMMITTED});self.assertTrue((q is Query.RESOLVED_COMMITTED)==saved(q))
 def test_exact_candidate_and_prior_outcomes(self):
  m,s,h,b=self.fresh();_,t=s.commit(h,b,"readback");n=Service(m);self.assertEqual(n.query(n.open(),t),(Query.RESOLVED_COMMITTED,CAND));self.assertTrue(saved(Query.RESOLVED_COMMITTED))
  m,s,h,b=self.fresh();_,t=s.commit(h,b,"bank");n=Service(m);self.assertEqual(n.query(n.open(),t),(Query.RESOLVED_NOT_COMMITTED,PRIOR));self.assertFalse(saved(Query.RESOLVED_NOT_COMMITTED))
 def test_ticket_authority_session_and_single_use(self):
  m,s,h,b=self.fresh();_,t=s.commit(h,b,"readback");n=Service(m);nh=n.open();self.assertEqual(n.query(nh,t)[0],Query.RESOLVED_COMMITTED);self.assertEqual(n.query(nh,t),(None,None))
  m,s,h,b=self.fresh();_,t=s.commit(h,b,"readback");n=Service(m);nh=n.open();self.assertEqual(n.revoke(nh),Status.OK);self.assertEqual(n.query(nh,t),(None,None));n=Service(m);nh=n.open();forged=replace(t);self.assertEqual(n.query(nh,forged),(None,None));self.assertEqual(n.query(nh,replace(t,serial=99)),(None,None))
 def test_invalid_recovery_never_discloses(self):
  for mutate in ("corrupt","ambiguous","wrongid","wrongrev","future","v1"):
   m,s,h,b=self.fresh();_,t=s.commit(h,b,"readback")
   if mutate=="corrupt":m.banks[1]=b"broken"
   elif mutate=="ambiguous":m.desc[0]=Desc(2,zlib.crc32(m.banks[0])&0xffffffff)
   elif mutate=="wrongid":m.banks[1]=encode(Record(b"x"*16,2,"Candidate","Recovered","closed"));m.desc[1]=Desc(2,zlib.crc32(m.banks[1])&0xffffffff)
   elif mutate=="wrongrev":m.banks[1]=encode(Record(RID,3,"Candidate","Recovered","closed"));m.desc[1]=Desc(2,zlib.crc32(m.banks[1])&0xffffffff)
   elif mutate=="future":m.banks[1]=b[:4]+b"\x03"+b[5:];m.desc[1]=Desc(2,zlib.crc32(m.banks[1])&0xffffffff)
   else:m.banks[1]=encode(CAND,1);m.desc[1]=Desc(2,zlib.crc32(m.banks[1])&0xffffffff)
   n=Service(m);self.assertEqual(n.query(n.open(),t),(Query.UNAVAILABLE_READ_ONLY,None))
 def test_query_does_not_mutate_medium(self):
  m,s,h,b=self.fresh();_,t=s.commit(h,b,"readback");before=copy.deepcopy((m.banks,m.desc));n=Service(m);n.query(n.open(),t);self.assertEqual((m.banks,m.desc),before)
 def test_v1_prior_is_private_canonical_v2(self):
  m=Medium(PRIOR,1);self.assertEqual(decode(m.prior),PRIOR);self.assertEqual(m.prior,encode(PRIOR,2));self.assertNotEqual(m.prior,encode(PRIOR,1))
 def test_generated_invalid_corpus(self):
  rng=random.Random(12);digest=hashlib.sha256();good=encode(CAND)
  for i in range(512):
   b=bytearray(good)
   if i%3==0:b[32]^=rng.randrange(1,256)
   elif i%3==1:b[4]=3
   else:b[-1]^=rng.randrange(1,256)
   digest.update(str(decode(bytes(b))).encode());self.assertIsNone(decode(bytes(b)))
  self.assertEqual(digest.hexdigest(),"a7808c660bb9dca83d0fe3f6d9eb03a22826b08f08f7e0f98c47cdb644a5a6a6")
if __name__=="__main__":unittest.main(verbosity=2)
