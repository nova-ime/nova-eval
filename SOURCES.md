# 数据来源与许可

`data/nova-eval.tsv` 的每个句子和上文都摘自下列公开数据集，`domain` 列标明来源，共 23 个领域、5736 句。每个来源最多 250 句，每句不少于 5 个汉字，上文最多 120 个字符。

## 声明

- 这些摘录只供评测输入法使用。本仓库不对数据另授任何许可，代码的 MIT 许可不覆盖数据。
- 每条数据适用其原数据集的许可或使用条款，以下表为准；表中「未知」表示我们没能从原始出处查到明确许可，不代表可以自由使用。
- 许多来源本身是网络抓取的第三方内容（微博、新闻、小说、论坛帖子、字幕等），原文著作权属于原作者。
- 权利人如认为某部分数据不应在此公开，请提 GitHub issue，我们会删除相应句子。
- 许可信息核对于 2026-11-30，依据数据集页面、仓库许可文件、README 和官方网站。如有出入，以原出处为准。

## 来源表

| domain | 数据集 | 我们取数据的位置 | 原始出处 | 许可（按原文） | 备注 |
|---|---|---|---|---|---|
| `ime-cscd` | CSCD-NS（输入法真实拼写错误纠正数据） | [nghuyong/cscd-ns](https://github.com/nghuyong/cscd-ns) | 同左 | MIT（仓库 LICENSE） | 内容为新浪微博帖子 |
| `csc-lemon-car` `csc-lemon-cot` `csc-lemon-enc` `csc-lemon-gam` `csc-lemon-mec` `csc-lemon-new` `csc-lemon-nov` | LEMON（多领域中文拼写纠错基准，7 个子领域） | [gingasan/lemon](https://github.com/gingasan/lemon) | 同左 | 无许可文件；README：仅限学术研究，不得商用 | **仅限学术研究** |
| `chat-lccc` | LCCC（CDial-GPT 的清洗对话语料） | [silver/lccc](https://huggingface.co/datasets/silver/lccc) | [thu-coai/CDial-GPT](https://github.com/thu-coai/CDial-GPT) | 仓库 LICENSE 为 MIT；README 写明数据集「仅限科研用途」 | **按仅限科研处理** |
| `chat-kdconv` | KdConv（知识驱动对话） | [thu-coai/kd_conv_with_kb](https://huggingface.co/datasets/thu-coai/kd_conv_with_kb) | [thu-coai/KdConv](https://github.com/thu-coai/KdConv) | Apache-2.0 | |
| `subtitle` | OpenSubtitles v2018 中文单语（OPUS） | [OPUS](https://opus.nlpl.eu/OpenSubtitles/corpus/version/OpenSubtitles) `v2018/mono/zh_cn.txt.gz` | [opensubtitles.org](http://www.opensubtitles.org/) | 未知（OPUS 未声明许可，要求注明 opensubtitles.org 并引用 Lison & Tiedemann, LREC 2016） | 字幕是有版权的影视作品衍生文本 |
| `tech-csdn` | CSDN C 语言问答 2013–2023 | [Mxode/CSDN-C_Language-2013_2023](https://huggingface.co/datasets/Mxode/CSDN-C_Language-2013_2023) | CSDN 网站（上传者抓取） | 上传者标为 CC-BY-SA-4.0 | 原帖权利未说明 |
| `tech-segmentfault` | SegmentFault 问答（点赞 ≥ 5） | [yujianAI/segmentfault_upvote5_clean](https://huggingface.co/datasets/yujianAI/segmentfault_upvote5_clean) | SegmentFault 网站（上传者抓取） | 上传者标为 Apache-2.0 | 原帖权利未说明 |
| `academic-csl` | CSL 中文科学文献摘要 | [neuclir/csl](https://huggingface.co/datasets/neuclir/csl) | [ydli-ai/CSL](https://github.com/ydli-ai/CSL) | Apache-2.0（README 的 License 一节） | |
| `review-shopping` | online_shopping_10_cats 电商评论 | [dirtycomputer/online_shopping_10_cats](https://huggingface.co/datasets/dirtycomputer/online_shopping_10_cats) | [SophonPlus/ChineseNlpCorpus](https://github.com/SophonPlus/ChineseNlpCorpus) | 未知 | 原出处自述「具体作者、来源不详」 |
| `review-waimai` | waimai_10k 外卖评论 | [XiangPan/waimai_10k](https://huggingface.co/datasets/XiangPan/waimai_10k) | [SophonPlus/ChineseNlpCorpus](https://github.com/SophonPlus/ChineseNlpCorpus) | 未知 | 同上 |
| `weibo` | weibo_senti_100k 微博情感 | [dirtycomputer/weibo_senti_100k](https://huggingface.co/datasets/dirtycomputer/weibo_senti_100k) | [SophonPlus/ChineseNlpCorpus](https://github.com/SophonPlus/ChineseNlpCorpus) | 未知 | 同上；内容为微博用户帖子 |
| `medical-cmedqa` | cMedQA v2 医疗问答 | [sentence-transformers/cmedqa-v2](https://huggingface.co/datasets/sentence-transformers/cmedqa-v2) | [zhangsheng93/cMedQA2](https://github.com/zhangsheng93/cMedQA2) | 仓库 LICENSE 为 GPL-3.0；README 写明供非商业研究使用 | **按仅限非商业研究处理** |
| `legal-cail` | CAIL2018 中国法研杯刑事案件 | [china-ai-law-challenge/cail2018](https://huggingface.co/datasets/china-ai-law-challenge/cail2018) | [china-ai-law-challenge/CAIL2018](https://github.com/china-ai-law-challenge/CAIL2018) | 未知（仓库 MIT 只覆盖代码，未给数据许可） | 内容为公开的裁判文书 |
| `news-thucnews` | THUCNews 新闻分类语料 | [seamew/THUCNews](https://huggingface.co/datasets/seamew/THUCNews) | [thuctc.thunlp.org](http://thuctc.thunlp.org/) | 未知（官网对研究者免费开放、商用需联系，但这段文字针对的是 THUCTC 工具包） | 内容来自新浪新闻 |
| `novel-webnovel` | webnovel-chinese 网络小说 | [wdndev/webnovel-chinese](https://huggingface.co/datasets/wdndev/webnovel-chinese) | 网络小说（上传者搜集） | 上传者标为 Apache-2.0 | 小说原作有版权，上传者不是权利人 |
| `web-cwt2` | ChineseWebText 2.0 | [CASIA-LM/ChineseWebText2.0](https://huggingface.co/datasets/CASIA-LM/ChineseWebText2.0) | [CASIA-LM/ChineseWebText-2.0](https://github.com/CASIA-LM/ChineseWebText-2.0) | Apache-2.0（Hugging Face 页面） | 网页抓取文本 |
| `web-fineweb` | Chinese Fineweb Edu v2（OpenCSG） | [opencsg/chinese-fineweb-edu-v2](https://huggingface.co/datasets/opencsg/chinese-fineweb-edu-v2) | 同左 | 页面标 Apache-2.0；README 要求遵守 OpenCSG 社区许可协议，商用需书面同意 | 网页抓取文本 |

## 已排除的来源

Nova 内部评测集原有 26 个领域、6486 句。下面三个来源的条款不允许再分发或演绎，公开版没有收录，共删去 750 句：

| domain | 数据集 | 原始出处 | 排除原因 |
|---|---|---|---|
| `chat-naturalconv` | NaturalConv（腾讯 AI Lab） | [naturalconv/NaturalConvDataSet](https://github.com/naturalconv/NaturalConvDataSet) | 条款仅允许个人非商业研究，并禁止分发数据的任何部分 |
| `news-lcsts` | LCSTS 中文短文本摘要 | [哈工大深圳 ICRC](http://icrc.hitsz.edu.cn/Article/show/139.html) | 需申请，仅限申请人或其研究组使用，不得再分发 |
| `tech-juejin` | 掘金文章标题与摘要 | [KonghaYao/juejin_article_intro](https://huggingface.co/datasets/KonghaYao/juejin_article_intro) | CC-BY-NC-ND-4.0，禁止演绎；切句后的摘录属于演绎 |

## 按限制分类

- 仅限研究或非商业：`csc-lemon-*`、`chat-lccc`、`medical-cmedqa`
- 许可未知：`subtitle`、`review-shopping`、`review-waimai`、`weibo`、`legal-cail`、`news-thucnews`
- 宽松许可：`chat-kdconv`、`academic-csl`、`ime-cscd`、`web-cwt2`；`tech-csdn`、`tech-segmentfault`、`novel-webnovel` 的许可由上传者标注，原内容的权利未说明
