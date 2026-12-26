# 工程格式与制作衔接

## 项目文件

频道 C 是可写的项目目录，H 是本技能目录，D 是用户的 `science-video-director/scripts/director.py` 绝对路径，E 是 C 下的 `episodes/集号`。各路径独立。系列编号可能重复时，在集号前加季名。下列是建议组织，已有工程沿用原布局。

```text
C/
  series/季名/season.json        季纲、时段与视角预算
  series/季名/events.csv         同期表，按需要使用
  series/季名/continuity.md      别名、图例、沿用信息和未决问题
  episodes/集号/
    research/                   来源目录、查阅范围、反证及待查项
    plan.json                   口播、字幕显示、画面、证据和历史扩展
    style.json  lexicon.json    导演工程的单集设置
    assets/  production.md      可用素材与制作、核查记录
    build/                      原导演生成的派生文件
```

仅做策划时不必建空目录。使用原导演的 `init` 前，在季目录存研究材料，不要预建相同 E。既有导演工程先读 `plan.json`、`style.json`、`lexicon.json`、`prior.json`、`dispatch.json`。新建修订副本后再改。衔接见[单集格式](https://github.com/SaraiNoQ/science-video-director/blob/master/references/format.md)。若本地版本不同，先读其入口与相应格式，按实际版本适配。

## 整季检查

使用[神话系列编导](mythology.md)时，一部一份季纲，按讲述顺序替代下文的年份规则。单集仍用同一份 plan.json。

可选的[哲学追问](philosophy.md)在季纲记录想法，在单集用 `history.philosophy` 指向已有镜号。报告列出相应台词，通读稿保留原有段落。两层可分别启用。

使用[文明史编导](civilization.md)时，在以下基础格式上增加跨集线索和材料年代。原有季纲和单集可以继续沿用基础格式。

用 [season.json 示例](example/season.json) 的结构。Python 3.9+，仅标准库。H 指向含 `SKILL.md` 的本技能目录。指令里的项目与集号按需替换。下方命令直接用随附样例检查，无需原导演。

```bash
python3 "$H/scripts/history.py" season "$H/references/example/season.json"
python3 "$H/scripts/history.py" episode "$H/references/example/plan.json" --season "$H/references/example/season.json"
```

- `title audience question motif editorial` 为非空文本。`hypotheses` 是候选解释文本数组。`sources` 每项为 `id title url locator`。可用稳定链接、相对文件路径和书目定位，注明实际查阅层级。没有可核来源时先交待查季纲，不编造引用来过检查。
- `episodes` 每项给 `id start end title question turn visual probe seconds budget refs`。`turn` 写转折与选择，`probe` 写待查或反证，`refs` 指向本集背景来源编号。非末集写 `bridge`。`budget` 为视角到秒数的字典，合计等于 `seconds`。
- 年份为首尾均含的公历编排窗，前 1 年写 -1，之后是 1，无 0 年。原纪年、转换依据、不确定区间保留在事件表。刻意同年交接、平行或跳年在后一集加 `transition`，主时间线按起年排列。跨历法、相对年代或史前宽区间不能可靠归到单年时直接交文字表。
- 若需 Markdown，在命令末加 `--report 新路径.md`。只新建文件，父目录须存在。检查失败退出非零，时间空档、估时偏差等提示需人工判断。脚本不证明真伪，也不请求网络或运行其他程序。

## 单集联写

以 [plan.json 节选](example/plan.json) 为例。原导演字段按下表填写。为做历史核查，可在同一份文件保留右栏扩展。若只接手原始计划，不必重写整份，先用原导演检查，根据真实材料补扩展后再做历史检查。

| 层级 | 原导演字段 | 历史检查所用扩展 |
|---|---|---|
| 顶层 | `topic audience question answer payoff evidence chapters` | `history` 含 `episode` 集号、`scope`（`excerpt` 节选或 `full` 整集）、`seconds` 本次目标秒数、`placement` 段落位置和范围 |
| `evidence[]` | `id type claim source locator`。`type` 取 `source calculation example interpretation` 之一 | `status` 为 `checked` 已查阅、`qualified` 有限定、`pending` 待查。`limit` 说明适用范围。解释和计算写 `basis` 指向依据编号，教学例可列依据 |
| `chapters[]` | `id question result shots`，非末段另写 `bridge` | 可选 title 是送审章题。question 留给编导 |
| `shots[]` | `id claim line object before action after cue cut`。按需给 `say caption direction join_previous` | `focus` 取季纲中的一个视角，`seconds_est` 为本镜估计秒数，含本镜留白。`asset` 写来源与可用范围。`mode` 为文献、实物、实拍、示意、推测或复原，后三种与教学例另写 `label` 屏幕提示 |

同一文件所有 ID 唯一，仅用字母、数字、汉字、点、横线或下划线。镜头 `claim` 是一项或多项证据 ID，证据的 `claim` 才是陈述。不可让成片镜头依赖 `pending`，间接引用也算。有争议的内容核实“谁持什么说法”，在旁白与画面都保留限定。`history.py` 会查引用链和视角时长，无法判断标注是否真正出现在成片中。

原导演的证据检查只读取镜头的 `claim`。若某条原始材料直接支持台词或画面，把它与解释编号一起列在该镜头中。例如信件收悉日与行军日期不明的判断分别编号，镜头写 `"claim": ["D1", "I1"]`。仅作研究背景的资料留在研究档案里。季纲只有一种解释或全部重复时会提示补查反例，不能为消除提示虚构争议。

## 分开交付正文与依据

同一段里的第二镜起可写 `"join_previous": true`，按原文直接接在上一镜后，保留必要的空格。章首另起。用 `--manuscript 新文件.md` 只导出片名、可选章题和 line，配合 `--report 另一文件.md` 导出制作表与史料。两份均不覆盖旧稿。转为可批注文档后，按段检查与通读稿一致，别把章题加入录音。

中文片可加 `--han-per-minute 200`，数值换成上次正文汉字数除以成片分钟数。它已含常规留白，不再另加片头。脚本另列正文估算，便于发现镜头预算正好凑足但稿量不足。数字、外文、长引语、不同片头会造成误差。篇幅按 [口播规范](narration.md) 调整。

## 交给原导演

查宿主可用技能、用户给定路径、项目的 `.agents/skills` 或已安装的技能目录。需要时通过用户指定的 [GitHub 仓库](https://github.com/SaraiNoQ/science-video-director) 核对版本。在可用且获准的环境读取该技能入口、调度和本阶段规范。它不随本包分发。未就绪时照上述结构交接，不声称执行过原导演或已制作媒体。

```bash
# 仅新集执行，例中的 E07 应和季纲及 history.episode 一致
python3 "$D" init "$C" E07 --topic "迁都以后，能回故乡安葬吗" --scope script
E="$C/episodes/E07"
# 在此填写 E 下的 plan.json，调整 style.json 与 lexicon.json
# 既有集跳过 init，在需要时用 python3 "$D" route "$E"
python3 "$H/scripts/history.py" episode "$E/plan.json" --season "$C/series/季名/season.json" --report "$E/分镜-v1.md" --manuscript "$E/审阅稿-v1.md"
python3 "$D" build "$E"
```

`history.scope` 的 full 表示写整集，导演的 `--scope script` 表示本轮只审文字，两者可同时使用。旧版导演没有范围参数时，省去该参数并手动停在送审。用户确认开做后，新版用 `python3 "$D" route "$E" --scope full` 接续。没有整季时去掉 `--season`。阅读章界的末句、承接理由与下段首句，核对 `build/storyboard.md`、`narration.md`、`listen.json` 和 `captions.json`。原导演的分镜表不显示所有历史字段，制作时保留源计划与历史审阅稿，把 `label` 落到实际画面。只改源文件，修改或补录后重新编译并复查受影响的时码。

1. 做画面时按原导演选择主渲染器和时间轴。先验证一个有证据反转、难读专名和跨镜转场的片段。按镜号保存地图层、图形、动效、素材出处与修改记录。整片任务继续制作完整轨道。
2. 需要实际旁白时先读原导演 [声音规范](https://github.com/SaraiNoQ/science-video-director/blob/master/references/speech.md)。沿用用户指定和已有设置。该版本新项目默认为 MiMo `mimo-v2.5-tts` 茉莉，路由名 `mimo-v2-5-tts`。仅在需要且获准云端合成时检查 `MIMO_TTS_API_KEY` 或旧版 `MIMO_API_KEY` 是否可用，不打印值、不把密钥写进工程。未配置时请用户用安全方式配置，继续独立工作，不自动换服务。仅策划、写稿或沿用录音不需要密钥。
3. `line` 是自然口播，`say` 只改实际读法，`caption` 只改显示，`direction` 另写。纪年、译名和多音字按词组维护读音。例如 `"还北": {"reading":"huan2 bei3"}` 用于本语境的听审，不保证引擎采纳。沿用已定声音和合格原声，按完整意群只补录变更段。批查缺段、长静音和时长异常，抽听疑点、新接缝前后完整句与末句。明显漏读、截断、错义、错位才局部修复并复查。清晰同步后停止调音，优先把画面做完。
4. 实音对齐后，以真实音轨、带当前 `revision` 的 `timing.json` 运行 `python3 "$D" sync "$E" "$E/timing.json" --audio "$E/voice.wav"`。按实测时码排动作和字幕，不能用 `seconds_est` 冒充实测。无声模式按原导演的实际无声时间轴处理。
5. 按原导演审片规范检查真实导出、独立字幕、音量与音画接缝，安排可用的独立复核。另看画面是否把推测画成事实、字幕是否漏掉否定和条件、分集比例是否偏离主旨。记录实际覆盖与具体漏项。交付母版、字幕、可编辑工程、分段来源和未决项。未制作、未看听的环节如实标注。
