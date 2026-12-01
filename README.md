# nova-eval：中文整句输入评测集

5736 个中文句子，来自 23 个领域（新闻、法律、医疗、小说、网页、对话、评论、技术、字幕等），每句附自然码双拼和全拼输入码，以及同一篇文章里这句之前的文字（上文）。用来测输入法「打完一整句拼音，首选是不是正确的整句」。

这是 Nova 输入法自己用的评测集。公开出来，是为了让别人能复现 Nova 的数字，也能用同一套句子测别的输入法。

## 测什么

- **整句全对**：输入法给出的整句和标准句（归一化后）完全相同的比例。主指标。
- **字正确率**：1 − 所有句子的编辑距离之和 ÷ 所有标准句的字数之和。
- **分领域**：上面两项按 23 个领域分别统计。

打分前做归一化：「其它」换成「其他」，她、它换成他，地、得换成的。这几个字单凭拼音分不出来，互换不算错。加 `--strict` 可以关掉归一化。

## 数据

全部数据在 `data/nova-eval.tsv`：UTF-8，TAB 分隔，第一行是表头，之后每行一句，共 5736 行。字段里没有 TAB 和换行，不用引号转义。

| 列 | 说明 | 例子 |
|---|---|---|
| `id` | 1 到 5736，等于数据行号 | `3` |
| `split` | `eval0`–`eval3`，四个分片，每片都覆盖全部 23 个领域。整体评测时不用管它，可用来分几个进程并行跑 | `eval0` |
| `domain` | 领域标签，见 [SOURCES.md](SOURCES.md) | `ime-cscd` |
| `sentence` | 标准句，纯汉字，至少 5 个字 | `碧水源却与这些二级代理直接签订代理合同` |
| `zrm` | 自然码双拼，每字两键，连写 | `biuvyrqtyu...` |
| `pinyin` | 全拼，音节之间用一个空格隔开；ü 写成 v（`lv`、`nve`） | `bi shui yuan que yu ...` |
| `context` | 上文：同一篇文档里这句之前最多 120 个字符的原文，包括标点；原文的换行和 TAB 换成了空格。954 句没有上文，此列为空 | `原本为市一级代理商，在发展自身二级代理后，` |

用 Python 读：

```python
import csv
rows = list(csv.DictReader(open("data/nova-eval.tsv", encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE))
```

### 句子怎么来的

1. 从各个公开数据集里读出文档，按 `，,。“”：:！!？?；;` 和英文句点切句；含 `、《》` 的片段丢掉；只留全是汉字、长度不少于 5 的片段。
2. 句中有 Nova 词典单字表以外的字，丢掉；和 Nova 训练、调参用过的句子重复的，丢掉。
3. 每个来源均匀抽样 250 句（`csc-lemon-gam` 只抽到 236 句）。
4. 原始版本有 26 个领域、6486 句。其中 `chat-naturalconv`、`news-lcsts`、`tech-juejin` 三个来源的条款不允许再分发或演绎，公开版删掉了这 750 句，其余句子顺序不变，id 重新编号。
5. 读音由 pypinyin 0.55.0 的 `lazy_pinyin` 标注，`zrm` 和 `pinyin` 两列都来自同一份读音。`tools/readings.py` 可以重新推导并核对这两列：

   ```sh
   uv run --with pypinyin==0.55.0 python tools/readings.py --check data/nova-eval.tsv
   ```

句子没有参与 Nova 模型的训练。各来源的出处和许可见 [SOURCES.md](SOURCES.md)。

## 给任意输入法打分

不管用什么输入法、用什么办法打字，只要交出一个输出文件就能打分。输出文件是 UTF-8 文本，两种写法任选：

1. **逐行**：每行一句，共 5736 行，顺序和 `data/nova-eval.tsv` 相同。
2. **带 id**：每行 `id<TAB>上屏文字`，顺序不限。缺的 id 按空输出计分，结果里会报出缺了几句。只测一部分句子时用这种写法。

所有行都以「数字 + TAB」开头时按带 id 读，否则按逐行读。输出里的空白字符会先删掉。

```sh
# 不用安装，只要 Python 3.8+
python3 -m nova_eval.score my_ime.txt            # 在仓库根目录下运行
python3 -m nova_eval.score --strict my_ime.txt   # 不做归一化
python3 -m nova_eval.score --json my_ime.txt     # 输出 JSON

# 或者安装成命令（数据文件会一起装进去）
uvx --from . nova-eval-score my_ime.txt
pip install . && nova-eval-score my_ime.txt
```

输出示例：

```
句数 5736
整句全对 4760/5736 = 82.98%
字正确率 97.14%（编辑距离和 1750 / 字数 61258）

领域                      句数      整句全对      字正确率
ime-cscd                 250       81.6%      97.43%
...
```

建议的测法：逐个按键输入整句的编码，打完最后一键后，取首选（或按空格上屏的文字）作为这句的结果，中间不手动选词。每句开始前清空输入状态。用 `context` 时，要说明上文是怎么交给输入法的。

## 用 Rime 回放

