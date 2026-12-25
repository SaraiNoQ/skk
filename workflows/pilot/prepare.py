"""Extract this pilot from a local E01 plan and build it with the original director."""
import argparse
import json
import subprocess
import sys
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description="从第一集抽取《天子拔剑》引子，离线编译")
    parser.add_argument("episode", type=Path, help="原单集目录，含 plan.json")
    parser.add_argument("director", type=Path, help="science-video-director/scripts/director.py")
    args = parser.parse_args()
    source = args.episode / "plan.json"
    plan = json.loads(source.read_text(encoding="utf-8-sig"))
    chapter = plan["chapters"][0]
    shots = chapter["shots"]
    if [s["id"] for s in shots] != [f"S{i:03}" for i in range(1, 12)] or "司马伷" not in shots[1]["line"]:
        raise SystemExit("这套剪辑只适用于《天子拔剑》原稿的前 11 镜，请按新稿修改节选和时间轴。")
    chapter.pop("bridge", None)
    shots[0]["say"] = shots[0]["line"]
    shots[1]["say"] = shots[1]["line"].replace("司马伷", "司马宙")
    shots[5]["say"] = shots[5]["line"].replace("吾人臣也。", "吾，人臣也。")
    shots[-1]["cut"] = "留片名与年份，黑场收尾"
    plan.update(chapters=[chapter], topic="与谁共天下　第一集　天子拔剑　序幕",
                question="六年前还不肯受群臣一拜的少年，为什么要亲自拔剑？",
                answer="天子还有名分，能不能让军队听命却是另一回事。",
                payoff="以少年与持剑者对切，回到曹丕受禅的二二〇年。")
    plan["history"].update(scope="excerpt", seconds=120, placement="第一集第一段，原文保留。")
    refs = {r["id"]: r for r in plan["evidence"]}
    needed = set()
    stack = []
    for shot in shots:
        claim = shot["claim"]
        stack.extend([claim] if isinstance(claim, str) else claim)
    while stack:
        item = stack.pop()
        if item not in needed:
            needed.add(item)
            basis = refs[item].get("basis", [])
            stack.extend([basis] if isinstance(basis, str) else basis)
    plan["evidence"] = [r for key, r in refs.items() if key in needed]
    channel = Path("channel").resolve()
    ep = channel / "episodes" / "pilot"
    if ep.exists():
        raise SystemExit("样片目录已存在，继续编译请直接使用 director.py build")
    cmd = [sys.executable, "-B", str(args.director.resolve())]
    subprocess.run(cmd + ["init", channel, "pilot", "--topic", plan["topic"],
                          "--engine", "custom", "--voice", "mimo-v2-5-tts"], check=True)
    def save(filename, data):
        (ep / filename).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    save("plan.json", plan)
    style = json.loads((args.episode / "style.json").read_text(encoding="utf-8"))
    style["voice"]["direction"] = "请用标准普通话，低声而有力量地讲述一部中国历史纪录片。沉着、亲近，像在向一个人讲旧事。语速中慢，每分钟约二百二十个汉字。句末给画面留一点时间，疑问自然下落，不用播音腔，不要耳语，不加额外台词，无音乐。"
    style["art"].update(intent="冷墨、铜金与朱衣。绘画重现场景，动态模型只表示行动关系。", material="墨色绢画与木质微缩沙盘", camera="沿门轴运动，在剑锋和车驾之间以形状对切，迁徙图保留时代与方向。")
    save("style.json", style)
    save("lexicon.json", {"曹髦":{"reading":"cao2 mao2"}, "习凿齿":{"reading":"xi2 zao2 chi3"},
                          "还礼":{"reading":"huan2 li3"}, "司马宙":{"reading":"si1 ma3 zhou4"},
                          "止车门":{"reading":"zhi3 che1 men2"}})
    subprocess.run(cmd + ["build", ep], check=True)


if __name__ == "__main__":
    main()
