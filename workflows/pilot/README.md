# 《天子拔剑》两分钟样片工作流

这里保留片头使用的 Python 渲染、音频处理、分段编码与合成脚本。原版按 11 个讲述镜头分成 7 段旁白，画面 1920 × 1080，30 fps，共 120 秒。时间轴和字幕以实际录音为准。

## 先跑一段无素材演示

进入 `workflows/pilot` 目录。开发时使用 Linux、Python 3.12、FFmpeg 6.1（含 libx264），以及 Noto CJK 和文鼎楷体。其他系统请在 [fx.py](fx.py) 的 `font` 中调整字体路径和字体集合索引。

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 demo.py
```

输出 `exports/demo.mp4`，含 8 秒宫门沙盘与 8.5 秒地图，无声，1280 × 720。演示不需要 MiMo 或单集工程。沙盘棋子只表示两队的动作关系，地形和虚线仅示南渡方向，不能作为精确兵力、古河道和行军路线的依据。

## 整段重建

完整样片需要自备有权使用的素材。所有命令都在本目录的本地副本运行。建议按版本分开工作目录，保留上一版。

| 输入 | 用途 |
| --- | --- |
| `gate.png`、`emperor.png`、`troops.png`、`general.png` | 宫门、持剑者、守军、主将 |
| `edict.png`、`bow.png`、`court.png` | 写诏、少年还礼、两姓共治 |
| `river.png`、`steppe.png` | 江南渡口、北方迁徙 |
| `voice/01.wav` 至 `voice/07.wav` | 24 kHz 单声道、16 位 PCM 干声 |
| `score.wav` 与 `foley.wav` | 48 kHz 双声道、16 位 PCM。配乐 120 秒，音效至少 26 秒 |
| `channel/episodes/pilot/` | 本地样片工程，含导演源计划、编译结果和实测时码 |

已有原样片工程时，把素材和 `channel` 目录放在这里。若已有匹配的 `mix.wav`、`timing.json` 和 `build/subtitles.srt`，可直接走第 4 步。其他片子需要替换脚本中的镜头、文件名和时间点。

### 1. 从原单集抽取引子

把 `D` 设为 [science-video-director](https://github.com/SaraiNoQ/science-video-director/tree/acd73252d348da6033bf5abc4f85131aedb48d74) 的 `scripts/director.py` 绝对路径，`E01` 指向本机原单集目录，内有 `plan.json` 和 `style.json`。

```bash
E="$PWD/channel/episodes/pilot"
python3 prepare.py "$E01" "$D"
```

[prepare.py](prepare.py) 取第一段 S001–S011，保留直接和间接证据，在样片里为难读人名指定朗读文本，原字保留在字幕。仅执行本地初始化和编译，不会请求云端。已有同名工程时跳过抽取，执行 `python3 "$D" route "$E"` 与 `python3 "$D" build "$E"`。

### 2. 配音、字幕和混音

复用已有录音，或在获得云端配音授权后按[原导演声音说明](https://github.com/SaraiNoQ/science-video-director/blob/acd73252d348da6033bf5abc4f85131aedb48d74/references/speech.md)使用 MiMo 茉莉试读。私有配置使用 `MIMO_API_KEY` 环境变量或本机隐藏输入，不把值放进脚本、命令或提交。原样片分组为 S001–002、S003–004、S005、S006–007、S008–009、S010、S011。

- 优先交第一版时先听易错词、句子接缝与片尾，确认有无漏句、错读和截断。没有实音就先看画面，保留待配音标记。
- [offsets.json](offsets.json) 只对应原版七段干声。每行是镜号数字、段内起秒、止秒、该句占用的字幕字符数（含标点），最后可附动作触发秒。文字从本地 `build/captions.json` 顺序取出。更换录音需按新音轨重新定位，字数只能切分字幕，不能用来推断发音时间。
- [voiceedit.py](voiceedit.py) 按已标记的意群调整间隔，写入 `voice.wav` 和 `timing.json`。已有完整干声和时码时跳过它。改动声音后核对结果，再运行 `sync`。原版 [mix.py](mix.py) 根据旁白压低配乐，并安排门响、剑鸣、脚步、纸张与水声。换音效需同时调整取样位置。

```bash
python3 analyze.py
python3 voiceedit.py
python3 "$D" sync "$E" "$E/timing.json" --audio "$E/voice.wav"
python3 mix.py
```

### 3. 看关键帧

[film.py](film.py) 用同一时间轴串联各景，调用 [tableau.py](tableau.py) 的队形运动、[scroll.py](scroll.py) 的门扇和地图、[fx.py](fx.py) 的题字、前景和转场。先看队伍散开、少年答拜、地图与片名。

```bash
python3 film.py test 19 23 25.8 62 72 118
```

### 4. 渲染与检查

```bash
python3 film.py
bash finish.sh
python3 "$D" inspect "exports/与谁共天下 - 天子拔剑 - 两分钟样片.mp4" --episode "$E" --out qa
```

共 24 段，每段 5 秒。默认跳过已有 `.ok` 的片段。改了一处镜头后，按零起始编号重算，如 `python3 film.py 3 4 5`。改了全局字幕或时间轴就重算全部片段，再执行合成。`finish.sh` 会更新本地同名导出，画面已含中文字幕，另存一份 SRT。

最后实际看听导出文件，分开记录完整解码和抽看片段。发布前核对图层时间、方向、复原标识、配音与来源。
