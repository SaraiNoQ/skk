"""Offline editing checks. The legacy examples must also remain usable."""
from pathlib import Path
import sys
import unittest

H = Path(__file__).resolve().parents[1] / "skills/history-series-director"
sys.path.insert(0, str(H / "scripts"))
import history


class CivilizationTests(unittest.TestCase):
    def setUp(self):
        sample = H / "references/aegean"
        self.series = history.read(sample / "season.json")
        self.plan = history.read(sample / "plan.json")
        self.shots = self.plan["chapters"][0]["shots"]

    def test_sample_and_legacy(self):
        for folder in ("aegean", "example"):
            sample = H / "references" / folder
            warnings = []
            history.episode(history.read(sample / "plan.json"),
                            history.read(sample / "season.json"), warnings)
            self.assertEqual(warnings, [])

    def test_thread_index_and_gaps(self):
        self.series["civilization"]["threads"]["文字"] = "谁能读懂？"
        ep1, ep2 = self.series["episodes"]
        ep2["inquiry"]["threads"]["记忆"] = ep1["inquiry"]["threads"]["记忆"]
        warnings = []
        report = "\n".join(history.season(self.series, warnings))
        self.assertEqual(len(warnings), 2)
        self.assertIn(ep2["inquiry"]["threads"]["物证"], report)
        self.assertIn(ep1["period"], report)
        ep1["inquiry"]["threads"]["未登记"] = "新问题"
        with self.assertRaisesRegex(ValueError, "未定义线索"):
            history.season(self.series, [])

    def test_context_inherited_from_season_and_kept_out_of_script(self):
        del self.plan["history"]["mode"]
        ctx = self.plan["evidence"][0]["context"]
        report = "\n".join(history.episode(self.plan, self.series, []))
        self.assertIn(ctx["made"], report)
        self.assertNotIn(ctx["made"], "\n".join(history.manuscript(self.plan)))
        del ctx["about"]
        with self.assertRaisesRegex(ValueError, "context.about"):
            history.episode(self.plan, self.series, [])

    def test_literary_claim_cannot_become_fact_via_interpretation(self):
        shot = self.shots[-1]
        shot.update(reading="历史判断", claim=["I1"])
        self.plan["evidence"][-1]["basis"] = ["T1", "V1"]
        with self.assertRaisesRegex(ValueError, "历史判断"):
            history.episode(self.plan, None, [])
        self.plan["evidence"][-1]["basis"].append("P1")
        history.episode(self.plan, None, [])

    def test_comparison_counts_distinct_sources_not_interpretations(self):
        self.shots[-1]["claim"] = ["I1", "V1"]
        self.plan["evidence"][-1]["basis"] = ["V1"]
        with self.assertRaisesRegex(ValueError, "两个不同来源"):
            history.episode(self.plan, None, [])

    def test_myth_needs_label_even_indirectly(self):
        self.shots[-1].update(claim=["I1"], mode="文献", reading="材料观察")
        self.plan["evidence"][-1]["basis"].append("T1")
        del self.shots[-1]["label"]
        with self.assertRaisesRegex(ValueError, "S5.label"):
            history.episode(self.plan, None, [])

    def test_real_source_required(self):
        self.shots[-1]["claim"] = "I1"
        self.plan["evidence"][-1]["type"] = "example"
        del self.plan["evidence"][-1]["basis"]
        with self.assertRaisesRegex(ValueError, "可追溯的来源"):
            history.episode(self.plan, None, [])

    def test_year_zero_still_invalid_when_period_label_present(self):
        self.series["episodes"][0]["end"] = 0
        with self.assertRaisesRegex(ValueError, "年份"):
            history.season(self.series, [])
