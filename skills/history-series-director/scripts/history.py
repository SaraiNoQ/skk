#!/usr/bin/env python3
"""Offline editorial checks and Markdown exports. Never contacts a provider."""
import argparse
import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def nonempty(x):
    return isinstance(x, str) and bool(x.strip())


def fields(obj, names, where):
    check(isinstance(obj, dict), f"{where} 需要对象")
    for k in names.split():
        check(nonempty(obj.get(k)), f"{where}.{k} 需要非空文本")


def many(rows, where):
    check(isinstance(rows, list) and rows, f"{where} 需要非空列表")
    return rows


def number(n, where):
    check(type(n) in (int, float) and math.isfinite(n) and n > 0, f"{where} 需要正数")
    return n


def keyed(rows, names, where, seen):
    result = {}
    for i, row in enumerate(many(rows, where), 1):
        fields(row, 'id ' + names, f"{where}[{i}]")
        key = row['id']
        check(re.fullmatch(r'[\w.-]+', key) and key not in seen, f"ID 重复或非法 {key}")
        seen.add(key)
        result[key] = row
    return result


def links(keys, records, where):
    if isinstance(keys, str):
        keys = [keys]
    for k in many(keys, where):
        check(nonempty(k) and k in records, f"{where} 无效引用 {k}")
    return keys


def no_duplicates(pairs):
    data = {}
    for k, v in pairs:
        check(k not in data, f"JSON 键重复 {k}")
        data[k] = v
    return data


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=no_duplicates)


def year(y):
    check(type(y) is int and y != 0, f"年份必须为非零整数，收到 {y!r}")
    return str(y) if y > 0 else "前" + str(-y)


def span(ep):
    a, b = year(ep['start']), year(ep['end'])
    return (a if a == b else a + '–' + b) + ' 年'


def duration(seconds):
    if seconds < 120:
        return f"{seconds:g} 秒"
    minutes, rest = divmod(seconds, 60)
    return f"{minutes:g} 分 {rest:g} 秒" if rest else f"{minutes:g} 分钟"


def source_text(s):
    name, _, url = s.rpartition(" ")
    if url.startswith(("https://", "http://")) and name.strip():
        return f"[{name.strip()}](<{url}>)"
    return s


def mix(budget, total):
    return "　·　".join(f"{actor} {duration(sec)}（{sec/total:.1%}）"
                     for actor, sec in budget.items())


def text_map(data, where):
    check(isinstance(data, dict) and data and
          all(nonempty(k) and nonempty(v) for k, v in data.items()),
          f"{where} 需要非空的名称与文字说明")
    return data


def inquiry_lines(ep, threads, coverage, warnings):
    key = ep['id']
    entry = ep.get('inquiry')
    fields(entry, 'form opening boundary', key + '.inquiry')
    notes = text_map(entry.get('threads'), key + '.inquiry.threads')
    lines = [f"- **{entry['form']} · 开场**　{entry['opening']}",
             f"- **证据边界**　{entry['boundary']}"]
    for name, step in notes.items():
        check(name in threads, f"{key} 未定义线索 {name}")
        if step.strip() in coverage[name].values():
            warnings.append(f"{key} 的“{name}”与前集重复，检查本集新增的观察")
        coverage[name][key] = step.strip()
    return lines


def thread_index(threads, coverage, warnings):
    if not threads:
        return []
    lines = ["## 跨集线索索引", ""]
    for name, question in threads.items():
        lines.extend([f"### {name}　{question}", ""])
        if not coverage[name]:
            warnings.append(f"线索“{name}”尚未安排主讲集")
        lines.extend(f"- **{key}**　{step}" for key, step in coverage[name].items())
        lines.append("")
    return lines


PHILOSOPHY = {
    'action': '行动与后果', 'reading': '编导解读',
    'counterexample': '反例或异读', 'payoff': '回看开场',
}


def review_generalizations(where, text, warnings):
    """Flag risky wording for a human editor, including quotations to be rebutted."""
    text = re.sub(r'\s+', '', text)
    if re.search(r'(?:每一?代|代代|所有儿子)[^。！？]{0,12}(?:弑父|杀死父亲)', text):
        warnings.append(f"{where} 复核代际报复的说法，分清伤害、夺权与杀父，核对反例是否说出口")
    if re.search(r'(?:古)?希腊人[^。！？]{0,6}(?:都|全|普遍|一律)[^。！？]{0,8}(?:轮回|转世)', text):
        warnings.append(f"{where} 复核轮回的说法，分清情节重演和灵魂转生，限定文本、时期与群体")


