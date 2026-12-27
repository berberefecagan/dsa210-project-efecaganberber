# DSA210 Term Project - My Betting History on Nesine

Efe Çağan Berber - DSA210 Fall 2026-27

## About the project
I have betting data on Nesine since 2024. For this project, I will analyze my own betting history and try to answer two questions:
- Do I win more or less often than the odds say I should?
- Do I bet differently after I win or lose?

## Data
I downloaded my own coupon history and account transactions from my Nesine account. I did not upload the raw data because it has personal information and money amounts in it. I only uploaded cleaned versions where the amounts are converted to units.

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

| # | p-value | Decision | Was my prediction right? |
|---|---|---|---|
| 1 | < 0.001 | Reject H0 | No, I win less often than the odds say (209 wins, the odds say about 246) |
| 2 | 0.979 | Do not reject H0 | No, the result is almost the same in all three groups |
| 3 | 0.744 | Do not reject H0 | It fits the data, I see no difference |
| 4 | 0.341 | Do not reject H0 | Not clear, I am a little better but it can be chance |
| 5 | 0.185 | Do not reject H0 | No, match result is the third best of 8 types |
| 6 | 0.894 | Do not reject H0 | No, live bets are not worse in my data |
| 7 | 0.043 | Do not reject H0 | Not clear, my stakes are a bit higher after losing by one match, but it does not pass the Bonferroni limit |
| 8 | no test | - | Yes, I am at a loss: -25.4% of the money I staked |

The clearest result is test 1. To show it, I made 1000 random Efes who play the same coupons with the same stakes and win as often as the odds say:

![1000 random Efes and me](reports/test_1_random_efes.png)

Only 77 of them lost more than me.

### Limits
- Nesine keeps a share in the odds, so the real chances are lower than 1 / odds. I don't know this share. If it is 5%, my result is still too low (p = 0.009). If it is 10%, it is normal (p = 0.21). So I can't say I am bad at picking, only that I win less often than the odds say.
- Not rejecting H0 does not mean there is no difference. Some groups are small, for example 44 live bets and 53 Galatasaray picks.
- Some picks are from the same match and some coupons are from the same day, so they are not completely independent.

## Progress
- [x] Data collection
- [x] Data cleaning
- [x] EDA
- [x] Hypothesis tests
- [ ] Machine learning
- [ ] Final report
