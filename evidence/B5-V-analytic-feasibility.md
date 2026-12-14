# B5-V event feasibility (analytic, not native)
2026-12-14. Before protocol/code, independent event recurrence executed in JS in investigator turn: assume B5-A contact masks and scheduled actions only while reserve admissible. At each .02s round debit intervening pulses, intake (if physically eligible/intact), transfer up to two substrate units, snapshot transport fuel+packet, deposit converter packet, convert, basal, repair port then converter; check exact energy E+Q+paid+(Y+1)*(x+node fuel)+d and material donor substrate+integrity+precursor+waste+packet after each round. Conditional feasibility only, not native acceptance.
| graph | Y | active | substrate | E | I | C | B | repairs | paid | outcome |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---|
| direct |3|yes|24|0|7|7|9|14|6|STOP reserve before .184 pulse|
| direct |4|yes|24|0|12|12|20|24|12|intact; min round E0|
| direct |5|yes|24|12|12|12|20|24|12|intact; min round E7|
| direct |6|yes|24|24|12|12|20|24|12|intact; min round E8|
| relay |3|yes|24|0|3|2|5|5|4|STOP reserve before .114 pulse|
| relay |4|yes|24|0|5|4|9|9|6|STOP reserve before .184 pulse|
| relay |5|yes|24|5|11|10|20|21|12|intact; min round E1|
| relay |6|yes|24|15|11|10|20|21|12|intact; min round E5|
| direct |3|no|0|0|4|4|16|4|0|integrity0/0|
| direct |5|no|0|4|4|4|20|4|0|integrity0/0|
| direct |6|no|0|8|4|4|20|4|0|integrity0/0|
| direct |3|no|24|0|12|12|20|24|0|intact|
| direct |5|no|24|24|12|12|20|24|0|intact|
| direct |6|no|24|36|12|12|20|24|0|intact|
No-substrate cases end precursor0/0, intact cases precursor2/2; direct substrate24 fully consumed; relay leaves2, one fuel remains. Empty fuel control follows directly (no intake, 8 basal, no repair, substrate unchanged). Low-yield active candidates stopped analytically rather than risking an unbraked native return. Select A/B/H plus stationary discriminating controls in protocol; H higher yield determined prospectively by balance and transient feasibility, not tuned to native outcome. This screen did not execute MuJoCo or modify any predecessor. Independent native evaluator must implement event recurrence and test actual eligibility, not merely assume these contact masks.