def philosophy_notes(ep, warnings):
    if 'philosophy' not in ep:
        return []
    p = ep['philosophy']
    fields(p, 'question ' + ' '.join(PHILOSOPHY), ep['id'] + '.philosophy')
    review_generalizations(ep['id'], p['reading'], warnings)
    return [f"- **哲学追问**　{p['question']}"] + [
        f"- **{label}**　{p[name]}" for name, label in PHILOSOPHY.items()]


def season(data, warnings):
    fields(data, "title audience question motif editorial", "season")
    ideas = many(data['hypotheses'], 'hypotheses')
    check(all(nonempty(t) for t in ideas), "hypotheses 需要文本")
    if len({t.strip() for t in ideas}) < 2:
        warnings.append("目前只有一种解释，检查能否提出有依据的替代解释或反例")
    seen = set()
    refs = keyed(data['sources'], 'title locator url', 'sources', seen)
    eps = keyed(data['episodes'], 'title question turn visual probe', 'episodes', seen)
    myth = 'mythology' in data
    if myth:
        check('civilization' not in data, "同一部请选择神话故事顺序或文明史编年")
        fields(data['mythology'], 'tradition arc', 'mythology')
        for k, source in refs.items():
            fields(source, 'region period kind', k)
    threads = {}
    coverage = defaultdict(dict)
    if 'civilization' in data:
        config = data['civilization']
        check(isinstance(config, dict), "civilization 需要对象")
        threads = text_map(config.get('threads'), "civilization.threads")
    minutes = 0
    last = None
    body = []
    for i, (key, ep) in enumerate(eps.items(), 1):
        if myth:
            fields(ep, 'strand lead boundary', key)
            check('start' not in ep and 'end' not in ep, f"{key} 神话按讲述顺序排列，材料年代写在来源中")
            dates = ep['strand']
        else:
            dates = span(ep)
            if 'period' in ep:
                fields(ep, 'period', key)
                dates = ep['period']
            check(ep['start'] <= ep['end'], f"{key} 起止倒置")
            if last:
                check(ep['start'] >= last['start'], f"{key} 开始时间逆序")
                following = 1 if last['end'] == -1 else last['end'] + 1
                if ep['start'] != following and not nonempty(ep.get('transition')):
                    warnings.append(f"{last['id']} 与 {key} 有空档或重叠，请在 transition 解释")
        if i < len(eps):
            fields(ep, 'bridge', key)
        last = ep
        total = number(ep['seconds'], key + ".seconds")
        minutes += total/60
        budget = ep['budget']
        check(isinstance(budget, dict) and budget and all(nonempty(k) for k in budget),
              f"{key} 需要视角与秒数")
        actual = sum(number(v, key + '.' + who) for who, v in budget.items())
        check(math.isclose(actual, total, abs_tol=0.01),
              f"{key} 预算共 {actual:g} 秒，目标 {total:g} 秒")
        source_ids = links(ep['refs'], refs, key + '.refs')
        if myth:
            check(ep['lead'] in source_ids, f"{key} 主讲材料未列入 refs")
        body.extend([f"## {key}　{ep['title']}　｜　{dates}", "",
                     f"**{ep['question']}**", "", ep['turn'], "",
                     *(inquiry_lines(ep, threads, coverage, warnings) if threads else []),
                     f"- **关键画面**　{ep['visual']}",
                     f"- **待查**　{ep['probe']}",
                     f"- **{'资料入口' if myth else '编年依据'}**　{'、'.join(source_ids)}",
                     f"- **视角分配（{duration(total)}）**　{mix(budget, total)}"])
        if myth:
            body.extend([f"- **主讲材料**　{ep['lead']}　{refs[ep['lead']]['title']}",
                         f"- **叙述边界**　{ep['boundary']}"])
            body.extend(philosophy_notes(ep, warnings))
        for name, label in [('transition', '时间处理'), ('bridge', '交接' if i < len(eps) else '回扣')]:
            if ep.get(name):
                body.append(f"- **{label}**　{ep[name]}")
        body.append("")
    intro = []
    sources = []
    if myth:
        config = data['mythology']
        intro = [f"**{config['tradition']}**　{config['arc']}", ""]
        if 'philosophy' in config:
            p = config['philosophy']
            fields(p, 'question tension return', 'mythology.philosophy')
            intro.extend([f"**全篇追问**　{p['question']}", "",
                          f"**两种解释的分歧**　{p['tension']}", "",
                          f"**收束动作**　{p['return']}", ""])
    for k, r in refs.items():
        detail = f"　{r['kind']} · {r['region']} · {r['period']}" if myth else ""
        sources.append(f"- {k}　[{r['title']}](<{r['url']}>)　{r['locator']}{detail}")
    return [f"# {data['title']}", "", f"{len(eps)} 集试排　·　共约 {minutes:g} 分钟　·　{data['audience']}",
            "", f"**{data['question']}**", "", data['motif'], "", data['editorial'], "",
            *intro, "## 待检验的解释", "", *("- " + v for v in ideas), "", *body,
            *thread_index(threads, coverage, warnings),
            "## 材料、地域与版本年代" if myth else "## 编年参考与查阅位置", "", *sources]


