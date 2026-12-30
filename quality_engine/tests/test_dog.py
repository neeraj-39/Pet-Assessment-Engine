"""Run: python3 -m unittest quality_engine.tests.test_dog
Each test breaks (or fixes) a copy of one engine rule in memory and checks that the quality engine notices. No file is changed."""
import unittest
from unittest import mock
from engine.dog import mapping, report, rubric, urgency
from quality_engine.dog import checks, fixes, runs


def found(rows):
    return {r.problem for r in rows if r.problem}


class CatchesFaults(unittest.TestCase):
    def test_missed_emergency_in_old_dogs(self):
        real = report.aborted
        with mock.patch.object(report, "aborted", lambda a, now=None: None if mapping.age_months(a["age"]) > 120 else real(a, now)):
            self.assertIn("emergency_lost", found(checks.check_emergencies()))

    def test_softer_warning_for_old_dogs(self):
        real = urgency.findings

        def soft(a, p):
            return [dict(f, band="U3") if p.get("life_stage") == "Senior" and f["band"] == "U2" else f for f in real(a, p)]
        with mock.patch.object(urgency, "findings", soft):
            self.assertIn("urgency_softer", found(checks.check_warning_signs()))

    def test_changed_scoring_is_noticed(self):
        with mock.patch.dict(rubric.PEER, medical=80):
            self.assertIn("engine_changed", found(checks.check_safety()))

    def test_weight_ignored(self):
        with mock.patch.object(mapping, "weight_lb", lambda w: 50.0):
            self.assertIn("no_response", found(checks.check_weight()))

    def test_age_based_target_clears_the_flag(self):
        real = rubric.activity
        with mock.patch.object(rubric, "activity", lambda a: real(dict(a, activity_target_min=30) if a.get("life_stage") == "Senior" else a)):
            rows = [r for r in checks.check_ayden() if r.measure == "activity target (min)"]
        self.assertEqual([r.verdict for r in rows], ["OK"])


class Basics(unittest.TestCase):
    def test_known_numbers(self):
        a, b = runs.dog("German Shepherd", 36, 73), runs.dog("German Shepherd", 156, 73)
        self.assertEqual((a.overall, b.overall, a.peer, b.peer, a.target, b.target), (77, 76, 87, 87, 60, 60))
        self.assertEqual(runs.Run(runs.milo()).overall, 71)
        self.assertEqual(runs.Run(runs.ayden()).overall, 65)

    def test_points_add_up_for_ayden(self):
        f = fixes.compare()
        self.assertAlmostEqual(sum(p for _, p in f["lost"]), f["now"]["gap"], delta=1)
        self.assertEqual(f["peer_in_engine"]["gap"], f["now"]["gap"])

    def test_no_safety_problem_today(self):
        self.assertFalse(found(checks.check_safety() + checks.check_warning_signs()))


if __name__ == "__main__":
    unittest.main()
