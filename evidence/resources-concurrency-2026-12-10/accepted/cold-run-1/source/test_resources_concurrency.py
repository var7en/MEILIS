#!/usr/bin/env python3
import unittest
from resources_concurrency import *
class Tests(unittest.TestCase):
 def r(self,i,obj=1,cost=2):return Request(str(i),obj,cost)
 def test_admission_and_completion_release(self):
  q=Queue();self.assertEqual(q.admit(self.r(1)),Status.ADMITTED);self.assertEqual(q.complete('1'),Status.COMPLETED);self.assertEqual((q.used_slots,q.used_bytes),(0,0))
 def test_exhaustion_has_no_partial_reservation(self):
  q=Queue(1,2);q.admit(self.r(1));self.assertEqual(q.admit(self.r(2)),Status.REFUSED);self.assertEqual((q.used_slots,q.used_bytes),(1,2))
 def test_invalid_and_pre_cancel_do_not_reserve(self):
  q=Queue();self.assertEqual(q.admit(self.r(1,cost=0)),Status.REFUSED);self.assertEqual(q.admit(self.r(2),True),Status.CANCELLED);self.assertFalse(q.pending)
 def test_waiting_cancel_releases_once(self):
  q=Queue();q.admit(self.r(1));self.assertEqual(q.cancel('1'),Status.CANCELLED);self.assertEqual((q.used_slots,q.used_bytes),(0,0));self.assertEqual(q.cancel('1'),Status.REFUSED)
 def test_same_object_fifo(self):
  q=Queue(3,8);q.admit(self.r(1));q.admit(self.r(2));self.assertEqual(q.complete('2'),Status.REFUSED);self.assertEqual(q.complete('1'),Status.COMPLETED);self.assertEqual(q.complete('2'),Status.COMPLETED)
 def test_independent_object_can_complete(self):
  q=Queue(3,8);q.admit(self.r(1,1));q.admit(self.r(2,2));self.assertEqual(q.complete('2'),Status.COMPLETED)
 def test_generated_over_budget_refuses(self):
  for n in range(128):self.assertEqual(Queue(1,4).admit(self.r(n,cost=5+n)),Status.REFUSED)
 def test_bounded_audit(self):
  q=Queue();q.admit(self.r('secret',99));self.assertNotIn('secret',repr(q.audit[-1]));self.assertNotIn('99',repr(q.audit[-1]))
if __name__=='__main__':unittest.main(verbosity=2)
