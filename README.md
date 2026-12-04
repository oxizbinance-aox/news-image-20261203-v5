# The World in One Day — Thursday 3 December 2026

[![make.fun](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/competitions/news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/oxizbinance-aox/news-image-20261203-v5/rank.svg)](https://make.fun/competitions/news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/oxizbinance-aox/news-image-20261203-v5/reward.svg)](https://make.fun/competitions/news-image-20261203)

An entry for the [make.fun](https://make.fun/competitions/news-image-20261203) bounty
"Sum up 3 December's world news in one image".

## What it is

One newspaper front page, 1024×1024, that carries the whole of Thursday
3 December 2026: **45 dated stories from 13 regions**, a 7-number strip, a
6-slot UTC timeline, a world map with 13 numbered pins, and a DATE CHECK
footer that names what was deliberately left out and why. Every card carries
a claim badge (C confirmed · O official · R reported · CL claim) and a named
source. No story on the page is dated any other day.

## How it is built

`draw_ni03v5.py` draws the page with Pillow (pure Python, no network) and
writes `entry.png` — deterministically, so two runs are byte-identical.
`main.ts` (Node 22, stdlib only) verifies that PNG — magic, size, 1024×1024
limit, 1 MiB limit, exact SHA-256 — and copies it to `MAKEFUN_OUTPUT_DIR`
(default `/output`).

```sh
python3 draw_ni03v5.py        # renders entry.png
MAKEFUN_OUTPUT_DIR=/tmp/out node main.ts
```

## The 13 cards

1. **Russian strikes kill 25; German embassy hit** — Kyiv, war. BBC · Reuters
2. **India votes on a bigger parliament** — New Delhi, politics. PTI · Reuters
3. **Kim ends Beijing visit; due home today** — Beijing, diplomacy.
   Reuters · Xinhua
4. **Bougainville bid rejected** — Papua N.G., vote. Reuters · AFP
5. **Fort Hood execution halted** — Texas, justice. AP · CNN
6. **Storm floods Los Angeles streets** — California, weather. AP
7. **Jazz rally from 21 down to stun Warriors** — NBA, basketball.
   Field Level Media
8. **UK sanctions Russia's 'Starlink'** — London, sanctions.
   UK Govt · Reuters
9. **OPEC+ ends talks with no 2027 targets** — Vienna, energy. Reuters
10. **UAE quits Sudan mediation group** — Abu Dhabi, diplomacy. Reuters
11. **Thai court upholds Thaksin acquittal** — Bangkok, courts. AP
12. **Lebanon hardens line on Hezbollah** — Beirut, politics. Reuters
13. **Sinner out of Australian Open** — Tennis. Sportbible

## Also on Thursday 3 December — 32 more dated stories

14. Michael Caine dies at 93 — AP
15. House votes to open Epstein files — AP
16. Gaia maps 2.8bn stars — ESA
17. Ressa warns of killings — AP
18. France budget sans vote — Reuters
19. Faye to dissolve parliament — Reuters
20. England seal T20 series 3-2 — Reuters
21. Canada: 125,000 files stolen — Reuters
22. Chile frees athletes at geoglyph — BBC
23. S. Africa probes 122 bodies — AP
24. Gukesh trails Sindarov — TOI
25. Four Indian boxers in Cup finals — TOI
26. Khyber HIV cases 11,262 — NewKerala
27. IIT Kanpur: 817 offers — NewKerala
28. Nayak named DRDO chief — PTI
29. India plans 230-warship navy — PTI
30. Rawatbhata reactor goes critical — PTI
31. Delhi sets Dec 7 form deadline — PTI
32. Kerala plans air-sea cargo hub — PTI
33. Shillong ropeway meet today — PTI
34. RBI begins rate review — Reuters
35. Sensex −852; Brent $96 — Reuters
36. Aqua Splash opens in Miami — Pantone
37. Clippers beat Suns 104–94 — FLM
38. Pacers rout Cavs 124–107 — FLM
39. Poland offers Baltic troops — TheQRD
40. Prabowo alleges murder plot — TheQRD
41. Pakistan troops head to Saudi — TheQRD
42. Eisenkot nears 36-seat deal — TheQRD
43. Messi's Miami eliminated — AP
44. Bank strike hits branches — PTI
45. US warns firms over China — Reuters

## The numbers

- **363** — votes for the delimitation bill
- **25** — killed in Kyiv strikes
- **81** — votes against Bougainville
- **21** — points, Jazz comeback
- **125,000** — files stolen in Canada hack
- **852** — Sensex points lost
- **93** — years, Michael Caine dies

## Thursday in UTC

02:00 Clippers tip off · 03:00 Jazz tip off in S.F. · 04:00 Bank strike
begins · 05:41 Kyiv toll rises to 25 · 13:00 Modi speaks to Rajya ·
21:00 NY markets close.

## Date check — what we left out, and why

- **Tue 1 Dec:** Buffett dies at 96; Kim arrives in Beijing; Lok Sabha
  passes bill 363–166; Schumer re-elected 38–12; India–NZ Test drawn 0–0;
  Mauritania boat toll 224.
- **Sun 29 Nov:** Myanmar bus crash kills 24; Alaska quake 7.5.
- **Fri 27 Nov:** MSF clinic strike kills 2.
- **Not yet known:** the Rajya Sabha vote result; the hour Kim flies home.
- **How checked:** every story dated 3 Dec 2026 · two outlets where shown ·
  numbers from the reports.

## Regions (13)

W. Europe 5 · E. Europe 2 · Middle East 4 · N. Africa 1 · W. Africa 1 ·
S. Africa 1 · S.&C. Asia 14 · E. Asia 2 · SE Asia 2 · Oceania 2 ·
N. America 9 · Latin Am. 1 · World 1 — 45 stories in total.
