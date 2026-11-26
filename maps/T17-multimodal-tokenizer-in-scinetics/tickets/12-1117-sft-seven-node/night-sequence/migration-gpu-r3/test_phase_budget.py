import unittest
from phase_budget import phase_window
class Timing(unittest.TestCase):
 def test_save_before_stop(self):
  for phase,now in [("save106",60),("resume108",930)]:
   end,save=phase_window(phase,now,1800)
   self.assertLess(now,save);self.assertEqual(end-save,300);self.assertLessEqual(end,1770)
 def test_admission_boundary(self):
  self.assertEqual(phase_window("resume108",930,1800),(1770,1470))
  with self.assertRaises(TimeoutError):phase_window("resume108",930.001,1800)
 def test_short_old_attempt_refused(self):
  with self.assertRaises(TimeoutError):phase_window("nccl",0,1084)
 def test_nccl_leaves_both_reserves(self):
  self.assertEqual(phase_window("nccl",0,1800),(90,None))
 def test_first_phase_admission(self):
  self.assertEqual(phase_window("save106",90,1800),(930,630))
  with self.assertRaises(TimeoutError):phase_window("save106",90.001,1800)
if __name__ == "__main__":unittest.main()
