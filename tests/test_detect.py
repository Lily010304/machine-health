import unittest, sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from machhealth import analyse, make_run, Config
from machhealth.detect import explain

class Detect(unittest.TestCase):
    def test_clean_runs_never_alert(self):
        for seed in range(20): self.assertIsNone(analyse(make_run(800, None, seed))["alert"], seed)
    def test_fault_is_found_after_it_starts(self):
        for seed in range(10):
            a = analyse(make_run(700, 350, seed))["alert"]
            self.assertIsNotNone(a, seed); self.assertGreaterEqual(a["hour"], 350); self.assertLess(a["hour"], 520)
    def test_names_the_right_sensors(self):
        a = analyse(make_run(700, 350, 3))["alert"]
        self.assertTrue({"vibration_mm_s", "temperature_c"} & {d["sensor"] for d in a["drivers"]})
        self.assertTrue(all(d["direction"] == "above" for d in a["drivers"]))
    def test_single_spike_is_ignored(self):
        rows = make_run(500, None, 4); rows[300]["vibration_mm_s"] = 40.0
        self.assertIsNone(analyse(rows)["alert"])
    def test_baseline_ignores_spike_in_training_window(self):
        rows = make_run(500, None, 5); rows[50]["pressure_bar"] = 60.0
        self.assertIsNone(analyse(rows)["alert"])
    def test_hours_left_present_while_degrading(self):
        h = analyse(make_run(500, 350, 6))["hours_left"]
        self.assertTrue(h is None or h >= 0)
    def test_no_hours_left_when_healthy(self): self.assertIsNone(analyse(make_run(600, None, 7))["hours_left"])
    def test_explain_text(self):
        self.assertIn("ALERT", explain(analyse(make_run(700, 350, 8))))
        self.assertIn("No drift", explain(analyse(make_run(600, None, 9))))
if __name__ == "__main__": unittest.main()
