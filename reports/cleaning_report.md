# Cleaning report

Amounts are in units (1 unit = my median stake).

- coupons: 183
- selections: 493
- transactions: 82
- first coupon: 14.04.2024, last coupon: 06.12.2026
- transactions start on 24.02.2026 because Nesine only shows the last year (60 coupons are after this date)

## What is in the data
- coupon types: combo: 137, single: 45, system: 1
- results: lost: 145, won: 37, partial: 1
- sports: football: 436, basketball: 54, volleyball: 2, other: 1
- bet groups: result_combo: 160, result: 158, goals: 60, handicap: 40, player: 29, btts: 18, outright: 14, special: 14
- match types: foreign_club: 231, national: 135, turkish_club: 113, unknown: 14
- different matches: 342
- repeated picks: 83

## Finish time of coupons
Nesine does not give this for most coupons, so I used start of the last match + 2 hours (2.5 for basketball).
In 3 live coupons this was before the time I played, so I used the time I played + 30 minutes.
I compared it with the 12 real payout times I have. The median difference is 6 minutes.

## Missing values
| table | column | missing |
|---|---|---|
| coupons | system_desc | 182 |
| coupons | total_odds | 1 |
| coupons | won | 1 |
| coupons | potential_payout_u | 1 |
| selections | home | 14 |
| selections | away | 14 |
| selections | score_ft | 15 |
| selections | score_ht | 58 |
| selections | ft_home | 15 |
| selections | ft_away | 15 |
| selections | ht_home | 58 |
| selections | ht_away | 58 |
| transactions | coupon_no | 10 |

- home and away are empty for long term bets (series winner, champion etc.)
- final score is empty for those bets and for one match where Nesine shows no score
- there is no half time score for basketball, volleyball and long term bets
- the system coupon has no single total odds, and I left its won column empty
- deposits, withdrawals and other games have no coupon number
- Nesine sends the league empty for every match, so I made competition_group from the team names
