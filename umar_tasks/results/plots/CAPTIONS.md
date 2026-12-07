# Figure captions and sources

- `plots/fig1_delay_by_policy.png`: Delay in jobs per policy; box = quartiles, triangle = mean, only scenarios where the oracle found a safe commit. Source: `results/mech.csv`.
- `plots/fig2_violations_by_policy.png`: Share of commits that have a window ending at commit..commit+k'-2 with more than a' misses. Source: `results/mech.csv`.
- `plots/fig3_gap_histogram.png`: Histogram of d_rob minus the oracle's delay (negative: oracle later than d_rob). Exact WCET only. Source: `results/h1.csv`.
- `plots/fig4_tradeoff.png`: Mean delay against the share of unsafe commits per policy. Source: `results/mech.csv`.
- `plots/fig5_running_example_strip.png`: Sanity figure: d_opt = 2, d_rob = 3, wait_k = 4, reset = 0, computed with the closed forms of `a20/history.py` (not from a CSV). Source: `a20/history.py (closed forms)`.
- `plots/fig6_exec_var_mechanism.png`: Mechanism commit delay at reduced vs exact execution times (scenarios committing in both), and the number of scenarios where some job is missed at reduced but met at exact times. Plain fixed priority had 0 such jobs. Source: `results/exec_var.csv`.
