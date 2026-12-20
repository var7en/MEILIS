#!/usr/bin/env python3
import unittest
from delivery_qualification import *
class Tests(unittest.TestCase):
 def c(self,**kw):
  d=dict(source='s',artifact='a',inputs='i',target='host',excluded=(),evidence=('build','install','rollback','security'),rollback='r',review='missing');d.update(kw);return Candidate(**d)
 def test_complete_manifest(self):self.assertEqual(Qualification().check(self.c()),Status.ELIGIBLE)
 def test_missing_required_field_refuses(self):self.assertEqual(Qualification().check(self.c(rollback='')),Status.INELIGIBLE)
 def test_target_exclusion_refuses(self):self.assertEqual(Qualification().check(self.c(excluded=('host',))),Status.INELIGIBLE)
 def test_missing_evidence_refuses(self):self.assertEqual(Qualification().check(self.c(evidence=('build','install'))),Status.INELIGIBLE)
 def test_duplicate_evidence_refuses(self):self.assertEqual(Qualification().check(self.c(evidence=('build','install','rollback','security','build'))),Status.INELIGIBLE)
 def test_generated_malformed_refuses(self):
  for n in range(128):self.assertEqual(Qualification().check(self.c(source='' if n%2 else None)),Status.INELIGIBLE)
 def test_bounded_audit(self):
  q=Qualification();q.check(self.c());self.assertEqual(q.audit[-1],('Qualification','eligible'))
if __name__=='__main__':unittest.main(verbosity=2)
