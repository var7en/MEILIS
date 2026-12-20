#!/usr/bin/env python3
import unittest
from dataclasses import replace
from record_object_binding import *
class Tests(unittest.TestCase):
 def fresh(self):
  r=Ref(1,1,1,"note");return Store(),Grant(r),r
 def test_exact_publishes(self):
  s,g,r=self.fresh();self.assertEqual(s.bind(g,make(r,1,b"x")),Status.COMMITTED)
 def test_cross_object_replay_refuses(self):
  s,g,r=self.fresh();self.assertEqual(s.bind(g,make(Ref(1,2,1,"note"),1,b"x")),Status.DENIED);self.assertFalse(s.current)
 def test_generation_kind_mismatch(self):
  s,g,r=self.fresh();self.assertEqual(s.bind(g,make(Ref(1,1,2,"note"),1,b"x")),Status.STALE);self.assertEqual(s.bind(g,make(Ref(1,1,1,"other"),1,b"x")),Status.DENIED)
 def test_revoked_refuses(self):
  s,g,r=self.fresh();self.assertEqual(s.bind(replace(g,live=False),make(r,1,b"x")),Status.REVOKED)
 def test_duplicate_and_old_no_mutation(self):
  s,g,r=self.fresh();one=make(r,2,b"one");self.assertEqual(s.bind(g,one),Status.COMMITTED);self.assertEqual(s.bind(g,make(r,2,b"new")),Status.NOT_COMMITTED);self.assertEqual(s.bind(g,make(r,1,b"old")),Status.NOT_COMMITTED);self.assertEqual(s.current[r],one)
 def test_malformed_before_lookup(self):
  s,g,r=self.fresh();bad=replace(make(r,1,b"x"),digest=b"bad");self.assertEqual(s.bind(g,bad),Status.INVALID);self.assertEqual(s.lookups,0)
 def test_copy_mutation_fails(self):
  s,g,r=self.fresh();c=make(r,1,b"x");self.assertEqual(s.bind(g,replace(c,payload=b"y")),Status.INVALID)
 def test_generated_cross_object(self):
  s,g,r=self.fresh()
  for i in range(128):self.assertEqual(s.bind(g,make(Ref(1,2+i,1,"note"),1,b"x")),Status.DENIED)
if __name__=='__main__':unittest.main(verbosity=2)
