"""A philosophy pass is optional and stays separate from the spoken copy."""
from pathlib import Path
import sys
import unittest

H = Path(__file__).resolve().parents[1] / "skills/history-series-director"
sys.path.insert(0, str(H / "scripts"))
import history


class PhilosophyTests(unittest.TestCase):
    def setUp(self):
        sample = H / "references/philosophy"
        self.season = history.read(sample / "season.json")
        self.ep = self.season["episodes"][0]
        self.plan = history.read(sample / "plan.json")
        self.index = self.plan["history"]["philosophy"]
        self.shots = {s["id"]: s for s in self.plan["chapters"][0]["shots"]}

    def check_fails(self, message):
        with self.assertRaisesRegex(ValueError, message):
            history.episode(self.plan, self.season, [])

    def test_report_contains_the_reading_without_polluting_manuscript(self):
        warnings = []
        season = "\n".join(history.season(self.season, warnings))
        self.assertIn("15 分钟", season)
        self.assertIn(self.season["mythology"]["philosophy"]["return"], season)
        self.assertIn(self.ep["philosophy"]["counterexample"], season)
        report = "\n".join(history.episode(self.plan, self.season, warnings))
        prose = "\n".join(history.manuscript(self.plan))
        self.assertIn(self.index["question"], report)
        self.assertNotIn(self.index["question"], prose)
        for key, label in history.PHILOSOPHY.items():
            sid = self.index[key]
            self.assertIn(f"{label} · {sid}", report)
            self.assertEqual(prose.count(self.shots[sid]["line"]), 1)
        self.assertEqual(warnings, [])

    def test_independent_upgrades(self):
        warnings = []
        history.episode(self.plan, None, warnings)
        del self.season["mythology"]["philosophy"]
        notes = self.ep.pop("philosophy")
        history.episode(self.plan, self.season, warnings)
        self.ep["philosophy"] = notes
        del self.plan["history"]["philosophy"]
        history.episode(self.plan, self.season, warnings)
        self.assertEqual(warnings, [])
        self.plan["history"]["scope"] = "full"
        history.episode(self.plan, self.season, warnings)
        self.assertTrue(any("尚未标明" in w for w in warnings))

    def test_incomplete_season_or_episode_notes(self):
        self.season["mythology"]["philosophy"]["return"] = " "
        self.check_fails("mythology.philosophy.return")
        del self.season["mythology"]["philosophy"]
        del self.ep["philosophy"]["counterexample"]
        self.check_fails("M01.philosophy.counterexample")

    def test_missing_duplicate_and_wrong_ids(self):
        self.index["counterexample"] = "E4"
        self.check_fails("无效引用 E4")
        self.index["counterexample"] = self.index["action"]
        self.check_fails("不同镜头")
        del self.index["counterexample"]
        self.check_fails("history.philosophy.counterexample")

    def test_late_action_or_early_payoff(self):
        self.index["payoff"] = "S4"
        self.check_fails("回扣之前")
        self.index.update(payoff="S7", action="S6", counterexample="S4")
        self.check_fails("先呈现行动")

    def test_interpretation_needs_an_action_basis_not_just_adjacent_citation(self):
        self.plan["evidence"][-1]["basis"] = ["E3"]
        self.check_fails("没有追到 S3 行动依据")
        self.shots["S5"]["claim"] = ["E2", "E3"]
        self.check_fails("直接引用")

    def test_interpretation_cannot_hide_in_a_story_or_pose_as_history(self):
        self.shots["S5"]["reading"] = "传统叙事"
        self.check_fails("分镜")
        self.shots["S5"]["reading"] = "历史判断"
        self.check_fails("历史判断")
        self.shots["S5"]["reading"] = "材料对读"
        self.check_fails("需要标注编导解读")

    def test_distinct_passage_and_cross_chapter_index(self):
        self.shots["S6"]["claim"] = "E2"
        self.check_fails("另一条材料")
        self.shots["S6"]["claim"] = "E4"
        first = self.plan["chapters"][0]
        first["bridge"] = "换到下一代再问。"
        second = {"id": "C2", "question": "下一代呢？", "result": "结果有别。",
                  "shots": first["shots"][5:]}
        first["shots"] = first["shots"][:5]
        self.plan["chapters"].append(second)
        warnings = []
        history.episode(self.plan, self.season, warnings)
        self.assertEqual(warnings, [])

    def test_misreadings_are_review_prompts_not_censorship_of_quotations(self):
        self.shots["S1"]["caption"] = "每代儿子都弑父？"
        self.shots["S2"]["say"] = "古希腊人都信轮回？先读原诗中的镰刀。"
        warnings = []
        history.episode(self.plan, self.season, warnings)
        self.assertTrue(any("S1" in w and "杀父" in w for w in warnings))
        self.assertTrue(any("S2" in w and "灵魂转生" in w for w in warnings))

    def test_indirect_source_check_and_pending_material(self):
        self.plan["evidence"].append({
            "id": "I2", "type": "interpretation", "basis": ["I1"], "status": "qualified",
            "claim": "再读母亲的选择", "source": "编导", "locator": "同段", "limit": "本诗"
        })
        self.shots["S5"]["claim"] = ["I2", "E2", "E3"]
        history.episode(self.plan, self.season, [])
        self.plan["evidence"][-2]["status"] = "pending"
        self.check_fails("待查材料 I1")
