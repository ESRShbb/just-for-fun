# Calculation profile v1｜历法与口径

Input is a UTF-8 JSON object via stdin. Use only the information the user has chosen to provide for this task; do not repeatedly request the same permission. Real birth details and chart outputs are personal data. Keep them out of tracked examples and public reports unless their publication was explicitly requested. A hosted chat or cloud terminal processes information through its platform and is not processing solely on the user's device. Before sending data to an additional service, follow the applicable permissions and explain the destination when needed.

For calculation on the user's own computer, run without redirection, paste a JSON object and send EOF (Ctrl+D on most macOS/Linux terminals; Ctrl+Z then Enter on Windows). This avoids putting birth values in command arguments or creating an input file; the terminal may still keep scrollback or logs. The local calculation script does not need an online chart service. Users who prefer not to provide birth details can use an existing chart or the fictional example in the [chatbot guide](../CHATBOT_GUIDE.md).

| Field | Semantics |
|---|---|
| calendar | gregorian (default) or lunar. |
| local | YYYY-MM-DDTHH:MM[:SS], civil years 1901-2099. Specify window_end if time is approximate. |
| leap_month | Required boolean for lunar input. Use positive month number even for intercalary months. Invalid dates are rejected. |
| window_end | Optional Gregorian civil endpoint, inclusive, within four hours. For lunar input first convert the date and send a Gregorian interval. The engine evaluates each whole second, keeping successive distinct candidates. DST gaps fail; repeated hours need fold. Endpoint luck values are not a confidence interval or necessarily extrema. |
| tz | IANA name, required (e.g. Asia/Shanghai). Uses pinned Python tzdata bytes rather than OS settings. |
| fold | First (0) or second (1) occurrence. If unknown, run both and compare. |
| clock / longitude | civil default; apparent uses actual UTC + 4 min/degree east + NOAA equation-of-time estimate. Supply east-positive longitude −180…180 only for apparent. Day/hour are corrected, not solar-term instants. |
| day_boundary | midnight (00:00) default or zi23 (23:00). Hour stem follows selected day stem in both. No mixed late-Zi convention. |
| luck_gender | Optional male/female input to the selected legacy rule, not an assertion of gender identity. Omit to skip. |
| luck_count / years / as_of | 1-16 decades (default 10); up to 80 requested flow years within 1901-2099; optional ISO civil as-of date. |

## Implementation profile

- The lunar-python 1.4.8 backend supplies Chinese lunisolar conversion, UTC+08 solar-term table and sexagenary day. For overseas births a Chinese lunar date is interpreted as a Gregorian local date label after Chinese calendar conversion, not as an overseas astronomical lunar calendar. Confirm Gregorian records if needed. Reported lunar date describes the first civil date of that candidate.
- Year changes at 立春. Month changes at the twelve 节, not intervening 中气. At the computed instant, the new pillar applies. Zodiac follows the BaZi year, not Lunar New Year. Use the selected local date to get the day stem/branch, then compute the hour using the two-hour branch and day stem.
- near_term_boundary: within 120 seconds of a computed 节. near_approximate_solar_boundary: within 120 seconds of a modeled day/hour boundary. These thresholds are review flags, **not measured error bounds**. One quarter-degree of longitude is one minute of mean solar time. Seek a credible time range and compare adjacent candidates; exact-second tests verify this version, not an observed astronomical crossing.
- Visible counts are 4 stems + 4 primary branch elements; hidden counts list each hidden stem once. No numerical strength or inferred 合化. Same-stem and same-element roots are separate. Match traditional relationships by presence and positions, not a presumption of outcome.
- 大运: 阳年男、阴年女顺推; others reverse. Use the strictly next 节 or previous inclusive 节, respectively. Floor actual elapsed minutes: 4320 → 1 symbolic year, 360 → 1 month, 12 → 1 day, 1 → 2 hours. Add to the local wall label in this order, clamping month ends. Every decade starts ten calendar years from the first, end exclusive. These are symbolic wall labels, not verified UTC appointments. As-of day matching a new start gets transition_day. Other rounding and school conventions can differ.
- 流年 begins at the target year's 立春. Exact-input JSON reports intersection with luck periods by local labels and relationships. Uncertain inputs report endpoint luck results without inventing exact overlap.
- Full JSON is deterministic (does not read the current date). Quick/deep Markdown renders facts. reading-json removes raw birth date/time, timezone/longitude, transition dates and sex parameter; pillars remain identifiable in combination, so this is data minimization, not anonymization.