`replay/rime_replay.c` 直接调用 librime，把 `zrm` 或 `pinyin` 列逐键送进去，输出带 id 的结果文件。适用于 Nova 和其他基于 Rime 的方案（雾凇、万象、朙月拼音、小鹤或自然码双拼方案等）。

### 编译

需要 librime 的头文件（`rime_api.h`）和库。

```sh
# macOS（Homebrew）
brew install librime
./replay/build.sh

# Debian / Ubuntu
sudo apt install librime-dev
./replay/build.sh

# 用自己编译的 librime（例如 Nova 自带的那份）
RIME_INCLUDE=/path/to/librime/src RIME_LIB=/path/to/librime.1.dylib ./replay/build.sh
```

`build.sh` 优先用 `RIME_INCLUDE`/`RIME_LIB`，没设置时用 `pkg-config rime`。在 macOS 上用 Nova 自带的 librime 测过；Linux 的写法按 librime 的标准安装方式给出，没有实测；Windows 没有测过。

### 运行

先准备一个 Rime 用户目录：里面有要测的方案，并且已经部署过（`build/` 下有编译好的方案和词典）。最好用一份副本，关掉用户词库，免得回放过程改变词频、前后句互相影响。

```sh
# 自然码双拼，不带上文。--schema 填方案 ID
./replay/rime_replay --schema double_pinyin <用户目录> data/nova-eval.tsv > out.tsv 2> replay.log

# 全拼；--sep auto 在 a/o/e 开头的音节前加 '（xi'an），默认直接连写
./replay/rime_replay --schema rime_ice --keys pinyin --sep auto <用户目录> data/nova-eval.tsv > out.tsv

# Nova：带上文，等 5 秒让模型加载
./replay/rime_replay --schema nova --context-prop nova_lm_history --wait 5 <Nova 用户目录> data/nova-eval.tsv > out.tsv

python3 -m nova_eval.score out.tsv
```

| 选项 | 作用 |
|---|---|
| `--schema ID` | 方案 ID，默认 `nova` |
| `--shared DIR` | 共享数据目录，默认和用户目录相同 |
| `--log DIR` | librime 日志目录；不给时日志写到 stderr |
| `--keys zrm\|pinyin` | 用哪一列做输入码，默认 `zrm` |
| `--sep none\|auto` | 只对全拼有效，见上 |
| `--option NAME=0\|1` | 每句开始时打开或关闭方案开关，可重复。例如 Nova 用全拼时加 `--option quanpin=1` |
| `--context-prop NAME` | 每句开始前用 `set_property(NAME, 上文)` 把 `context` 列交给方案 |
| `--final menu\|commit` | `menu`（默认）：取最后一键后候选菜单的第一项；`commit`：调用 `commit_composition`，取上屏文字 |
| `--wait N` | 第一个会话建好后等 N 秒 |
| `--limit N` | 只跑前 N 句，试跑用 |

限制：

- 每句新建一个会话，句与句之间不共享状态。
- 上文只能通过 `set_property` 传入，目前只有 Nova 读这个属性（`nova_lm_history`）。万象的 `contextual_suggestions` 用的是上一次上屏的文字，这个工具没有模拟；其他 Rime 方案的结果都是「不带上文」。
- `menu` 只看当前段的首选。如果方案在中途把输入切成了几段（例如已确认了一部分），首选只是最后一段，这时用 `--final commit`。下面的参考结果用的是 `menu`。
- `zrm` 列只适用于自然码键位的双拼方案。测别的双拼时，先从 `pinyin` 列转出编码，写进一份同样表头的 TSV，把编码放在 `zrm` 列，再交给工具。工具按表头找列。
- 一句一句串行跑。Nova 每句约 0.3 秒，5736 句单进程要半小时左右。可以按 `split` 列把数据拆成几个文件、各用一份用户目录副本并行跑，结果拼起来再打分。

## 注意事项

- **读音有错。** 标准读音由 pypinyin 自动标注，多音字会标错（例如把「行」「得」「了」标成句中不该有的读音）。按错误读音打字，正确的句子本来就打不出来，所以没有输入法能拿到 100%。这些数字适合比较不同输入法或不同配置，不要当作绝对正确率。
- **比较要同条件。** 双拼和全拼、带不带上文、逐键输入还是整串输入、用首选还是上屏文字，都会影响结果。公布数字时请写清楚。
- **上文的含义。** `context` 是原文里这句之前的文字，相当于用户在同一篇文章里已经打出来的内容。它可能从半句话开始，也可能跨过段落。它不是对话历史，也不保证完整。带上文和不带上文的结果要分开报告。
- **句子很短。** 平均每句约 10.7 个字，没有标点、数字和英文。测的是整句转换，不是长文输入体验。
- `据羊城晚报` 出现了两次（来源不同），没有去重。

## 参考结果

以下数字由本仓库的评分器在 5736 句上算出，输入都是自然码双拼逐键回放，取最后一键后的首选。「带上文」指用 `--context-prop nova_lm_history` 把 `context` 列交给 Nova。万象的 `contextual_suggestions` 用的是上一次上屏的文字，不读 `context` 列。

