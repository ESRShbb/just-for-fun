# 开源项目调研｜2026-12-15

| 对象 | 核验证据 | 决策 |
|---|---|---|
| [lunar-python 1.4.8](https://pypi.org/project/lunar-python/1.4.8/) | MIT；审阅隔离环境实际安装并检查 API 与分发包 LICENSE。支持农历、节气、干支与纳音/藏干词典；上游有多种起运算法。PyPI 已列出更新版本，不等于本次通过验收。 | 纯 Python 主引擎，固定 1.4.8；时间坐标和使用口径由本项目声明。 |
| [sxtwl 2.0.7](https://pypi.org/project/sxtwl/2.0.7/) / [上游 BSD-3-Clause](https://github.com/yuangu/sxtwl_cpp/blob/master/LICENSE) | Linux x86-64 / CPython 3.12 的原生 wheel 实装。可拿节气 JD 和日期干支；分发元数据写 BSD，上游 LICENSE 是三条款。 | 作为独立实现交叉验证，不引入到普通运行。未证明两库底层历算资料完全独立；另外抽查 HKO。 |
| [cnlunar](https://github.com/OPN48/cnlunar) | 查阅主仓与 MIT LICENSE，覆盖农历、节气、黄历及神煞等多范围。未运行本项目案例。 | 不引入本项目依赖；不能用日历表或吉凶模块取代精确交界验证。 |
| [china-testing/bazi](https://github.com/china-testing/bazi) | 查阅公开 README；功能含八字、刑冲合会和合婚等。未运行，未核验可复用的许可。 | 比较功能和用户定位，不复制其代码、结果或判语。 |
| [tzdata 2025.2](https://pypi.org/project/tzdata/2025.2/) / [IANA](https://www.iana.org/time-zones) | 实装 Python 数据包并检查 Apache 2.0 与数据包附随说明；用该包字节构建 ZoneInfo。 | 固定时间规则，以免同一输入随系统而变动；更新时重新验证 DST。 |
| [Agent Skills specification](https://agentskills.io/specification) | 核验 frontmatter、相对资源路径与渐进加载；本地校验器通过。 | 采用 name/description/license 通用字段，无宿主专用工具白名单。跨宿主加载仍需真人试跑。 |

## 历法和教材来源

- [香港天文台 2024 年逐节气数据（UTC+8）](https://www.hko.gov.hk/en/gts/astronomy/data/files/24SolarTerms_2024.xml)、[2023 公农历对照表](https://www.hko.gov.hk/en/gts/time/calendar/text/files/T2023e.txt)是独立比较，不是命理依据。
- [香港天文台对年干支边界的说明](https://www.weather.gov.hk/en/education/astronomy-and-time/time-service/00506-what-year-is-it-today.html)：其公农历编历采用正月初一换年。四柱模式采用立春，不应该把两种用途的差异当历法出错。
- [NOAA 太阳位置公式](https://gml.noaa.gov/grad/solcalc/solareqns.PDF)的均时差近似用于可选 apparent 模式；默认 civil 模式不声称已做高精度日行修正。
- [传统术语与版本索引](../references/interpretation.md)核对《三命通会》四库本、“月令”和“寒暖”相关文本入口，以及其余古籍影印版目录。只写自己的概括，不打包现代注译/电子库，也不声称完成全文校勘。

## 精度如何解释

香港天文台 2024 年 24 节气在分钟显示上是独立参考；与本版比较最大偏差 31 秒。sxtwl 跨七个代表年份的 168 个节气最大差 54.63 秒（2050 年样本）；2024 立春分别为约 16:26:53 与 16:27:07，HKO 标为 16:27。这个差异足以改变 16:27 前后个别输入的年柱、月柱。用版本和 UTC 边界记录可复现，用警告或候选区分不确定性；不靠 LLM 选一个“更准”的结果。
