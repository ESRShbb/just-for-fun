# Cyber Bazi｜赛博算命

[English](README.en.md) · [Skill](SKILL.md) · [测试与已知限制](docs/TEST-REPORT.md)

把四柱八字拆成两份：一份是**可复算的历法与规则底稿**，一份是**会解释术语的传统文化阅读**。它不会把“五行缺木”直接说成你缺什么，也不会拿个人经历倒推命盘。

这是开源前审阅版，不用于预测命运。没有可靠科学证据支持八字预测个人命运；不要用它做医疗、财富、婚姻等重大判断。

## 三分钟试跑

需要 Python 3.10+。在解包后的 cyber-bazi 目录执行。首次安装需要访问包源，计算不联网、不需要模型账号。

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/chart.py --format md --mode quick < examples/fictional-input.json
.venv/bin/python scripts/chart.py --format json < examples/fictional-input.json
```

Windows PowerShell：建环境用 `py -3 -m venv .venv`；然后：
```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Get-Content -Raw -Encoding utf8 examples/fictional-input.json | .\.venv\Scripts\python.exe scripts/chart.py --format md --mode quick
```

将整个目录放到目标 Agent 支持的 Skills 目录，再从 `SKILL.md` 调用本地 Python。各宿主的安装路径和隐私机制不同；没有 Agent 也可直接运行命令。已附[虚构计算底稿](examples/fictional-chart.md)和[通俗解读示例](examples/fictional-reading.md)。

- **Quick**：四柱、日主、表层五行、简短说明。
- **Deep**：藏干、十神、月令、根气线索、合冲等规则、大运流年。身强、调候或喜用神属于传统解释，不能当作计算事实；v1 不自动断格。
- **Personalized**：由 Agent 先冻结传统解释，再引入明确授权的背景，列出吻合、反例和未知。CLI 不读取个人资料、不生成个性化故事。

[输入字段、初始口径及边界](references/calculation.md)说明了立春、农历闰月、时区/夏令时、真太阳时近似与起运折算。审阅版不宣称节气或真太阳时精确到秒。

## 隐私

默认本地运行，程序不发请求、不落盘、不读 Agent 记忆。由用户自行选择输出目的地。出生信息和完整输出不要贴到云端；`reading-json` 只是去掉部分字段，**不等于匿名**。未经明确授权，Agent 不传输、不保存、不公开任何真实出生信息或背景。公开示例只用虚构角色与资料。

## 给开发者

```sh
# 可选依赖只用于独立历法交叉验收
.venv/bin/python -m pip install sxtwl==2.0.7
.venv/bin/python -m unittest discover -s tests -v
```

[调研报告](docs/RESEARCH.md) · [架构和路线图](docs/ARCHITECTURE.md) · [发布清单](docs/RELEASE-CHECKLIST.md)。本项目提议采用 [MIT](LICENSE)；历法依赖各自保留上游许可证。
