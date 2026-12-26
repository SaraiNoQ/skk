# 历史与神话系列编导工作流

用于中文历史纪录片和神话系列的编导 Skill 与样片制作脚本。可以围绕人物和政治选择讲通史，也可以从遗址、神话、文字和技术进入文明史。选择本次需要的入口。

| 想做什么 | 入口 | 需要什么 |
| --- | --- | --- |
| 策划一季、检索史料、写稿和编排分镜 | [history-series-director](skills/history-series-director/SKILL.md) | Codex。离线检查用 Python 3.9+ 标准库 |
| 把神谱、英雄史诗、地方传说拍成独立系列 | [神话系列编导](skills/history-series-director/references/mythology.md) | 故事顺序、版本分歧、采录地域、石榴籽五镜示例 |
| 用神话追问命运、报复与人的选择 | [从行动写出哲学追问](skills/history-series-director/references/philosophy.md) | 15 分钟试排、《神谱》七镜节选、反例与回扣检查 |
| 策划文明史、比较神话与考古、复演古代技术 | [文明史编导](skills/history-series-director/references/civilization.md) | 跨集线索、证据年代、40 分钟试排和爱琴海示例 |
| 把政治、族群、南北格局写进同一条时间线 | [本季三线编导约定](workflows/three-threads.md) | 每集的主角、引子、普通人的选择与跨集呼应 |
| 做地图、动态沙盘，接入旁白、混音和成片 | [《天子拔剑》样片工作流](workflows/pilot/README.md) | 本地 Python、FFmpeg。演示模式不需要密钥与私有素材 |

## 在 Codex 中使用

从仓库根目录把整个技能目录复制到项目的 `.agents/skills/`，或放入个人技能目录。下面的命令在已有同名目录时会跳过复制。完整样片工作流留在仓库中单独使用。

```bash
git clone https://github.com/SaraiNoQ/skk.git
cd skk
dest="${CODEX_HOME:-$HOME/.codex}/skills"
mkdir -p "$dest"
if [ ! -e "$dest/history-series-director" ]; then
  cp -R skills/history-series-director "$dest/"
fi
```

在新会话中可以这样开始。

> 用 $history-series-director 参考 workflows/three-threads.md，为魏晋南北朝设计一季纪录片。每集从一个有出处的动作开场，挑几位主角，让他们的选择和普通人的生活发生联系。先给分集大纲，再试写最关键的一段。

> 用 $history-series-director 策划一集涉及多个西欧政权的围城史。按同一条时间线核对承诺、筹款、出发与抵达。按各方怎样改变局势分配时长，给出地图动作、来源和未确定的细节。

> 用 $history-series-director 为一个独立的古希腊系列做季纲。每集约 40 分钟，用发现、文字和身份贯穿各时代。试排一段克诺索斯迷宫，把故事、陶瓶年代和现代修复分别标出。先只交文字。

> 用 $history-series-director 给一套独立的神话系列分部。每部有自己的结局，先选主讲文本，再找一处改变人物选择的异文。试写冥后离开地下的一段，分别交口播和带出处的分镜。

> 用 $history-series-director 把一个神话故事试排成 15 分钟。让人物先做决定，追问谁为这个决定付出了代价。用一个会让观众改判的反例收窄结论，再回到开场的物件。把原典、编导解读和可核查的历史判断分开。

## 用已有示例检查安装

```bash
H=skills/history-series-director
S="$H/references/example/season.json"
P="$H/references/example/plan.json"
python3 "$H/scripts/history.py" season "$S"
python3 "$H/scripts/history.py" episode "$P" --season "$S"
# 爱琴海双集与五镜节选，可独立运行
A="$H/references/aegean"
python3 "$H/scripts/history.py" season "$A/season.json"
python3 "$H/scripts/history.py" episode "$A/plan.json" --season "$A/season.json"
# 神话双集与异文节选，不需要公历年份
M="$H/references/myth"
python3 "$H/scripts/history.py" season "$M/season.json"
python3 "$H/scripts/history.py" episode "$M/plan.json" --season "$M/season.json"
# 十五分钟季纲与七镜节选，检查行动、解读、反例和回扣
F="$H/references/philosophy"
python3 "$H/scripts/history.py" season "$F/season.json"
python3 "$H/scripts/history.py" episode "$F/plan.json" --season "$F/season.json"
```

单集可用 `--manuscript 通读稿.md --report 分镜史料.md` 同时交付两份文件。可选 `--han-per-minute 200` 用同栏目实测节奏估算中文稿量。详见[口播与改稿](skills/history-series-director/references/narration.md)。

在命令末尾加 `--report 审阅稿.md` 可新建可读稿。检查涵盖时间范围、视角预算、证据引用和示意标识。史实与素材权限仍要逐项核实。

Skill 自带的[十集初排](skills/history-series-director/references/example/season.json)和[北魏归葬段落](skills/history-series-director/references/example/episode.md)用于演示数据格式。《与谁共天下》后续采用[三线叙事](workflows/three-threads.md)，编写新集时以本季约定为准。

## 从口播稿接到成片

制作环节使用独立维护的 [science-video-director](https://github.com/SaraiNoQ/science-video-director)。单集的 `plan.json`、`style.json` 和 `lexicon.json` 是双方交接文件。先阅读[工程格式与制作衔接](skills/history-series-director/references/production.md)，再按[样片说明](workflows/pilot/README.md)操作。

仓库只发布技能、示例和制作代码。整集原稿、插画、配音、配乐、视频、密钥与本机环境均保留在本地。
