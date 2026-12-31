# DSA210 Term Project - My Betting History on Nesine

Efe Çağan Berber - DSA210 Fall 2026-27

## About the project
I have betting data on Nesine since 2024. For this project, I will analyze my own betting history and try to answer two questions:
- Do I win more or less often than the odds say I should?
- Do I bet differently after I win or lose?

## Data
I downloaded my own coupon history and account transactions from my Nesine account. I did not upload the raw data because it has personal information and money amounts in it. I only uploaded cleaned versions where the amounts are converted to units. The columns are explained in [data/processed/columns.md](data/processed/columns.md).

## Hypotheses
I wrote my predictions in HYPOTHESES.md on 15 December, before looking at the data, and I did not change them. The table below only turns them into H0 and HA. I wrote it after the EDA but before running any test.

| # | My prediction (15 December) | H0 | HA | Test |
|---|---|---|---|---|
| 1 | I win more often than the odds say | I win as often as the odds say | I win more or less often than the odds say | Simulation |
| 2 | I lose the most on middle odds | My result against the odds is the same for low, middle and high odds | At least one of them is different | One-way ANOVA |
| 3 | My next bet is about the same after a loss | I stake the same after a loss and after a win | I stake differently after a loss | Mann-Whitney U |
| 4 | My picks are better when my team plays | My result against the odds is the same with and without Galatasaray | It is better when Galatasaray plays | Welch t-test |
| 5 | My worst bet type is Maç Sonucu | My result against the odds is the same for all bet types | At least one bet type is different | One-way ANOVA |
| 6 | I am worse at live bets | My result against the odds is the same for live and normal bets | It is worse for live bets | Welch t-test |
| 7 | My next bet is about the same after losing by one match | My next stake is the same after losing by one match and after other losses | My next stake is different after losing by one match | Mann-Whitney U |

"Result against the odds" means won (1 or 0) minus 1 / odds. I use a significance level of 0.05. Since I run 7 tests, I will also check the results with the Bonferroni correction.

In test 1 HA has both directions because my question from the start was "more or less often".

Prediction 8 (my total profit or loss) is not a test, I will just compare it with the real number.

## Results
The limit with the Bonferroni correction is 0.05 / 7 = 0.0071. H0 is rejected only if the p-value is below this limit.

| # | Statistic | p-value | Size of the difference (95% CI) | Reject H0? | Was my prediction right? |
|---|---|---|---|---|---|
| 1 | 209 wins, the odds say about 246 | < 0.001 | -9.0 points (-13.6 to -4.4) | Yes | No, I win less often than the odds say |
| 2 | F(2, 407) = 0.02 | 0.979 | eta squared = 0.0001 | No | No, the result is almost the same in all three groups |
| 3 | U = 3147.5 | 0.744 | mean stake -0.09 (-0.64 to 0.47) | No | It fits the data, I see no difference |
| 4 | t(70) = 0.41 | 0.341 | +2.8 points (-10.8 to 16.4) | No | Not clear, I am a little better but it can be chance |
| 5 | F(7, 402) = 1.45 | 0.185 | eta squared = 0.025 | No | No, match result is the third best of 8 types |
| 6 | t(54) = 1.26 | 0.894 | +9.7 points (-5.7 to 25.1) | No | No, live bets are not worse in my data |
| 7 | U = 2437.5 | 0.043 | mean stake +0.20 (-0.46 to 0.86) | No | Not clear, my stakes are a bit higher after losing by one match, but it does not pass the Bonferroni limit |
| 8 | no test | - | - | - | Yes, I am at a loss: -25.4% of the money I staked |

"Points" are percentage points of win rate. "Mean stake" is compared to my usual stake (1 = the median of my last 10 stakes).

The clearest result is test 1. To show it, I made 1000 random Efes who play the same coupons with the same stakes and win as often as the odds say:

![1000 random Efes and me](reports/test_1_random_efes.png)

Only 77 of them lost more than me.

### Extra: draws
This was not in my predictions, I looked at it after the tests. In 107 football matches I picked home win, draw or away win. I picked a draw only 7 times, but 25 of these matches ended in a draw (chi-square = 18.75, df = 2, p < 0.001). My picks agree with the real results more than chance (Cohen's kappa = 0.40, I was right in 67 matches).

![My picks and the real results](reports/extra_draws.png)

A draw is usually not the most likely result of a match, so picking it rarely is not always a mistake.

### Limits
- Nesine keeps a share in the odds, so the real chances are lower than 1 / odds. I don't know this share. If it is 5%, my result is still too low (p = 0.009). If it is 10%, it is normal (p = 0.21). So I can't say I am bad at picking, only that I win less often than the odds say.
- Not rejecting H0 does not mean there is no difference. Some groups are small, for example 44 live bets and 53 Galatasaray picks.
- Some picks are from the same match and some coupons are from the same day, so they are not completely independent.
- This is only my own data and not an experiment, so it doesn't show causes and it doesn't say anything about other people.

## Progress
- [x] Data collection
- [x] Data cleaning
- [x] EDA
- [x] Hypothesis tests
- [ ] Machine learning
- [ ] Final report
