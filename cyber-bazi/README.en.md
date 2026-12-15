# Cyber Bazi

[中文](README.md) · [Agent Skill](SKILL.md) · [Calculation profile](references/calculation.md)

Calculate Chinese Four Pillars (BaZi) locally, then explore traditional interpretations without turning them into claims about a person. This is a pre-release review bundle for cultural learning and entertainment. There is no reliable scientific evidence that BaZi predicts personal destiny. Do not use it for health, investment, marriage or other consequential decisions.

## Try with fictional data

From the unpacked cyber-bazi folder, with Python 3.10+:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/chart.py --format md --mode quick < examples/fictional-input.json
.venv/bin/python scripts/chart.py --format json < examples/fictional-input.json
```

First-time dependency installation needs access to a package index; the calculation itself is offline. For Windows use [the PowerShell example](README.md#三分钟试跑). The Markdown chart currently uses Chinese field labels. An agent can explain the terms in the user's language.

## Reading modes

- **Quick:** the four pillars, Day Master, visible phase counts and a short explanation.
- **Deep:** hidden stems, Ten Gods, month and rooting clues, symbolic relationships, luck periods and annual pillars. Strength, seasonal balance and useful-element interpretations are school-dependent; the engine does not assign an authoritative result.
- **Personalized:** the agent freezes a reading before requesting specific context, then reports matches, counterexamples and unknowns. The program does not read context itself.

The complete skill folder is portable across hosts that support the [Agent Skills format](https://agentskills.io/specification) and local Python execution. Host install paths and data residency differ. Running the CLI directly doesn't require an agent or a model. See the [example calculation](examples/fictional-chart.md) and [fictional walkthrough](examples/fictional-reading.md).

## Privacy

The CLI reads stdin and writes stdout; it makes no network requests or persistent changes. Do not paste raw birth data into a hosted chat or grant tool-log access without informed consent. The reduced reading projection removes time, location and other fields but is **not anonymous**. Only fictional examples belong in public repositories.

## Verification and contribution

Install optional audit dependency `sxtwl==2.0.7` and run `python -m unittest discover -s tests -v`. See the [test report](docs/TEST-REPORT.md), [research](docs/RESEARCH.md) and [release checklist](docs/RELEASE-CHECKLIST.md). Share minimal fictional reproducers, not birth records. Source code is proposed under the [MIT License](LICENSE); dependencies retain their own licenses.
