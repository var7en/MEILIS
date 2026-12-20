#!/usr/bin/env python3
from __future__ import annotations
import unittest
from principal_object_authority import *

class AuthorityTests(unittest.TestCase):
 def fresh(self, sensitive=False):
  k=KernelFixture();p=k.principal();a=k.issue(p,"record",frozenset({"one","two"}),frozenset({"read","write"}),3,10,sensitive);return k,p,a
 def test_malformed_refuses_before_lookup(self):
  k,p,a=self.fresh()
  for bad in (None,RouteToken(a.serial),Authority(a.serial,p,"record",frozenset({"one"}),frozenset({"read"}),1,1,False),"raw/path"):
   self.assertEqual(k.authorize(bad,"read","one",0),Status.INVALID)
  self.assertEqual(k.lookups,0)
 def test_stale_precedes_revocation(self):
  k,p,a=self.fresh();k.revoke(a);k.retire(p)
  self.assertEqual(k.authorize(a,"read","one",0),Status.STALE_HANDLE)
 def test_parent_and_child_revocation(self):
  k,p,a=self.fresh();c=k.delegate(a,scope=frozenset({"one"}),rights=frozenset({"read"}),quota=1,expires_at=5);self.assertIsNotNone(c)
  self.assertEqual(k.revoke(a),Status.ALLOWED);self.assertEqual(k.authorize(c,"read","one",0),Status.REVOKED)
  k,p,a=self.fresh();c=k.delegate(a,scope=frozenset({"one"}),rights=frozenset({"read"}),quota=1,expires_at=5);k.revoke(c)
  self.assertEqual(k.authorize(a,"read","two",0),Status.ALLOWED);self.assertEqual(k.authorize(c,"read","one",0),Status.REVOKED)
 def test_every_widening_refuses(self):
  k,p,a=self.fresh(True);foreign=k.principal(2)
  attempts=[dict(scope=frozenset({"one","other"}),rights=frozenset({"read"}),quota=1,expires_at=1),dict(scope=frozenset({"one"}),rights=frozenset({"read","delete"}),quota=1,expires_at=1),dict(scope=frozenset({"one"}),rights=frozenset({"read"}),quota=4,expires_at=1),dict(scope=frozenset({"one"}),rights=frozenset({"read"}),quota=1,expires_at=11),dict(scope=frozenset({"one"}),rights=frozenset({"read"}),quota=1,expires_at=1,subject=foreign),dict(scope=frozenset({"one"}),rights=frozenset({"read"}),quota=1,expires_at=1,sensitive=False)]
  self.assertTrue(all(k.delegate(a,**attempt) is None for attempt in attempts))
 def test_expiry_quota_and_delegation_reservation(self):
  k,p,a=self.fresh();c=k.delegate(a,scope=frozenset({"one"}),rights=frozenset({"read"}),quota=2,expires_at=5)
  self.assertIsNone(k.delegate(a,scope=frozenset({"one"}),rights=frozenset({"read"}),quota=2,expires_at=5))
  self.assertEqual(k.authorize(c,"read","one",6),Status.TIMEOUT)
  self.assertEqual(k.authorize(c,"read","one",1),Status.ALLOWED);self.assertEqual(k.authorize(c,"read","one",1),Status.ALLOWED);self.assertEqual(k.authorize(c,"read","one",1),Status.QUOTA)
 def test_sensitive_security_fail_closed(self):
  k,p,a=self.fresh(True);k.security_available=False
  self.assertEqual(k.authorize(a,"read","one",0),Status.UNAVAILABLE);k.security_available=True
  self.assertEqual(k.authorize(a,"read","one",0),Status.DENIED);k.security_allowed.add(a.serial)
  self.assertEqual(k.authorize(a,"read","one",0),Status.ALLOWED)
 def test_foreign_scope_and_profiles_do_not_disclose(self):
  k,p,a=self.fresh();q=k.principal(2);b=k.issue(q,"record",frozenset({"one"}),frozenset({"read"}),1,2)
  self.assertEqual(k.authorize(a,"read","secret",0),Status.DENIED);self.assertEqual(k.authorize(b,"read","two",0),Status.DENIED);self.assertEqual(k.lookups,0)
  self.assertNotIn("systemTier",a.__dict__);self.assertNotIn("installPreset",a.__dict__);self.assertNotIn("personaTemplate",a.__dict__)
 def test_route_copy_cannot_be_authority(self):
  k,p,a=self.fresh();route=RouteToken(a.serial)
  self.assertEqual(k.authorize(route,"read","one",0),Status.INVALID);self.assertEqual(k.authorize(Authority(a.serial,a.subject,a.object_class,a.scope,a.rights,a.quota,a.expires_at,a.sensitive),"read","one",0),Status.INVALID)
 def test_audit_is_bounded_nonsecret_metadata(self):
  k,p,a=self.fresh();k.authorize(a,"read","secret-path",0);event=k.audit[-1]
  self.assertEqual(event,Audit("KernelFixture","DENIED",p.generation));self.assertNotIn("secret",repr(event))
 def test_generated_bad_authorities(self):
  k,p,a=self.fresh()
  for i in range(128):
   forged=Authority(a.serial+i+1,p,"record",frozenset({str(i)}),frozenset({"read"}),1,1,False)
   self.assertEqual(k.authorize(forged,"read",str(i),0),Status.INVALID)

if __name__=="__main__":unittest.main(verbosity=2)
