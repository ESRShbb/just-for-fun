# Cyber Bazi

**Give your AI a guide, turn BaZi terminology into plain language, and keep the conversation going.**

[中文](README.md) · [Complete chat guide](CHATBOT_GUIDE.md) · [Download PDF](guides/Cyber-Bazi-Guide.pdf?raw=1) · [Agent Skill](SKILL.md)

What do Five Phases, Day Master, Ten Gods, and luck periods mean? Start with a small chart card, then ask about a symbol, a work theme, or a traditional life chapter. You can also say that an interpretation does not fit.

This is a cultural entertainment experience. A reading does not establish someone's personality or predict their future. **Guide: 2026.12.15. Calculation engine: v0.1.0.** The complete guide, PDF, and fictional walkthrough are currently in Chinese; an assistant can explain their content in your preferred language.

## A taste of the experience

> **Xiaozhou's fictional character sketch: read the instructions, then try another way.**
>
> Her Day Master is Ding (丁), the reference point for this chart. The four visible stems all belong to Fire. Ren (壬) also appears inside two branches and is called Direct Officer relative to Ding, a traditional symbol often used to discuss rules and responsibility.
>
> As a playful character sketch, she might raise a hand and ask: "I've read the process. Could I try a different way to do this step?"
>
> There is also a small twist: visible Wood counts are zero, yet Jia (甲) and Yi (乙) appear among the hidden stems. The first table does not contain the whole traditional picture.

Xiaozhou is a fictional character. See the [complete conversation](examples/fictional-reading.md) for the chart, a follow-up about Wood, and a discussion of supplied background.

## Start a conversation

| Your preferred way | What to do |
|---|---|
| Upload a document | Download [Cyber-Bazi-Guide.pdf](guides/Cyber-Bazi-Guide.pdf?raw=1), attach it to a chatbot that reads documents, and send the starter below |
| Paste text | Copy the complete [chat guide](CHATBOT_GUIDE.md) into the conversation, then send the starter |
| Use an Agent with Skills support | Keep the whole project directory and start from [SKILL.md](SKILL.md); use the bundled calculator when the required execution environment is available |

**Conversation starter:**

> Follow this Cyber Bazi guide and begin a short experience. Explain unfamiliar terms in plain language. Use the tools and information actually available: interpret my chart after a reliable calculation succeeds, use a chart I provide, or offer the fictional example in the guide. Start guiding me through the experience instead of summarizing the document. Please answer in English.

To try it without personal details, say: **"Start with Xiaozhou's fictional example. You don't need my birthday."**

### What can your chatbot actually do?

| Available information or tools | Experience |
|---|---|
| A reliable calculation has actually succeeded | Read the personal chart and continue to periods or years for which the required data is available |
| You supply four pillars, a chart image, or a report | Explain the supplied material; paste the pillars as text if the image cannot be read |
| No calculator and no personal chart | Use the complete fictional example included in the guide |

The PDF and text contain the conversation instructions. Uploading them does not add a calculator or permanently install a Skill. File reading, instruction following, and execution capabilities depend on the host. Compatibility across web chatbots and Agent hosts has not been fully verified.

## Things to ask next

- "Why does Hurting Officer sound so dramatic? What does the term mean?"
- "If all five phases appear, why discuss a preferred element?"
- "Relate this to what I just told you about work, without repeating the whole chart."
- "Tell it as a game character background, keeping the chart facts unchanged."
- "I have a luck-period table. Explain the themes for these dates."
- "Give me a small shareable card without personal details."

The default reading is short. Follow-up questions open up more detail. Existing pillars can be used directly; an unknown birth time stays unknown. Missing pillars or period dates remain explicit. Strength, seasonal balance, and useful-element choices are traditional interpretations and may have alternative readings.

## Choose what you share

Only send information you are comfortable having the selected chat platform process. Names, identity documents, and street addresses are unnecessary. You can use fictional data throughout. Background explicitly supplied for the current reading can be used for follow-up; access to other chats, persistent memory, or outside sources follows the applicable authorization rules.

Local calculation and hosted chat have different data-processing boundaries. A reduced chart can still contain personal information, and `reading-json` is not anonymous. Public examples use fictional material. Shareable cards omit birth details, full charts, and specific personal experiences by default.

## For Agent and local-tool users

[SKILL.md](SKILL.md) includes the complete conversation workflow and an Agent appendix. Installation paths depend on the host. Preserve the entire `cyber-bazi` directory. You can also run the CLI without an Agent.

From the `cyber-bazi` directory, with Python 3.10+, try the fictional data:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/chart.py --format md --mode quick < examples/fictional-input.json
.venv/bin/python scripts/chart.py --format json < examples/fictional-input.json
```

For Windows PowerShell:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Get-Content -Raw -Encoding utf8 examples/fictional-input.json | .\.venv\Scripts\python.exe scripts/chart.py --format md --mode quick
```

Installing dependencies needs access to a package index. The calculation itself needs no online query or model account. The CLI produces chart data; the assistant provides the conversational reading. Only describe a chart as calculated after the operation succeeds. See the [input fields and calculation profile](references/calculation.md) for dates, time zones, solar-time options, and period conventions.

## Project references

- [Fictional calculation](examples/fictional-chart.md) · [Full walkthrough](examples/fictional-reading.md)
- [Terms and interpretation](references/interpretation.md) · [Using personal context](references/personalization.md)
- [Engine test record and limitations](docs/TEST-REPORT.md) · [Research](docs/RESEARCH.md)
- [Content and tool organization](docs/ARCHITECTURE.md) · [Release checklist](docs/RELEASE-CHECKLIST.md)

The optional calendar cross-check procedure remains in the engine test record. This project uses the [MIT License](LICENSE); dependencies retain their own licenses.
