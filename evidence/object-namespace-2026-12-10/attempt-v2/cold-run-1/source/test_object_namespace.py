#!/usr/bin/env python3
import unittest
from object_namespace import *
class Tests(unittest.TestCase):
 def fresh(self):
  n=Namespace();w=n.workspace();a=n.authority(w);r=n.create(a,b"one");return n,w,a,r
 def test_malformed_prelookup(self):
  n,w,a,r=self.fresh()
  for ref in (None,"path",Ref(w,1,1,1,"bad")):self.assertNotEqual(n.resolve(a,ref)[0],Status.OK)
  self.assertEqual(n.lookups,0)
 def test_revoked_prelookup(self):
  n,w,a,r=self.fresh();a=Authority(a.serial,a.workspace,a.workspace_gen,a.kind,live=False);self.assertEqual(n.resolve(a,r)[0],Status.REVOKED);self.assertEqual(n.lookups,0)
 def test_foreign_non_disclosing(self):
  n,w,a,r=self.fresh();other=n.workspace(2);b=n.authority(other);self.assertEqual(n.resolve(b,r)[0],Status.DENIED);self.assertEqual(n.lookups,0)
 def test_collision_fixture_identity_unique(self):
  n,w,a,r=nw=self.fresh();s=n.create(a,b"two");self.assertNotEqual(r.object_id,s.object_id);self.assertEqual(n.resolve(a,r),(Status.OK,b"one"));self.assertEqual(n.resolve(a,s),(Status.OK,b"two"))
 def test_delete_recreate_no_alias(self):
  n,w,a,r=self.fresh();self.assertEqual(n.delete(a,r),Status.OK);s=n.create(a,b"new");self.assertEqual(n.resolve(a,r),(Status.STALE,None));self.assertEqual(n.resolve(a,s),(Status.OK,b"new"))
 def test_stale_workspace_generation(self):
  n,w,a,r=self.fresh();n.workspace(w);self.assertEqual(n.resolve(a,r)[0],Status.REVOKED);fresh=n.authority(w);self.assertEqual(n.resolve(fresh,r)[0],Status.DENIED)
 def test_tombstone_fails_closed(self):
  n,w,a,r=self.fresh();n.delete(a,r);self.assertIn((w,r.object_id,r.object_gen),n.tombstones);self.assertEqual(n.resolve(a,r),(Status.STALE,None))
 def test_copied_mutation_no_retarget(self):
  n,w,a,r=self.fresh();s=n.create(a,b"two");scoped=n.authority(w,object_id=r.object_id);mut=Ref(r.workspace,r.workspace_gen,s.object_id,r.object_gen,r.kind);self.assertEqual(n.resolve(scoped,mut)[0],Status.DENIED)
 def test_audit_nonsecret(self):
  n,w,a,r=self.fresh();n.resolve(a,Ref(w,1,99,1,"record"));self.assertEqual(n.audit[-1],Audit("Namespace","NOT_FOUND",1));self.assertNotIn("99",repr(n.audit[-1]))
 def test_generated_references(self):
  n,w,a,r=self.fresh()
  for i in range(128):self.assertNotEqual(n.resolve(a,Ref(w,1,1000+i,1,"record"))[0],Status.OK)
if __name__=="__main__":unittest.main(verbosity=2)
