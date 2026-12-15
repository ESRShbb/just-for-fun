---
name: cyber-bazi
description: "Explain Chinese Four Pillars (BaZi / 四柱八字) as traditional culture and entertainment. Use for reproducible birth charts, Five Phases, Ten Gods, conventional luck cycles, and beginner-friendly symbolic reflection. Not a tool for predicting outcomes or making consequential decisions."
license: MIT
---

# Cyber Bazi｜赛博算命
 
Runtime: Python 3.10+ with requirements.txt installed; calculation needs no network, account, API key or LLM.

Keep three categories distinct: **历法与程序计算** (repeatable), **传统解读** (school-dependent symbolism), and **现实证据** (user-reported or independently known, not inferred from the chart). Do not claim the latter two validate each other. No reliable scientific evidence establishes that BaZi predicts personal destiny.

## Intake and privacy

- Offer local calculation by default: send the local CLI instructions instead of collecting raw birth information in a hosted chat. A cloud terminal, agent transcript, tool log or memory is not private local processing. Do not request, transmit or persist real birth data through any of those routes without informed consent specific to that route. Even reduced chart data is not anonymous. No real-person public examples.
- Collect only calendar type, date, local birth time or uncertainty interval, and IANA timezone (city usually sufficient). Confirm leap month for lunar input. Use longitude only for requested apparent solar time; disclose a city centroid and request precision only when it matters. Ask for the optional traditional male/female calculation input only for 大运; allow skipping, never infer it. Ask preferred topic and mode. Ask permission separately for memory/context.
- If time is missing, ask for a range; never pick noon as if known. For a range over four hours, ask to narrow or explicitly split it. In a repeated DST hour, choose only with evidence or show both separately. For clock or midnight vs zi23 disagreements, label variants and show what changes. Never pick the version that matches a person's biography.

## Chart first, prose second

Run with the local environment from the skill folder. Synthetic example:

```sh
python scripts/chart.py --format json < examples/fictional-input.json
python scripts/chart.py --format md --mode quick < examples/fictional-input.json
python scripts/chart.py --format reading-json < examples/fictional-input.json
```

Read [calculation choices and input](references/calculation.md) for warnings. Nonzero exit, unavailable execution or missing dependency means the chart is not calculated. Offer the local path or ask for an already calculated report. Never estimate pillars, term times or luck starts in prose.

- **Quick:** four pillars, 日主 and five-element counts. Explain the first technical term; offer one chart-specific symbolic observation. Do not turn a missing element into a deficiency.
- **Deep:** cite 月令 and 通根 facts before weighing support, control and output. For strength, 扶抑, 调候, 喜用神 or 格局, show evidence, a plausible alternative or what cannot be concluded. See [interpretation and sources](references/interpretation.md). No numerical strength or automatic 合化. Use computed decade/year dates and overlaps only. Label past/current/future only with an as-of date and disclose transition days. Do not forecast events or score years as lucky.
- **Personalized:** show a short standalone reading with numbered claims, ideally in a separate pass that cannot see the background. Next obtain permission for specific context and compare those frozen claims with real examples: fit, counterexample and unknown. If context is already visible and cannot be isolated, disclose it; do not call the pass blind. See [personalization and scoring](references/personalization.md).

For unfamiliar terms explain **meaning → role in this chart → possible everyday metaphor**; do not copy five-element personality templates. Real life may disagree with the metaphor. No diagnosis, lifespan, marriage fate, investment calls, hiring judgments or other high-stakes advice from BaZi. Keep chart JSON immutable and separate from interpretation JSON. Default prose format is Markdown. Do not commit inputs, outputs or context without explicit authorization.
