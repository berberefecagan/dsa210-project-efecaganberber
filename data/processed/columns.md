# Cleaned data

This is my own betting data. Amounts are in units, not TL (1 unit = my median stake). An empty cell means there is no value for it, the reasons are in reports/cleaning_report.md.

| File | One row is |
|---|---|
| coupons_clean.csv | one coupon |
| selections_clean.csv | one match pick in a coupon |
| transactions_clean.csv | one account transaction |
| coupons_features.csv | coupons_clean.csv + new columns |
| selections_features.csv | selections_clean.csv + new columns |

## Coupons
| Column | Meaning |
|---|---|
| coupon_no | number of the coupon, 1 is the oldest |
| placed_at, settle_time | when I played it and when the last match finished |
| coupon_type, n_legs | single, combo or system, and number of matches |
| stake_u, payout_u, net_u | stake, money I got back and the difference |
| total_odds | odds of the whole coupon |
| status, won | result of the coupon (won = 1, lost = 0) |
| is_live_any | 1 if there is a live bet in it |
| lost_legs, near_miss | number of lost matches, 1 if I lost because of only one match |
| known_at | when I knew the result (first lost match or the end) |
| prev_result, prev_near_miss | last result I knew when I played this coupon |
| loss_streak | number of losses in a row at that moment |
| stake_ratio | stake / median of my last 10 stakes |
| hours_since_prev, session | hours since the previous coupon, a break of more than 3 hours starts a new session |
| hour, weekday, is_night | time I played (night = before 05:00) |
| days_since_deposit | days since my last deposit, only after 24 February 2026 |
| my_team | 1 if there is a Galatasaray match in it |

## Selections
| Column | Meaning |
|---|---|
| coupon_no, sel_no | coupon and place in the coupon |
| event_id | number of the match |
| home, away, kickoff, sport | the match |
| competition_group | national teams, Turkish clubs or foreign clubs, I made it from the team names |
| market, market_group | bet type on Nesine and my own 8 groups |
| pick, odds | what I picked and its odds |
| implied_p | 1 / odds |
| is_live | 1 if it is a live bet |
| won | 1 if the pick won, 0 if it lost |
| score_ft, score_ht | final score and half time score |
| is_repeat_pick | 1 if I already played the same pick in an older coupon |
| residual | won - implied_p |
| odds_bin | low (under 1.50), middle, high (3.00 and over) |

## Transactions
| Column | Meaning |
|---|---|
| time, type, description | when and what |
| amount_u, balance_after_u | amount and my balance after it |
| coupon_no | coupon of this transaction |

Some small columns are not in this list, for example mbs is the minimum number of matches Nesine wants for that bet, and ft_home and ft_away are the final score as numbers.
