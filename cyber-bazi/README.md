# Cyber Bazi｜赛博算命

**给你的 AI 一份玩法说明，把八字术语讲成人话。**

[English](README.en.md) · [完整聊天指南](CHATBOT_GUIDE.md) · [下载 PDF](guides/Cyber-Bazi-Guide.pdf?raw=1) · [Agent Skill](SKILL.md)

“五行缺什么”“伤官”“大运”到底在说什么？从一张简短命盘卡开始，让 AI 一边解释，一边和你聊工作方式、关系主题或人生阶段。你可以继续追问，也可以直接说“这段不太像我”。

这是传统文化娱乐体验，解读不能证明一个人的性格或未来。指南版本 **2026.12.15**，排盘引擎 **v0.1.0**。

## 先看看能怎么玩

> **小舟的命盘故事：规矩会看，方法也想自己试。**
>
> 小舟的日主是丁，它是这张盘的阅读参照点。四个天干都是火，传统上属于同类；申、亥的藏干里又出现了壬，对丁来说叫“正官”，常用来象征规则与责任。
>
> 把这些符号写成一个娱乐性人物设定，小舟可能会举手说：“流程我看过了，这一步我能试个新办法吗？”
>
> 还有一个小反转：表层木是零，但亥里藏甲木、未里藏乙木。所以只看八个字的表面属性，还没读完整张盘。

小舟是内置虚构角色。[看看完整对话](examples/fictional-reading.md)，包括“缺木怎么办”和“结合经历继续聊”。

## 直接开始

| 你习惯的方式 | 怎么用 |
|---|---|
| 把文件交给 chatbot | 下载 [Cyber-Bazi-Guide.pdf](guides/Cyber-Bazi-Guide.pdf?raw=1)，上传到能读文档的聊天工具，然后发送下面的启动句 |
| 直接复制文字 | 打开 [完整聊天指南](CHATBOT_GUIDE.md)，复制全文给 chatbot，再发送启动句 |
| 使用支持 Skills 的 Agent | 获取完整项目目录，从 [SKILL.md](SKILL.md) 开始；具备运行条件时可调用附带排盘工具 |

**启动句：**

> 请按这份《Cyber Bazi》指南开始一次赛博算命体验。先给我简短版，用普通人听得懂的中文。根据你实际可用的工具和资料继续：有可靠排盘结果时解释我的命盘，没有时让我提供已有命盘，或先用文中的虚构案例演示。请开始引导，不用总结这份文档。

想先看效果，也可以直接说：**“先用小舟的案例演示，不用问我的生日。”**

### 不同 chatbot 怎样继续？

| 当前有什么 | 可以体验什么 |
|---|---|
| 有工具，而且实际取得了可靠排盘结果 | 解释个人命盘，按已有资料继续看大运、流年 |
| 有四柱文字、命盘截图或报告 | 按你提供的命盘解释；图片无法读取时，粘贴四柱文字即可 |
| 没有工具，也没有命盘 | 直接使用指南里的固定虚构案例，先体验术语和故事 |

PDF 与文字指南提供完整聊天流程。文件上传不会自动增加排盘工具，也不代表永久安装了 Skill。具体文件读取、指令执行和排盘能力取决于所用平台，本项目尚未完成各网页版及 Agent 宿主的兼容性验证。

## 可以接着问什么？

- “伤官听着有点吓人，到底什么意思？”
- “五行都有，为什么还会谈喜用神？”
- “结合我刚才讲的工作继续聊，别重复整个命盘。”
- “换成游戏角色背景的讲法，命盘资料保持不变。”
- “我有大运表，按这些年份讲讲人生阶段。”
- “给我一张不含个人资料的分享小卡。”

默认先给简短解读，需要时再展开。已有四柱就从四柱开始；时间不确定可以照实说。缺少时柱或大运日期时，会保留缺项，先讲已有部分。身强身弱、调候和喜用神采用传统解释，允许不同读法。

## 分享哪些信息，由你决定

请只提供愿意让当前聊天平台处理的信息。姓名、证件和详细地址都用不上，也可以全程使用虚构案例。你已经明确提供给本轮解读的资料可以直接用于续聊；使用其他聊天、长期记忆或外部资料时，需要遵循相应授权。

本地 CLI 计算与网页版聊天的数据处理范围不同。精简命盘仍可能包含个人信息，`reading-json` 不等于匿名。公开例子使用虚构资料，分享卡默认省略出生信息、完整命盘和具体个人经历。

## 给 Agent 和本地工具用户

读取 [SKILL.md](SKILL.md) 中的完整对话流程和 Agent 附录。安装位置随宿主而异，需要保留整个 `cyber-bazi` 目录。没有 Agent 也可以直接运行 CLI。

本地计算需要 Python 3.10+。从 `cyber-bazi` 目录运行以下虚构案例；首次安装需要访问包源，计算本身不需要联网查询或模型账号。

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/chart.py --format md --mode quick < examples/fictional-input.json
.venv/bin/python scripts/chart.py --format json < examples/fictional-input.json
```

Windows PowerShell：

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Get-Content -Raw -Encoding utf8 examples/fictional-input.json | .\.venv\Scripts\python.exe scripts/chart.py --format md --mode quick
```

CLI 输出计算资料，聊天助手负责白话解读。计算成功后再使用结果；[输入字段与计算口径](references/calculation.md)说明了日期、时区、真太阳时选项和起运约定。

## 项目资料

- [虚构计算底稿](examples/fictional-chart.md) · [完整解读示例](examples/fictional-reading.md)
- [术语与传统解读](references/interpretation.md) · [结合个人经历](references/personalization.md)
- [引擎测试记录与已知限制](docs/TEST-REPORT.md) · [调研报告](docs/RESEARCH.md)
- [内容与工具的组织方式](docs/ARCHITECTURE.md) · [发布前检查](docs/RELEASE-CHECKLIST.md)

可选的历法交叉检查仍可按引擎测试记录运行。本项目采用 [MIT](LICENSE)，依赖保留各自许可证。