CONTEXTS = {'神话史诗', '文学图像', '遗址器物', '铭文档案', '历史文献', '现代研究'}
READINGS = {'传统叙事', '材料观察', '材料对读', '历史判断', '原理演示'}


def check_reading(shot, linked, refs, lead=None):
    """Check the declared use of sources, including indirect dependencies."""
    sid = shot['id']
    reading = shot.get('reading')
    check(reading in READINGS or (lead and reading in ('异文对读', '编导解读')),
          f"{sid} 需要有效的 reading")
    sources = [refs[k]['context']['kind'] for k in linked if refs[k]['type'] == 'source']
    check(sources, f"{sid} 缺少可追溯的来源")
    if reading == '传统叙事':
        narrative = {'神话史诗', '文学图像'}
        if lead:
            narrative.update({'采录传说', '历史文献'})
        check(narrative.intersection(sources), f"{sid} 缺少故事或图像出处")
    if reading == '历史判断':
        check(set(sources) - {'神话史诗', '文学图像', '采录传说'},
              f"{sid} 不能只凭传说或文学图像作历史判断")
    if reading == '材料对读':
        check(len(sources) >= 2, f"{sid} 对读至少需要两个不同来源编号")
    if lead:
        witnesses = {refs[k]['context']['witness'] for k in linked if refs[k]['type'] == 'source'}
        if reading == '传统叙事':
            check(len(witnesses) == 1, f"{sid} 不能将多个版本拼成同一段传统叙事")
            if lead not in witnesses:
                fields(shot, 'switch', sid)
        if reading == '异文对读':
            check(len(witnesses) >= 2, f"{sid} 异文对读须有不同版本")
            fields(shot, 'difference', sid)
    if lead or reading in ('传统叙事', '材料对读', '原理演示') or '神话史诗' in sources:
        fields(shot, 'label', sid)


def philosophy_report(meta, shots, refs, expanded, warnings):
    """Tie an editorial interpretation to a filmed action and a distinct challenge."""
    p = meta['philosophy']
    fields(p, 'question ' + ' '.join(PHILOSOPHY), 'history.philosophy')
    ids = links([p[k] for k in PHILOSOPHY], shots, 'history.philosophy')
    check(len(set(ids)) == len(ids), "行动、解读、反例与回扣要指向不同镜头")
    action, reading, counter, payoff = ids
    order = {k: i for i, k in enumerate(shots)}
    check(order[action] < order[reading] < order[payoff] and order[counter] < order[payoff],
          "先呈现行动再解读，反例与解读都要在回扣之前")
    check(shots[action]['reading'] in ('传统叙事', '材料观察'), f"{action} 行动需要传统叙事或材料观察")
    check(shots[reading]['reading'] == '编导解读', f"{reading} 需要标注编导解读")

    def sources(keys):
        return {k for key in keys for k in expanded[key] if refs[k]['type'] == 'source'}

    action_sources = sources(links(shots[action]['claim'], refs, action))
    interpretations = [k for k in links(shots[reading]['claim'], refs, reading)
                       if refs[k]['type'] == 'interpretation']
    check(action_sources & sources(interpretations), f"{reading} 解读的 basis 没有追到 {action} 行动依据")
    check(sources(links(shots[counter]['claim'], refs, counter)) - action_sources,
          f"{counter} 反例需补充另一条材料，可来自同一作品的不同段落")
    lines = ["## 哲学追问与口播落点", "", p['question'], ""]
    for name, label in PHILOSOPHY.items():
        sid = p[name]
        lines.append(f"- **{label} · {sid}**　{shots[sid]['line']}")
    for sid, s in shots.items():
        review_generalizations(sid, '。'.join(dict.fromkeys(
            s[k] for k in ('line', 'say', 'caption') if k in s)), warnings)
    return lines + [""]