| 配置 | 整句全对（归一化） | 整句全对（严格） | 字正确率（归一化） |
|---|---|---|---|
| Nova，带上文（11-21 构建，不带 `.gram`） | 83.0% | 79.6% | 97.14% |
| Nova，带上文（11-21 构建，加万象 `.gram`） | 83.0% | 80.0% | 97.16% |
| Nova，带上文（11-16 构建） | 81.0% | 78.2% | 96.81% |
| Nova，不带上文（11-16 构建） | 72.0% | 69.5% | 94.67% |
| Nova 关掉 GPT-2（11-16 构建） | 55.9% | 53.8% | 89.60% |
| 万象拼音 pro 18.1.8，自然码，带语法模型，默认设置 | 59.5% | 57.4% | 91.21% |
| 万象拼音，同上，打开 `contextual_suggestions` | 58.6% | 56.4% | 90.99% |

- 归一化：她、它算作他，地、得算作的，「其它」算作「其他」。严格：逐字比较。
- 不带上文和关掉 GPT-2 两组只有 11-16 构建的存档结果，要和同一构建带上文的 81.0% 比，不要和 11-21 构建比。
- 在 11-21 构建上，加不加万象的 `.gram`（420 MB）归一化后几乎没有差别（相差 1 句），严格口径下多对 0.4 个百分点。
- 关掉 GPT-2 后 Nova 不如万象默认设置，Nova 的领先主要来自 GPT-2 模型。

分领域整句全对率（归一化）：

| 领域 | Nova 带上文 11-21 | Nova 带上文 11-16 | Nova 不带上文 11-16 | Nova 关 GPT-2 11-16 | 万象默认 |
|---|---|---|---|---|---|
| `ime-cscd` | 81.6% | 77.6% | 70.4% | 54.4% | 60.4% |
| `csc-lemon-car` | 88.4% | 84.8% | 77.2% | 62.0% | 67.2% |
| `csc-lemon-cot` | 78.4% | 74.0% | 54.4% | 40.4% | 43.6% |
| `csc-lemon-enc` | 68.8% | 68.8% | 57.2% | 43.2% | 45.6% |
| `csc-lemon-gam` | 66.5% | 62.7% | 50.8% | 36.0% | 40.7% |
| `csc-lemon-mec` | 86.0% | 83.2% | 74.4% | 58.4% | 60.8% |
| `csc-lemon-new` | 82.0% | 81.2% | 78.0% | 56.8% | 60.4% |
| `csc-lemon-nov` | 72.4% | 66.4% | 53.6% | 41.2% | 43.2% |
| `chat-lccc` | 86.4% | 84.4% | 83.2% | 65.2% | 66.8% |
| `chat-kdconv` | 88.8% | 88.4% | 88.0% | 69.6% | 74.4% |
| `subtitle` | 83.6% | 84.4% | 79.6% | 66.0% | 68.4% |
| `tech-csdn` | 88.8% | 87.6% | 80.0% | 68.4% | 70.4% |
| `tech-segmentfault` | 91.6% | 90.0% | 82.8% | 69.2% | 71.6% |
| `academic-csl` | 88.4% | 86.4% | 74.0% | 57.6% | 62.8% |
| `review-shopping` | 90.0% | 88.8% | 83.6% | 71.6% | 75.2% |
| `review-waimai` | 92.0% | 90.8% | 87.6% | 70.4% | 74.0% |
| `weibo` | 78.8% | 78.4% | 72.8% | 56.0% | 59.6% |
| `news-thucnews` | 79.2% | 76.4% | 69.2% | 43.2% | 45.6% |
| `medical-cmedqa` | 90.4% | 88.4% | 82.4% | 66.8% | 70.8% |
| `legal-cail` | 84.4% | 85.2% | 68.4% | 43.2% | 50.0% |
| `novel-webnovel` | 73.6% | 69.2% | 53.2% | 38.8% | 41.6% |
| `web-cwt2` | 89.2% | 86.8% | 74.8% | 60.8% | 65.2% |
| `web-fineweb` | 78.4% | 78.0% | 60.0% | 46.0% | 50.0% |

每个领域 250 句（`csc-lemon-gam` 236 句），单个领域的 95% 置信区间约为 ±5 个百分点，看大趋势即可。

## 交流群

QQ 群「星语输入法交流群1」，群号 **1130358110**。用法交流、方案和插件分享都可以在群里聊；bug 和功能建议请提到 issues，方便跟进。

<img src="https://raw.githubusercontent.com/nova-ime/.github/main/profile/qq-group.png" width="220" alt="星语输入法交流群1 二维码，群号 1130358110">

## 许可

- 代码（`nova_eval/`、`replay/`、`tools/`）：MIT，见 [LICENSE](LICENSE)。
- 数据：句子和上文摘自第三方数据集，本仓库不对数据另授许可。各来源的许可见 [SOURCES.md](SOURCES.md)。数据只供评测使用。权利人如要求删除，请提 GitHub issue。
