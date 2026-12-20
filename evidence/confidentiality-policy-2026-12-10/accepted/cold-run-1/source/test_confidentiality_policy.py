#!/usr/bin/env python3
import unittest
from confidentiality_policy import *
class Tests(unittest.TestCase):
 def c(self,**kw):return Context(1,2,'storage',**kw)
 def test_authorized_without_key_disclosure(self):self.assertEqual(Policy(1,2).request(self.c()),Status.ALLOWED)
 def test_locked_and_revoked_fail_closed(self):
  p=Policy(1,2);self.assertEqual(p.request(self.c(locked=True)),Status.DENIED);self.assertEqual(p.request(self.c(revoked=True)),Status.DENIED)
 def test_foreign_malformed_and_unavailable_refuse(self):
  p=Policy(1,2);self.assertEqual(p.request(Context(9,2,'storage')),Status.DENIED);self.assertEqual(p.request(None),Status.DENIED);self.assertEqual(p.request(self.c(available=False)),Status.UNAVAILABLE_READ_ONLY)
 def test_no_unprotected_fallback(self):self.assertNotEqual(Policy(1,2).request(self.c(locked=True)),Status.ALLOWED)
 def test_bounded_audit(self):
  p=Policy(1,2);p.request(self.c());self.assertEqual(p.audit[-1][0],'KeyPolicy');self.assertEqual(p.audit[-1][1],'allowed');self.assertEqual(len(p.audit[-1][2]),12)
 def test_generated_hostile_contexts_refuse(self):
  p=Policy(1,2)
  for n in range(128):self.assertEqual(p.request(Context(n+3,2,'storage')),Status.DENIED)
if __name__=='__main__':unittest.main(verbosity=2)