def episode(plan, series, warnings):
    fields(plan, "topic audience question answer payoff", "plan")
    meta = plan["history"]
    fields(meta, 'episode scope placement', 'history')
    slug, scope = meta['episode'], meta['scope']
    check(scope in ('excerpt', 'full'), "scope 只能用 excerpt 或 full")
    target = number(meta["seconds"], 'history.seconds')
    myth = ('lead' in meta or meta.get('mode') == 'mythology' or
            (series is not None and 'mythology' in series))
    contextual = myth or meta.get('mode') == 'civilization' or (
        series is not None and 'civilization' in series)
    check('philosophy' not in meta or myth, "history.philosophy 需要神话模式")
    if myth:
        fields(meta, 'lead', 'history')
        check(meta.get('mode', 'mythology') == 'mythology' and
              (series is None or 'mythology' in series), "神话单集和季纲模式不一致")
    parent = None
    allowed_versions = None
    if series is not None:
        season(series, warnings)
        parent = next((e for e in series["episodes"] if e["id"] == slug), None)
        check(parent, f"季纲中没有 {slug}")
        if myth:
            check(meta['lead'] == parent['lead'], f"{slug} 主讲材料与季纲不一致")
            allowed_versions = set(links(parent['refs'], {s['id'] for s in series['sources']}, slug))
        if scope == 'full' and target != parent['seconds']:
            warnings.append(f"本集目标时长与季纲 {parent['seconds']} 秒不同")
        if scope == 'excerpt':
            check(target <= parent['seconds'], "节选超过全长预算")
    seen = set()
    refs = keyed(plan['evidence'], 'type claim source locator status limit', 'evidence', seen)
    kinds = {'source':'材料', 'calculation':'计算', 'example':'示例', 'interpretation':'解释'}
    states = {'checked':'已查阅', 'qualified':'有限定', 'pending':'待查'}
    for k, e in refs.items():
        check(e['type'] in kinds and e['status'] in states, f"{k} 类型或状态无效")
        if contextual and e['type'] == 'source':
            ctx = e.get('context')
            fields(ctx, 'kind made about', k + '.context')
            check(ctx['kind'] in CONTEXTS or (myth and ctx['kind'] == '采录传说'), f"{k} 材料类别无效")
            if myth:
                fields(ctx, 'region witness', k + '.context')
                if allowed_versions is not None:
                    check(ctx['witness'] in allowed_versions, f"{k} 版本未列入本集资料")
        if 'basis' in e or e['type'] in ('interpretation', 'calculation'):
            links(e.get('basis'), refs, k+'.basis')

    def trace(k, visiting, result):
        check(k not in visiting, f"证据循环依赖 {k}")
        if k in result:
            return
        result.add(k)
        if 'basis' in refs[k]:
            for dep in links(refs[k]['basis'], refs, k):
                trace(dep, visiting | {k}, result)

    expanded = {}
    for k in refs:
        expanded[k] = set()
        trace(k, set(), expanded[k])
    chapters = keyed(plan['chapters'], 'question result', 'chapters', seen)
    shot_index = {}
    used = defaultdict(list)
    direct = set()
    actual = defaultdict(float)
    count, body = 0, []
    for i, (cid, c) in enumerate(chapters.items(), 1):
        if i < len(chapters):
            fields(c, 'bridge', cid)
        body.extend([f"## {cid}　{c['question']}", ""])
        shots = keyed(c['shots'], 'line object before action after cue cut asset focus mode',
                      cid+'.shots', seen)
        shot_index.update(shots)
        if "title" in c:
            fields(c, "title", cid)
        for index, (sid, s) in enumerate(shots.items()):
            join = s.get("join_previous", False)
            check(type(join) is bool and not (join and index == 0),
                  f"{sid} join_previous 须为布尔值，且章首不能接续上一章")
            count += 1
            ids = links(s['claim'], refs, sid+'.claim')
            direct.update(ids)
            linked = set().union(*(expanded[k] for k in ids))
            for k in sorted(linked):
                check(refs[k]['status'] != 'pending', f"{sid} 依赖待查材料 {k}")
                used[k].append(sid)
            if contextual:
                check_reading(s, linked, refs, meta['lead'] if myth else None)
            if myth and s['reading'] == '编导解读':
                check(any(refs[k]['type'] == 'interpretation' and
                          any(refs[b]['type'] == 'source' for b in expanded[k]) for k in ids),
                      f"{sid} 编导解读须直接引用有来源依据的 interpretation")
            if 'philosophy' in meta and s['reading'] in ('传统叙事', '材料观察'):
                check(not any(refs[k]['type'] == 'interpretation' for k in linked),
                      f"{sid} 请把编导解读和{s['reading']}分镜")
            check(s['mode'] in ['实物','文献','示意','复原','推测','实拍'], f"{sid} mode 无效")
            if s['mode'] in ('示意','复原','推测') or any(refs[k]['type']=='example' for k in linked):
                fields(s, 'label', sid)
            for opt in ('caption','say','label','direction'):
                if opt in s:
                    fields(s, opt, sid)
            if s['cue'] not in s.get('say', s['line']):
                warnings.append(f"{sid} 在实际朗读稿中找不到触发词，请核对替读")
            sec = number(s['seconds_est'], sid+'.seconds_est')
            actual[s['focus']] += sec
            body.extend([f"### {sid}　{s['object']}　·　约 {duration(sec)}　·　{s['focus']}",
                         "", s['line'], "",
                         f"- **动作**　{s['before']} → {s['action']} → {s['after']}",
                         f"- **触发与转场**　“{s['cue']}”　{s['cut']}",
                         f"- **画面**　{s['mode']}　{s.get('label','')}　{'、'.join(ids)}",
                         f"- **素材**　{s['asset']}"])
            if contextual:
                body.append(f"- **材料用法**　{s['reading']}")
            if myth:
                for opt, label in [('switch', '转入别本'), ('difference', '分歧')]:
                    if opt in s:
                        fields(s, opt, sid)
                        body.append(f"- **{label}**　{s[opt]}")
            for opt, desc in [('direction','读法'), ('say','朗读'), ('caption','字幕')]:
                if s.get(opt):
                    body.append(f"- **{desc}**　{s[opt]}")
            body.append("")
        body.extend(["**这一段的答案**　" + c['result'], ""])
        if c.get('bridge'):
            body.extend(["**承接**　" + c['bridge'], ""])
    if myth and scope == 'full':
        check(any(refs[k]['type'] == 'source' and refs[k]['context']['witness'] == meta['lead']
                  for k in used), "整集没有用到主讲材料")
    philosophy = []
    if 'philosophy' in meta:
        philosophy = philosophy_report(meta, shot_index, refs, expanded, warnings)
    elif myth and parent and 'philosophy' in parent and scope == 'full':
        warnings.append(f"{slug} 季纲已有哲学追问，整集尚未标明行动、解读、反例和回扣的镜号")
    total = sum(actual.values())
    if not math.isclose(total, target, abs_tol=0.01):
        warnings.append(f"分镜估时 {total:g} 秒，距目标 {target:g} 秒相差 {total-target:+g} 秒")
    if parent:
        for who, sec in actual.items():
            if who not in parent['budget']:
                warnings.append(f"视角“{who}”未列入季纲预算")
            elif scope == 'excerpt' and sec > parent['budget'][who]:
                warnings.append(f"{who} 仅节选已超过季纲预算")
        if scope == 'full':
            for who, sec in parent['budget'].items():
                diff = actual.get(who, 0) - sec
                if abs(diff) > 0.01:
                    warnings.append(f"{who} 与季纲分配相差 {diff:+g} 秒")
    title = "节选" if scope == 'excerpt' else "整集"
    lines = [f"# {slug}　{plan['topic']}（{title}）", "",
             f"{count} 镜　·　估时 {duration(total)}　·　非实测音轨", "",
             meta['placement'], "", "**问题**　" + plan['question'], "",
             "**答案**　" + plan['answer'], "", mix(actual,total), "", *philosophy, *body,
             "## 结尾画面", "", plan['payoff'], "", "## 依据与镜头索引", ""]
    for k, e in refs.items():
        if not used[k]:
            warnings.append(f"{k} 未落到镜头")
        elif k not in direct:
            warnings.append(f"{k} 只被间接引用。原导演只读 claim，请复核 {'、'.join(used[k])} 的直接依据")
        lines.extend([f"### {k}　{kinds[e['type']]} · {states[e['status']]}　{'、'.join(used[k])}",
                      "", e['claim'], "", f"- **出处**　{source_text(e['source'])}",
                      f"- **定位**　{e['locator']}", f"- **限度**　{e['limit']}"])
        if contextual and e['type'] == 'source':
            ctx = e['context']
            lines.extend([f"- **{ctx['kind']} · 形成或制作**　{ctx['made']}",
                          f"- **所述或所见**　{ctx['about']}"])
            if myth:
                lines.append(f"- **版本与地域**　{ctx['witness']} · {ctx['region']}")
        if e.get('basis'):
            lines.append("- **据**　" + "、".join(links(e['basis'], refs, k)))
        lines.append("")
    return lines


