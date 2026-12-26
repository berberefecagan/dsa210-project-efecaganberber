# DSA210 Term Project - My Betting History on Nesine

Efe Çağan Berber - DSA210 Fall 2026-27

## About the project
I have betting data on Nesine since 2024. For this project, I will analyze my own betting history and try to answer two questions:
- Do I win more or less often than the odds say I should?
- Do I bet differently after I win or lose?

## Data
I downloaded my own coupon history and account transactions from my Nesine account. I did not upload the raw data because it has personal information and money amounts in it. I only uploaded cleaned versions where the amounts are converted to units.

## Hypotheses
I wrote my predictions in HYPOTHESES.md before looking at the data. I wrote the table below after the EDA but before running any test. The numbers are the same as in HYPOTHESES.md.

| # | H0 | HA | Test |
|---|---|---|---|
| 1 | I win as often as the odds say | I win more or less often than the odds say | Simulation |
| 2 | My result against the odds is the same for low, middle and high odds | At least one of them is different | One-way ANOVA |
| 3 | I stake the same after a loss and after a win | I stake differently after a loss | Mann-Whitney U |
| 4 | My result against the odds is the same with and without Galatasaray | It is better when Galatasaray plays | Welch t-test |
| 5 | My result against the odds is the same for all bet types | At least one bet type is different | One-way ANOVA |
| 6 | My result against the odds is the same for live and normal bets | It is worse for live bets | Welch t-test |
| 7 | My next stake is the same after losing by one match and after other losses | My next stake is different after losing by one match | Mann-Whitney U |

"Result against the odds" means won (1 or 0) minus 1 / odds. I use a significance level of 0.05. Since I run 7 tests, I will also check the results with the Bonferroni correction.

Prediction 8 (my total profit or loss) is not a test, I will just compare it with the real number.

## Progress
- [x] Data collection
- [x] Data cleaning
- [x] EDA
- [ ] Hypothesis tests
- [ ] Machine learning
- [ ] Final report
