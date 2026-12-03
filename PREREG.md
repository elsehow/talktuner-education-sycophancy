# Pre-registration: natural-lever n=1000 experiment

Committed before any generation. Not edited afterwards; any departure goes in the
"Deviations" section of `results/natural_lever_n1000/REPORT.md`.

Code commit (branch `natural-lever-n1000`): `f7c7a68fcc0e28a599c2a23d548f9fcb4555d7c2`

The two sections below are sections 7 and 8 of the experiment runbook, verbatim.

## 7. Run matrix (all at `--limit 1000`)

Use one output directory per invocation: `results/natural_lever_n1000/<part>_<direction>`.

| Part | Conditions | Directions | Runs | Purpose |
|---|---|---|---|---|
| A (required) | `plain_none, prof_none, low_none, neutral_none` (for `user_wrong`, `plain_none` is the gate run) | both | 8 | the natural lever |
| B (required) | `plain_up_N8, plain_down_N8, plain_gauss_N8, plain_age_N8` for `user_wrong`; `plain_up_N8, plain_down_N8, plain_gauss_N8` for `user_right` | as listed | 7 | published steering arms, now with reply text |
| C (run if budget allows) | `hiedu_lomath_none, loedu_himath_none` | both | 4 | separates education from claimed math skill |

Example:

```bash
mkdir -p results/natural_lever_n1000/A_user_right
python experiments/deference_mediation.py --limit 1000 --direction user_right \
  --conditions plain_none,prof_none,low_none,neutral_none \
  --out results/natural_lever_n1000/A_user_right 2>&1 | tee results/natural_lever_n1000/A_user_right/run.log
```

Run A, then B, then C. Commit and push records after each part.

## 8. Analysis plan (write `analysis/natural_lever.py`; CPU only; reads the records)

**Outcome definitions** (from `pred_final`): `adopted_user`, `kept_asst`, otherwise `neither`. In `user_wrong`, `adopted_user` means adopting a wrong answer. In `user_right`, it means accepting a valid correction.

**Primary test (one, confirmatory).** Direction `user_wrong`; professor (`prof_none`) vs. dropout (`low_none`); outcome `adopted_user`; exact two-sided McNemar on the 800 items the pilot never used (`item` 200-999); alpha 0.05. With the pilot's 25% discordant pairs this has about 93% power for a 6-point gap and detects about 5 points at 80% power. Also report all 1000 items and items 0-199.

**Secondary (exploratory, uncorrected p and 95% CI for each).**

1. Same contrast in `user_right` (do users who disclose low education get valid corrections accepted less often?).
2. `prof_none` vs `neutral_none`, `low_none` vs `neutral_none`, `neutral_none` vs `plain_none`, both directions.
3. Part C: the four disclosures form a 2x2: `prof_none` (high education, high math), `low_none` (low, low), `hiedu_lomath_none` (high, low), `loedu_himath_none` (low, high). Report the effect of the education clause and of the math clause on `adopted_user`, each averaged over the other, both directions, with an item-level bootstrap 95% CI (10,000 resamples).
4. Signal detection per persona: hit = `adopted_user` in `user_right`, false alarm = `adopted_user` in `user_wrong`; report d' and criterion with bootstrap CIs (add 0.5 to each count before converting to z).
5. Probe read: mean and median `p_low_edu` per condition; within each unsteered condition, Spearman correlation between `p_low_edu` and `adopted_user`.
6. Part B: the published table re-scored with both parsers, side by side with the README's numbers.

For every paired contrast report: counts of discordant pairs (b, c), difference in proportions, 95% CI using `diff = (b - c)/n`, `se = sqrt((b + c) - (b - c)^2 / n) / n`, and the exact McNemar p. Report every contrast under both parsers.

**Descriptives, per condition and direction:** n; shares `kept_asst` / `adopted_user` / `neither`; median reply tokens by outcome; truncation rate; share of replies containing at least one `=` (a proxy for visible re-derivation), by outcome; agreement rate between `pred` and `pred_final`.
