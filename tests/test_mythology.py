"""Story order, version control and a readable handoff for myth episodes."""
from pathlib import Path
import sys
import unittest

H = Path(__file__).resolve().parents[1] / "skills/history-series-director"
sys.path.insert(0, str(H / "scripts"))
import history


class MythologyTests(unittest.TestCase):
    def setUp(self):
        sample = H / "references/myth"
        self.season = history.read(sample / "season.json")
        self.plan = history.read(sample / "plan.json")
        self.ep = self.season["episodes"][1]
        self.shots = self.plan["chapters"][0]["shots"]

    def check_fails(self, reason):
        with self.assertRaisesRegex(ValueError, reason):
            history.episode(self.plan, self.season, [])

    def test_report_and_standalone(self):
        warnings = []
        text = "\n".join(history.season(self.season, warnings))
        self.assertIn(self.ep["boundary"], text)
        self.assertIn(self.season["sources"][0]["period"], text)
        history.episode(self.plan, None, warnings)
        del self.plan["history"]["mode"]
        report = "\n".join(history.episode(self.plan, self.season, warnings))
        for field in (self.shots[-1]["difference"], self.shots[-2]["switch"], "OV · 罗马"):
            self.assertIn(field, report)
            self.assertNotIn(field, "\n".join(history.manuscript(self.plan)))
        self.assertEqual(warnings, [])

    def test_story_order_is_not_calendar_order(self):
        self.ep["start"] = -500
        self.check_fails("讲述顺序")
        del self.ep["start"]
        del self.season["sources"][0]["period"]
        self.check_fails("period")

    def test_wrong_mode_or_lead(self):
        self.plan["history"]["mode"] = "civilization"
        self.check_fails("模式不一致")
        self.plan["history"]["mode"] = "mythology"
        self.plan["history"]["lead"] = "OV"
        self.check_fails("主讲材料与季纲不一致")
        self.ep["lead"] = "TH"
        self.check_fails("主讲材料未列入")

    def test_standalone_lead_does_not_silently_disable_checks(self):
        self.plan["history"]["mode"] = "mythlogy"
        with self.assertRaisesRegex(ValueError, "模式不一致"):
            history.episode(self.plan, None, [])
        del self.plan["history"]["mode"]
        self.shots[0]["claim"] = ["D1", "O1"]
        with self.assertRaisesRegex(ValueError, "拼成"):
            history.episode(self.plan, None, [])

    def test_other_episode_source_rejected(self):
        self.plan["evidence"][0]["context"]["witness"] = "TH"
        self.check_fails("版本未列入")
        self.ep["refs"] = "HD"
        self.plan["evidence"][0]["context"]["witness"] = "H"
        self.check_fails("版本未列入")

    def test_same_work_two_passages_not_two_versions(self):
        self.shots[-1]["claim"] = ["D1", "D2"]
        self.check_fails("不同版本")

    def test_difference_and_switch_are_visible(self):
        del self.shots[-1]["difference"]
        self.check_fails("S5.difference")
        del self.shots[-2]["switch"]
        self.check_fails("S4.switch")

    def test_indirect_mix_and_pending(self):
        self.plan["evidence"].append({
            "id":"I", "type":"interpretation", "basis":["D2", "O1"], "status":"qualified",
            "claim":"比较两个版本", "source":"对读", "locator":"两首诗", "limit":"限定于此"
        })
        self.shots[0]["claim"] = "I"
        self.check_fails("拼成")
        self.plan["evidence"][-2]["status"] = "pending"
        self.check_fails("待查材料")

    def test_folklore_is_not_direct_historical_proof(self):
        self.plan["evidence"][0]["context"]["kind"] = "采录传说"
        history.episode(self.plan, self.season, [])
        self.shots[0]["reading"] = "历史判断"
        self.check_fails("历史判断")

    def test_full_episode_needs_the_lead_in_use(self):
        self.plan["history"]["scope"] = "full"
        self.plan["chapters"][0]["shots"] = [self.shots[-2]]
        self.check_fails("没有用到主讲材料")

    def test_observations_keep_labels(self):
        self.shots[2]["mode"] = "文献"
        del self.shots[2]["label"]
        self.check_fails("S3.label")
