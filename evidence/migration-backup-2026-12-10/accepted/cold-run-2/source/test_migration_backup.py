#!/usr/bin/env python3
from dataclasses import replace
import unittest
from migration_backup import *
class Tests(unittest.TestCase):
 def b(self,r=1,p=b'one',s=2):return create(11,1,r,s,p)
 def test_export_restore(self):
  status,bundle=Backup(11,self.b()).export(); self.assertEqual(status,Status.ALREADY_PRESENT)
  target=Backup(11);self.assertEqual(target.restore(bundle)[0],Status.RESTORED);self.assertEqual(target.current,bundle)
 def test_invalid_refuses_before_mutation(self):
  target=Backup(11); bad=replace(self.b(),digest=b'x');self.assertEqual(target.restore(bad)[0],Status.REFUSED);self.assertIsNone(target.current)
 def test_foreign_and_future_schema_refuse(self):
  target=Backup(11);self.assertEqual(target.restore(create(12,1,1,2,b'x'))[0],Status.REFUSED);self.assertEqual(target.restore(create(11,1,1,3,b'x'))[0],Status.REFUSED)
 def test_no_downgrade(self):
  target=Backup(11,self.b(2,b'two'));self.assertEqual(target.restore(self.b())[0],Status.REFUSED);self.assertEqual(target.current,self.b(2,b'two'))
 def test_exact_replay_noop_and_conflict_refusal(self):
  target=Backup(11,self.b());self.assertEqual(target.restore(self.b())[0],Status.ALREADY_PRESENT);self.assertEqual(target.restore(self.b(1,b'other'))[0],Status.REFUSED)
 def test_newer_revision_restores(self):
  target=Backup(11,self.b());self.assertEqual(target.restore(self.b(2,b'two'))[0],Status.RESTORED)
 def test_read_only_and_invalid_source(self):
  self.assertEqual(Backup(11,self.b(),True).export()[0],Status.UNAVAILABLE_READ_ONLY);self.assertEqual(Backup(11,self.b(),True).restore(self.b())[0],Status.UNAVAILABLE_READ_ONLY)
 def test_export_has_no_mutation_and_audit_bounded(self):
  service=Backup(11,self.b(p=b'secret'));before=service.current;service.export();self.assertEqual(service.current,before);self.assertNotIn('secret',repr(service.audit[-1]));self.assertNotIn('11',repr(service.audit[-1]))
 def test_generated_corrupt_corpus_refuses(self):
  for n in range(128):self.assertEqual(Backup(11).restore(replace(self.b(n+1),digest=n.to_bytes(2,'big')))[0],Status.REFUSED)
if __name__=='__main__':unittest.main(verbosity=2)