def manuscript(plan):
    """Only display copy, in authorial paragraphs. Call after episode validation."""
    lines = ["# " + plan["topic"], ""]
    for chapter in plan["chapters"]:
        if chapter.get("title"):
            lines.extend(["## " + chapter["title"], ""])
        paragraphs = []
        for shot in chapter["shots"]:
            if shot.get("join_previous"):
                paragraphs[-1] += shot["line"]
            else:
                paragraphs.append(shot["line"])
        for paragraph in paragraphs:
            lines.extend([paragraph, ""])
    return lines


def pace(plan, rate):
    count = sum(len(re.findall(r"[\u3400-\u9fff]", s["line"]))
                for c in plan["chapters"] for s in c["shots"])
    note = f"正文 {count} 个汉字（不含章题、数字、外文和标点）"
    if rate is not None:
        number(rate, "--han-per-minute")
        seconds = round(60 * count / rate)
        gap = seconds - plan["history"]["seconds"]
        note += f" · 按同栏目每分钟 {rate:g} 字粗估 {duration(seconds)}，距目标 {gap:+g} 秒。非实测。"
    return note


def main():
    parser = argparse.ArgumentParser(description="历史系列编导 · 本地检查与审阅稿")
    sub = parser.add_subparsers(dest="mode", required=True)
    for name in ("season","episode"):
        p = sub.add_parser(name)
        p.add_argument("input", type=Path)
        p.add_argument("--report", type=Path, help="新建 Markdown，不覆盖已有文件")
        if name == "episode":
            p.add_argument("--season", type=Path)
            p.add_argument("--manuscript", type=Path, help="另存只含标题和正文的 Markdown")
            p.add_argument("--han-per-minute", type=float, help="前集正文汉字数除以成片分钟数")
    a = parser.parse_args()
    warnings = []
    data = read(a.input)
    if a.mode == "season":
        lines = season(data, warnings)
    else:
        lines = episode(data, read(a.season) if a.season else None, warnings)
        note = pace(data, a.han_per_minute)
        print(note)
        lines.insert(3, "\n" + note)
        if a.manuscript:
            check(not a.report or a.report.resolve() != a.manuscript.resolve(),
                  "正文和分镜须使用不同的输出路径")
            check(not a.report or not a.report.exists(), "分镜输出已存在")
            with a.manuscript.open("x", encoding="utf-8") as out:
                out.write("\n".join(manuscript(data)).rstrip() + "\n")
    if warnings:
        lines += ["", "## 待复核", "", *("- " + x for x in warnings)]
    if a.report:
        with a.report.open('x', encoding='utf-8') as out:
            out.write("\n".join(lines).rstrip() + "\n")
    print(lines[0], "\n" + lines[2])
    print(f"结构检查通过，提示 {len(warnings)} 项。史实、权属和视听另核。")
    for w in warnings:
        print("·", w)


if __name__ == '__main__':
    try:
        main()
    except (OSError, KeyError, TypeError, ValueError, OverflowError, RecursionError) as exc:
        sys.exit(f"检查失败 · {exc}")
