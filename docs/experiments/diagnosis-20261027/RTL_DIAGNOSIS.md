# RTL fairness and Heavy diagnosis

> Public synthesis: [DIAGNOSIS_SUMMARY.md](DIAGNOSIS_SUMMARY.md). This
> generated table is relabeled to public policy names; the raw JSON remains
> unchanged for provenance. Use the public summary for comparisons and claim
> boundaries.

- Source: `C:\Users\jay92\Documents\Coding Space\CXL\cxl-scheduler\.setup-logs\implementation\revision-20261024\power-index\final498-20261027\snapshot\analysis\analysis.json`
- SHA-256: `89170cfbe0bb449c25ebbe782203b1695550b7b6bb9e467bae8d6bb00b483061`
- Accepted endpoints: 960
- Scope: scheduler-boundary RTL evidence; no CXL application measurement.

## Cohort summaries

| Policy | Profile | Group | Ready | N/D/W | Heavy src | Seeds | Raw Jain | Active Jain | Sparse Jain | Heavy fire/ready | Heavy share | Max wall gap |
|---|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| CGOF (2:1) | trained-A | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.080145 | 0.080145 | 0.998321 | 0.882560 | 0.882560 | 10 |
| CGOF (2:1) | trained-A | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139748 | 0.139748 | 0.999210 | 0.945540 | 0.945540 | 7 |
| CGOF (2:1) | trained-A | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.261770 | 0.261770 | 0.999357 | 0.977170 | 0.977170 | 5 |
| CGOF (2:1) | trained-A | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.261770 | 0.261770 | 0.999357 | 0.977170 | 0.977170 | 5 |
| CGOF (2:1) | trained-A | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.265837 | 0.265837 | 0.999357 | 0.969596 | 0.969596 | 10 |
| CGOF (2:1) | trained-A | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.265855 | 0.265855 | 0.999357 | 0.969563 | 0.969563 | 20 |
| CGOF (2:1) | trained-A | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.080113 | 0.080113 | 0.998948 | 0.882740 | 0.882740 | 10 |
| CGOF (2:1) | trained-A | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139818 | 0.139818 | 0.999640 | 0.945300 | 0.945300 | 7 |
| CGOF (2:1) | trained-A | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.262106 | 0.262106 | 0.999391 | 0.976540 | 0.976540 | 5 |
| CGOF (2:1) | trained-A | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.262106 | 0.262106 | 0.999391 | 0.976540 | 0.976540 | 5 |
| CGOF (2:1) | trained-A | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266313 | 0.266313 | 0.999391 | 0.968720 | 0.968720 | 12 |
| CGOF (2:1) | trained-A | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266311 | 0.266311 | 0.999391 | 0.968723 | 0.968723 | 20 |
| CGOF (2:1) | trained-A | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.079873 | 0.079873 | 0.998196 | 0.884080 | 0.884080 | 10 |
| CGOF (2:1) | trained-A | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139581 | 0.139581 | 0.998357 | 0.946110 | 0.946110 | 7 |
| CGOF (2:1) | trained-A | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.262420 | 0.262420 | 0.999526 | 0.975950 | 0.975950 | 4 |
| CGOF (2:1) | trained-A | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.262420 | 0.262420 | 0.999526 | 0.975950 | 0.975950 | 4 |
| CGOF (2:1) | trained-A | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266715 | 0.266715 | 0.999526 | 0.967982 | 0.967982 | 10 |
| CGOF (2:1) | trained-A | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266739 | 0.266739 | 0.999526 | 0.967937 | 0.967937 | 20 |
| CGOF (2:1) | trained-A | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.080217 | 0.080217 | 0.999248 | 0.882160 | 0.882160 | 11 |
| CGOF (2:1) | trained-A | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.140088 | 0.140088 | 0.998994 | 0.944380 | 0.944380 | 7 |
| CGOF (2:1) | trained-A | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.262106 | 0.262106 | 0.999162 | 0.976540 | 0.976540 | 5 |
| CGOF (2:1) | trained-A | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.262106 | 0.262106 | 0.999162 | 0.976540 | 0.976540 | 5 |
| CGOF (2:1) | trained-A | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266264 | 0.266264 | 0.999162 | 0.968809 | 0.968809 | 11 |
| CGOF (2:1) | trained-A | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266311 | 0.266311 | 0.999162 | 0.968723 | 0.968723 | 23 |
| CGOF (2:1) | trained-A | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.079941 | 0.079941 | 0.997957 | 0.883700 | 0.883700 | 10 |
| CGOF (2:1) | trained-A | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139359 | 0.139359 | 0.998641 | 0.946870 | 0.946870 | 7 |
| CGOF (2:1) | trained-A | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.261632 | 0.261632 | 0.999585 | 0.977430 | 0.977430 | 5 |
| CGOF (2:1) | trained-A | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.261632 | 0.261632 | 0.999585 | 0.977430 | 0.977430 | 5 |
| CGOF (2:1) | trained-A | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.265629 | 0.265629 | 0.999585 | 0.969980 | 0.969980 | 13 |
| CGOF (2:1) | trained-A | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.265667 | 0.265667 | 0.999585 | 0.969910 | 0.969910 | 20 |
| CGOF (2:1) | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262329 | 0.262329 | 0.999088 | 0.976120 | 0.976120 | 5 |
| CGOF (2:1) | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262260 | 0.262260 | 0.999857 | 0.976250 | 0.976250 | 6 |
| CGOF (2:1) | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.261989 | 0.261989 | 0.999892 | 0.976760 | 0.976760 | 5 |
| CGOF (2:1) | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.261670 | 0.261670 | 0.999976 | 0.977360 | 0.977360 | 5 |
| CGOF (2:1) | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262255 | 0.262255 | 0.999932 | 0.976260 | 0.976260 | 6 |
| CGOF (2:1) | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262239 | 0.262239 | 0.998729 | 0.976290 | 0.976290 | 5 |
| CGOF (2:1) | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262031 | 0.262031 | 0.999224 | 0.976680 | 0.976680 | 5 |
| CGOF (2:1) | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262084 | 0.262084 | 0.999569 | 0.976580 | 0.976580 | 5 |
| CGOF (2:1) | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262010 | 0.262010 | 0.999280 | 0.976720 | 0.976720 | 5 |
| CGOF (2:1) | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.261723 | 0.261723 | 0.999940 | 0.977260 | 0.977260 | 5 |
| CGOF (2:1) | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262036 | 0.262036 | 0.999953 | 0.976670 | 0.976670 | 5 |
| CGOF (2:1) | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262186 | 0.262186 | 0.999695 | 0.976390 | 0.976390 | 5 |
| CGOF (2:1) | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.261824 | 0.261824 | 0.999798 | 0.977070 | 0.977070 | 5 |
| CGOF (2:1) | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.261866 | 0.261866 | 0.998804 | 0.976990 | 0.976990 | 5 |
| CGOF (2:1) | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262010 | 0.262010 | 0.999388 | 0.976720 | 0.976720 | 5 |
| CGOF (2:1) | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262457 | 0.262457 | 0.998488 | 0.975880 | 0.975880 | 5 |
| CGOF (2:1) | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.261765 | 0.261765 | 0.998490 | 0.977180 | 0.977180 | 6 |
| CGOF (2:1) | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262212 | 0.262212 | 0.999271 | 0.976340 | 0.976340 | 5 |
| CGOF (2:1) | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262393 | 0.262393 | 0.999555 | 0.976000 | 0.976000 | 5 |
| CGOF (2:1) | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262340 | 0.262340 | 0.998789 | 0.976100 | 0.976100 | 5 |
| CGOF (2:1) | trained-B | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.080100 | 0.080100 | 1.000000 | 0.882812 | 0.882812 | 11 |
| CGOF (2:1) | trained-B | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139814 | 0.139814 | 1.000000 | 0.945312 | 0.945312 | 11 |
| CGOF (2:1) | trained-B | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| CGOF (2:1) | trained-B | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| CGOF (2:1) | trained-B | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266305 | 0.266305 | 0.999997 | 0.968734 | 0.968734 | 19 |
| CGOF (2:1) | trained-B | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266297 | 0.266297 | 1.000000 | 0.968750 | 0.968750 | 27 |
| CGOF (2:1) | trained-B | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.080100 | 0.080100 | 1.000000 | 0.882812 | 0.882812 | 11 |
| CGOF (2:1) | trained-B | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139814 | 0.139814 | 1.000000 | 0.945312 | 0.945312 | 11 |
| CGOF (2:1) | trained-B | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| CGOF (2:1) | trained-B | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| CGOF (2:1) | trained-B | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266333 | 0.266333 | 1.000000 | 0.968683 | 0.968683 | 20 |
| CGOF (2:1) | trained-B | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266297 | 0.266297 | 1.000000 | 0.968750 | 0.968750 | 27 |
| CGOF (2:1) | trained-B | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.080100 | 0.080100 | 1.000000 | 0.882812 | 0.882812 | 11 |
| CGOF (2:1) | trained-B | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139814 | 0.139814 | 1.000000 | 0.945312 | 0.945312 | 11 |
| CGOF (2:1) | trained-B | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| CGOF (2:1) | trained-B | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| CGOF (2:1) | trained-B | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266260 | 0.266260 | 1.000000 | 0.968817 | 0.968817 | 20 |
| CGOF (2:1) | trained-B | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266297 | 0.266297 | 1.000000 | 0.968750 | 0.968750 | 27 |
| CGOF (2:1) | trained-B | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.080100 | 0.080100 | 1.000000 | 0.882812 | 0.882812 | 11 |
| CGOF (2:1) | trained-B | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139814 | 0.139814 | 1.000000 | 0.945312 | 0.945312 | 11 |
| CGOF (2:1) | trained-B | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| CGOF (2:1) | trained-B | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| CGOF (2:1) | trained-B | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266342 | 0.266342 | 1.000000 | 0.968667 | 0.968667 | 21 |
| CGOF (2:1) | trained-B | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266297 | 0.266297 | 1.000000 | 0.968750 | 0.968750 | 25 |
| CGOF (2:1) | trained-B | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.080100 | 0.080100 | 1.000000 | 0.882812 | 0.882812 | 11 |
| CGOF (2:1) | trained-B | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139814 | 0.139814 | 1.000000 | 0.945312 | 0.945312 | 11 |
| CGOF (2:1) | trained-B | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| CGOF (2:1) | trained-B | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| CGOF (2:1) | trained-B | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266284 | 0.266284 | 1.000000 | 0.968774 | 0.968774 | 20 |
| CGOF (2:1) | trained-B | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266297 | 0.266297 | 1.000000 | 0.968750 | 0.968750 | 25 |
| CGOF (2:1) | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| CGOF (2:1) | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| CGOF (2:1) | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| CGOF (2:1) | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| CGOF (2:1) | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| CGOF (2:1) | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| CGOF (2:1) | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| CGOF (2:1) | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| CGOF (2:1) | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| CGOF (2:1) | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| CGOF (2:1) | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| CGOF (2:1) | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| CGOF (2:1) | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| CGOF (2:1) | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| CGOF (2:1) | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| CGOF (2:1) | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| CGOF (2:1) | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| CGOF (2:1) | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| CGOF (2:1) | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| CGOF (2:1) | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262062 | 0.262062 | 0.999987 | 0.976621 | 0.976621 | 11 |
| BLISS | trained-A | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.080147 | 0.080147 | 0.998330 | 0.882550 | 0.882550 | 7 |
| BLISS | trained-A | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139751 | 0.139751 | 0.999226 | 0.945530 | 0.945530 | 6 |
| BLISS | trained-A | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.261776 | 0.261776 | 0.999377 | 0.977160 | 0.977160 | 5 |
| BLISS | trained-A | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.261776 | 0.261776 | 0.999377 | 0.977160 | 0.977160 | 5 |
| BLISS | trained-A | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.265845 | 0.265845 | 0.999377 | 0.969583 | 0.969583 | 10 |
| BLISS | trained-A | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.265862 | 0.265862 | 0.999377 | 0.969550 | 0.969550 | 20 |
| BLISS | trained-A | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.080115 | 0.080115 | 0.998955 | 0.882730 | 0.882730 | 7 |
| BLISS | trained-A | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139818 | 0.139818 | 0.999640 | 0.945300 | 0.945300 | 5 |
| BLISS | trained-A | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.262106 | 0.262106 | 0.999391 | 0.976540 | 0.976540 | 4 |
| BLISS | trained-A | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.262106 | 0.262106 | 0.999391 | 0.976540 | 0.976540 | 4 |
| BLISS | trained-A | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266313 | 0.266313 | 0.999391 | 0.968720 | 0.968720 | 9 |
| BLISS | trained-A | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266311 | 0.266311 | 0.999391 | 0.968723 | 0.968723 | 20 |
| BLISS | trained-A | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.079873 | 0.079873 | 0.998196 | 0.884080 | 0.884080 | 8 |
| BLISS | trained-A | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139581 | 0.139581 | 0.998357 | 0.946110 | 0.946110 | 6 |
| BLISS | trained-A | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.262420 | 0.262420 | 0.999526 | 0.975950 | 0.975950 | 4 |
| BLISS | trained-A | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.262420 | 0.262420 | 0.999526 | 0.975950 | 0.975950 | 4 |
| BLISS | trained-A | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266715 | 0.266715 | 0.999526 | 0.967982 | 0.967982 | 10 |
| BLISS | trained-A | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266739 | 0.266739 | 0.999526 | 0.967937 | 0.967937 | 21 |
| BLISS | trained-A | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.080219 | 0.080219 | 0.999247 | 0.882150 | 0.882150 | 8 |
| BLISS | trained-A | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.140088 | 0.140088 | 0.998994 | 0.944380 | 0.944380 | 5 |
| BLISS | trained-A | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.262106 | 0.262106 | 0.999162 | 0.976540 | 0.976540 | 4 |
| BLISS | trained-A | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.262106 | 0.262106 | 0.999162 | 0.976540 | 0.976540 | 4 |
| BLISS | trained-A | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266264 | 0.266264 | 0.999162 | 0.968809 | 0.968809 | 10 |
| BLISS | trained-A | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266311 | 0.266311 | 0.999162 | 0.968723 | 0.968723 | 20 |
| BLISS | trained-A | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.079941 | 0.079941 | 0.997957 | 0.883700 | 0.883700 | 10 |
| BLISS | trained-A | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139359 | 0.139359 | 0.998641 | 0.946870 | 0.946870 | 6 |
| BLISS | trained-A | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.261632 | 0.261632 | 0.999585 | 0.977430 | 0.977430 | 4 |
| BLISS | trained-A | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.261632 | 0.261632 | 0.999585 | 0.977430 | 0.977430 | 4 |
| BLISS | trained-A | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.265629 | 0.265629 | 0.999585 | 0.969980 | 0.969980 | 10 |
| BLISS | trained-A | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.265667 | 0.265667 | 0.999585 | 0.969910 | 0.969910 | 20 |
| BLISS | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262329 | 0.262329 | 0.999088 | 0.976120 | 0.976120 | 4 |
| BLISS | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262255 | 0.262255 | 0.999871 | 0.976260 | 0.976260 | 4 |
| BLISS | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.261989 | 0.261989 | 0.999892 | 0.976760 | 0.976760 | 4 |
| BLISS | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.261670 | 0.261670 | 0.999976 | 0.977360 | 0.977360 | 4 |
| BLISS | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262255 | 0.262255 | 0.999932 | 0.976260 | 0.976260 | 6 |
| BLISS | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262239 | 0.262239 | 0.998729 | 0.976290 | 0.976290 | 4 |
| BLISS | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262031 | 0.262031 | 0.999224 | 0.976680 | 0.976680 | 4 |
| BLISS | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262084 | 0.262084 | 0.999569 | 0.976580 | 0.976580 | 4 |
| BLISS | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262015 | 0.262015 | 0.999308 | 0.976710 | 0.976710 | 4 |
| BLISS | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.261723 | 0.261723 | 0.999940 | 0.977260 | 0.977260 | 4 |
| BLISS | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262036 | 0.262036 | 0.999953 | 0.976670 | 0.976670 | 4 |
| BLISS | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262186 | 0.262186 | 0.999695 | 0.976390 | 0.976390 | 4 |
| BLISS | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.261824 | 0.261824 | 0.999798 | 0.977070 | 0.977070 | 4 |
| BLISS | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.261866 | 0.261866 | 0.998804 | 0.976990 | 0.976990 | 4 |
| BLISS | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262010 | 0.262010 | 0.999388 | 0.976720 | 0.976720 | 4 |
| BLISS | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262457 | 0.262457 | 0.998488 | 0.975880 | 0.975880 | 4 |
| BLISS | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.261765 | 0.261765 | 0.998490 | 0.977180 | 0.977180 | 3 |
| BLISS | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262212 | 0.262212 | 0.999271 | 0.976340 | 0.976340 | 4 |
| BLISS | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262393 | 0.262393 | 0.999555 | 0.976000 | 0.976000 | 4 |
| BLISS | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262340 | 0.262340 | 0.998789 | 0.976100 | 0.976100 | 5 |
| BLISS | trained-B | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.080088 | 0.080088 | 0.999995 | 0.882881 | 0.882881 | 25 |
| BLISS | trained-B | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139794 | 0.139794 | 0.999991 | 0.945381 | 0.945381 | 17 |
| BLISS | trained-B | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.262069 | 0.262069 | 0.999989 | 0.976608 | 0.976608 | 17 |
| BLISS | trained-B | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.262057 | 0.262057 | 0.999983 | 0.976631 | 0.976631 | 17 |
| BLISS | trained-B | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266270 | 0.266270 | 0.999978 | 0.968799 | 0.968799 | 20 |
| BLISS | trained-B | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266247 | 0.266247 | 0.999983 | 0.968841 | 0.968841 | 25 |
| BLISS | trained-B | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.080100 | 0.080100 | 1.000000 | 0.882812 | 0.882812 | 25 |
| BLISS | trained-B | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139814 | 0.139814 | 1.000000 | 0.945312 | 0.945312 | 19 |
| BLISS | trained-B | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 7 |
| BLISS | trained-B | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 7 |
| BLISS | trained-B | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266333 | 0.266333 | 1.000000 | 0.968683 | 0.968683 | 20 |
| BLISS | trained-B | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266297 | 0.266297 | 1.000000 | 0.968750 | 0.968750 | 25 |
| BLISS | trained-B | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.080100 | 0.080100 | 1.000000 | 0.882812 | 0.882812 | 23 |
| BLISS | trained-B | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139814 | 0.139814 | 1.000000 | 0.945312 | 0.945312 | 17 |
| BLISS | trained-B | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 10 |
| BLISS | trained-B | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 9 |
| BLISS | trained-B | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266260 | 0.266260 | 1.000000 | 0.968817 | 0.968817 | 17 |
| BLISS | trained-B | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266297 | 0.266297 | 1.000000 | 0.968750 | 0.968750 | 25 |
| BLISS | trained-B | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.080100 | 0.080100 | 1.000000 | 0.882812 | 0.882812 | 23 |
| BLISS | trained-B | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139814 | 0.139814 | 1.000000 | 0.945312 | 0.945312 | 17 |
| BLISS | trained-B | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 10 |
| BLISS | trained-B | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 7 |
| BLISS | trained-B | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266342 | 0.266342 | 1.000000 | 0.968667 | 0.968667 | 17 |
| BLISS | trained-B | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266297 | 0.266297 | 1.000000 | 0.968750 | 0.968750 | 23 |
| BLISS | trained-B | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.080100 | 0.080100 | 1.000000 | 0.882812 | 0.882812 | 25 |
| BLISS | trained-B | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139814 | 0.139814 | 1.000000 | 0.945312 | 0.945312 | 25 |
| BLISS | trained-B | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 7 |
| BLISS | trained-B | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 8 |
| BLISS | trained-B | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266284 | 0.266284 | 1.000000 | 0.968774 | 0.968774 | 14 |
| BLISS | trained-B | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266297 | 0.266297 | 1.000000 | 0.968750 | 0.968750 | 23 |
| BLISS | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 8 |
| BLISS | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 7 |
| BLISS | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 10 |
| BLISS | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 7 |
| BLISS | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 13 |
| BLISS | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 7 |
| BLISS | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 8 |
| BLISS | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 9 |
| BLISS | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 7 |
| BLISS | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 9 |
| BLISS | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 7 |
| BLISS | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 17 |
| BLISS | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 7 |
| BLISS | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 7 |
| BLISS | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 9 |
| BLISS | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 13 |
| BLISS | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 8 |
| BLISS | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 8 |
| BLISS | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 7 |
| BLISS | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262052 | 0.262052 | 0.999978 | 0.976641 | 0.976641 | 9 |
| CGOF (2:1) | trained-A | insight-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.265845 | 0.265845 | 0.999377 | 0.969583 | 0.969583 | 10 |
| CGOF (2:1) | trained-A | insight-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.265862 | 0.265862 | 0.999377 | 0.969550 | 0.969550 | 20 |
| CGOF (2:1) | trained-A | insight-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266313 | 0.266313 | 0.999391 | 0.968720 | 0.968720 | 9 |
| CGOF (2:1) | trained-A | insight-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266311 | 0.266311 | 0.999391 | 0.968723 | 0.968723 | 20 |
| CGOF (2:1) | trained-A | insight-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266715 | 0.266715 | 0.999526 | 0.967982 | 0.967982 | 10 |
| CGOF (2:1) | trained-A | insight-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266739 | 0.266739 | 0.999526 | 0.967937 | 0.967937 | 20 |
| CGOF (2:1) | trained-A | insight-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266264 | 0.266264 | 0.999162 | 0.968809 | 0.968809 | 10 |
| CGOF (2:1) | trained-A | insight-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266311 | 0.266311 | 0.999162 | 0.968723 | 0.968723 | 20 |
| CGOF (2:1) | trained-A | insight-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.265629 | 0.265629 | 0.999585 | 0.969980 | 0.969980 | 10 |
| CGOF (2:1) | trained-A | insight-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.265667 | 0.265667 | 0.999585 | 0.969910 | 0.969910 | 20 |
| CGOF (2:1) | trained-A | insight-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262329 | 0.262329 | 0.999088 | 0.976120 | 0.976120 | 4 |
| CGOF (2:1) | trained-A | insight-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262255 | 0.262255 | 0.999871 | 0.976260 | 0.976260 | 4 |
| CGOF (2:1) | trained-A | insight-confirmation | always | 4/16/5000000 | 0 | 1 | 0.261989 | 0.261989 | 0.999892 | 0.976760 | 0.976760 | 4 |
| CGOF (2:1) | trained-A | insight-confirmation | always | 4/16/5000000 | 0 | 1 | 0.261670 | 0.261670 | 0.999976 | 0.977360 | 0.977360 | 4 |
| CGOF (2:1) | trained-A | insight-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262255 | 0.262255 | 0.999932 | 0.976260 | 0.976260 | 4 |
| CGOF (2:1) | trained-A | insight-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262239 | 0.262239 | 0.998729 | 0.976290 | 0.976290 | 4 |
| CGOF (2:1) | trained-A | insight-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262031 | 0.262031 | 0.999224 | 0.976680 | 0.976680 | 4 |
| CGOF (2:1) | trained-A | insight-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262084 | 0.262084 | 0.999569 | 0.976580 | 0.976580 | 4 |
| CGOF (2:1) | trained-A | insight-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262015 | 0.262015 | 0.999308 | 0.976710 | 0.976710 | 4 |
| CGOF (2:1) | trained-A | insight-confirmation | always | 4/16/5000000 | 0 | 1 | 0.261723 | 0.261723 | 0.999940 | 0.977260 | 0.977260 | 4 |
| CGOF (2:1) | trained-A | insight-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262036 | 0.262036 | 0.999953 | 0.976670 | 0.976670 | 4 |
| CGOF (2:1) | trained-A | insight-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262186 | 0.262186 | 0.999695 | 0.976390 | 0.976390 | 4 |
| CGOF (2:1) | trained-A | insight-confirmation | always | 4/16/5000000 | 0 | 1 | 0.261824 | 0.261824 | 0.999798 | 0.977070 | 0.977070 | 4 |
| CGOF (2:1) | trained-A | insight-confirmation | always | 4/16/5000000 | 0 | 1 | 0.261866 | 0.261866 | 0.998804 | 0.976990 | 0.976990 | 4 |
| CGOF (2:1) | trained-A | insight-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262010 | 0.262010 | 0.999388 | 0.976720 | 0.976720 | 4 |
| CGOF (2:1) | trained-A | insight-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262457 | 0.262457 | 0.998488 | 0.975880 | 0.975880 | 4 |
| CGOF (2:1) | trained-A | insight-confirmation | always | 4/16/5000000 | 0 | 1 | 0.261765 | 0.261765 | 0.998490 | 0.977180 | 0.977180 | 3 |
| CGOF (2:1) | trained-A | insight-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262212 | 0.262212 | 0.999271 | 0.976340 | 0.976340 | 4 |
| CGOF (2:1) | trained-A | insight-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262393 | 0.262393 | 0.999555 | 0.976000 | 0.976000 | 4 |
| CGOF (2:1) | trained-A | insight-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262340 | 0.262340 | 0.998789 | 0.976100 | 0.976100 | 5 |
| CGOF (2:1) | trained-B | insight-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266327 | 0.266327 | 1.000000 | 0.968695 | 0.968695 | 10 |
| CGOF (2:1) | trained-B | insight-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266297 | 0.266297 | 1.000000 | 0.968750 | 0.968750 | 21 |
| CGOF (2:1) | trained-B | insight-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266333 | 0.266333 | 1.000000 | 0.968683 | 0.968683 | 13 |
| CGOF (2:1) | trained-B | insight-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266297 | 0.266297 | 1.000000 | 0.968750 | 0.968750 | 21 |
| CGOF (2:1) | trained-B | insight-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266260 | 0.266260 | 1.000000 | 0.968817 | 0.968817 | 13 |
| CGOF (2:1) | trained-B | insight-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266297 | 0.266297 | 1.000000 | 0.968750 | 0.968750 | 21 |
| CGOF (2:1) | trained-B | insight-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266342 | 0.266342 | 1.000000 | 0.968667 | 0.968667 | 10 |
| CGOF (2:1) | trained-B | insight-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266297 | 0.266297 | 1.000000 | 0.968750 | 0.968750 | 21 |
| CGOF (2:1) | trained-B | insight-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266284 | 0.266284 | 1.000000 | 0.968774 | 0.968774 | 13 |
| CGOF (2:1) | trained-B | insight-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266297 | 0.266297 | 1.000000 | 0.968750 | 0.968750 | 21 |
| CGOF (2:1) | trained-B | insight-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 5 |
| CGOF (2:1) | trained-B | insight-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 5 |
| CGOF (2:1) | trained-B | insight-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 5 |
| CGOF (2:1) | trained-B | insight-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 5 |
| CGOF (2:1) | trained-B | insight-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 5 |
| CGOF (2:1) | trained-B | insight-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 5 |
| CGOF (2:1) | trained-B | insight-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 5 |
| CGOF (2:1) | trained-B | insight-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 5 |
| CGOF (2:1) | trained-B | insight-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 5 |
| CGOF (2:1) | trained-B | insight-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 5 |
| CGOF (2:1) | trained-B | insight-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 7 |
| CGOF (2:1) | trained-B | insight-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 5 |
| CGOF (2:1) | trained-B | insight-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 5 |
| CGOF (2:1) | trained-B | insight-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 5 |
| CGOF (2:1) | trained-B | insight-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 5 |
| CGOF (2:1) | trained-B | insight-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 5 |
| CGOF (2:1) | trained-B | insight-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 5 |
| CGOF (2:1) | trained-B | insight-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 5 |
| CGOF (2:1) | trained-B | insight-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 5 |
| CGOF (2:1) | trained-B | insight-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262073 | 0.262073 | 0.999994 | 0.976602 | 0.976602 | 5 |
| FCFS | trained-A | depth | always | 4/16/5000000 | 0 | 1 | 0.261776 | 0.261776 | 0.999369 | 0.977160 | 0.977160 | 3 |
| FCFS | trained-A | depth | always | 4/32/5000000 | 0 | 1 | 0.261770 | 0.261770 | 0.999357 | 0.977170 | 0.977170 | 3 |
| FCFS | trained-A | depth | always | 4/8/5000000 | 0 | 1 | 0.261770 | 0.261770 | 0.999357 | 0.977170 | 0.977170 | 3 |
| FCFS | trained-A | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.080142 | 0.080142 | 0.998301 | 0.882580 | 0.882580 | 5 |
| FCFS | trained-A | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139751 | 0.139751 | 0.999223 | 0.945530 | 0.945530 | 4 |
| FCFS | trained-A | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.261776 | 0.261776 | 0.999369 | 0.977160 | 0.977160 | 3 |
| FCFS | trained-A | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.261776 | 0.261776 | 0.999369 | 0.977160 | 0.977160 | 3 |
| FCFS | trained-A | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.265837 | 0.265837 | 0.999357 | 0.969596 | 0.969596 | 9 |
| FCFS | trained-A | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.265862 | 0.265862 | 0.999369 | 0.969550 | 0.969550 | 19 |
| FCFS | trained-A | depth | always | 4/16/5000000 | 0 | 1 | 0.262100 | 0.262100 | 0.999379 | 0.976550 | 0.976550 | 3 |
| FCFS | trained-A | depth | always | 4/32/5000000 | 0 | 1 | 0.262100 | 0.262100 | 0.999379 | 0.976550 | 0.976550 | 3 |
| FCFS | trained-A | depth | always | 4/8/5000000 | 0 | 1 | 0.262106 | 0.262106 | 0.999391 | 0.976540 | 0.976540 | 3 |
| FCFS | trained-A | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.080111 | 0.080111 | 0.998941 | 0.882750 | 0.882750 | 4 |
| FCFS | trained-A | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139812 | 0.139812 | 0.999634 | 0.945320 | 0.945320 | 4 |
| FCFS | trained-A | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.262100 | 0.262100 | 0.999379 | 0.976550 | 0.976550 | 3 |
| FCFS | trained-A | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.262100 | 0.262100 | 0.999379 | 0.976550 | 0.976550 | 3 |
| FCFS | trained-A | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266306 | 0.266306 | 0.999379 | 0.968733 | 0.968733 | 14 |
| FCFS | trained-A | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266304 | 0.266304 | 0.999379 | 0.968737 | 0.968737 | 19 |
| FCFS | trained-A | depth | always | 4/16/5000000 | 0 | 1 | 0.262420 | 0.262420 | 0.999526 | 0.975950 | 0.975950 | 3 |
| FCFS | trained-A | depth | always | 4/32/5000000 | 0 | 1 | 0.262420 | 0.262420 | 0.999526 | 0.975950 | 0.975950 | 3 |
| FCFS | trained-A | depth | always | 4/8/5000000 | 0 | 1 | 0.262420 | 0.262420 | 0.999526 | 0.975950 | 0.975950 | 3 |
| FCFS | trained-A | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.079866 | 0.079866 | 0.998168 | 0.884120 | 0.884120 | 5 |
| FCFS | trained-A | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139575 | 0.139575 | 0.998338 | 0.946130 | 0.946130 | 4 |
| FCFS | trained-A | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.262420 | 0.262420 | 0.999526 | 0.975950 | 0.975950 | 3 |
| FCFS | trained-A | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.262420 | 0.262420 | 0.999526 | 0.975950 | 0.975950 | 3 |
| FCFS | trained-A | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266715 | 0.266715 | 0.999526 | 0.967982 | 0.967982 | 8 |
| FCFS | trained-A | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266739 | 0.266739 | 0.999526 | 0.967937 | 0.967937 | 19 |
| FCFS | trained-A | depth | always | 4/16/5000000 | 0 | 1 | 0.262106 | 0.262106 | 0.999162 | 0.976540 | 0.976540 | 3 |
| FCFS | trained-A | depth | always | 4/32/5000000 | 0 | 1 | 0.262106 | 0.262106 | 0.999162 | 0.976540 | 0.976540 | 3 |
| FCFS | trained-A | depth | always | 4/8/5000000 | 0 | 1 | 0.262106 | 0.262106 | 0.999162 | 0.976540 | 0.976540 | 3 |
| FCFS | trained-A | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.080216 | 0.080216 | 0.999243 | 0.882170 | 0.882170 | 4 |
| FCFS | trained-A | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.140085 | 0.140085 | 0.998993 | 0.944390 | 0.944390 | 4 |
| FCFS | trained-A | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.262106 | 0.262106 | 0.999162 | 0.976540 | 0.976540 | 3 |
| FCFS | trained-A | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.262106 | 0.262106 | 0.999162 | 0.976540 | 0.976540 | 3 |
| FCFS | trained-A | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266264 | 0.266264 | 0.999162 | 0.968809 | 0.968809 | 9 |
| FCFS | trained-A | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266311 | 0.266311 | 0.999162 | 0.968723 | 0.968723 | 19 |
| FCFS | trained-A | depth | always | 4/16/5000000 | 0 | 1 | 0.261627 | 0.261627 | 0.999604 | 0.977440 | 0.977440 | 3 |
| FCFS | trained-A | depth | always | 4/32/5000000 | 0 | 1 | 0.261627 | 0.261627 | 0.999604 | 0.977440 | 0.977440 | 3 |
| FCFS | trained-A | depth | always | 4/8/5000000 | 0 | 1 | 0.261632 | 0.261632 | 0.999585 | 0.977430 | 0.977430 | 3 |
| FCFS | trained-A | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.079935 | 0.079935 | 0.997966 | 0.883730 | 0.883730 | 5 |
| FCFS | trained-A | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139356 | 0.139356 | 0.998646 | 0.946880 | 0.946880 | 3 |
| FCFS | trained-A | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.261627 | 0.261627 | 0.999604 | 0.977440 | 0.977440 | 3 |
| FCFS | trained-A | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.261627 | 0.261627 | 0.999604 | 0.977440 | 0.977440 | 3 |
| FCFS | trained-A | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.265622 | 0.265622 | 0.999604 | 0.969994 | 0.969994 | 10 |
| FCFS | trained-A | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.265660 | 0.265660 | 0.999604 | 0.969923 | 0.969923 | 18 |
| FCFS | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262329 | 0.262329 | 0.999088 | 0.976120 | 0.976120 | 3 |
| FCFS | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262260 | 0.262260 | 0.999857 | 0.976250 | 0.976250 | 4 |
| FCFS | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.261989 | 0.261989 | 0.999889 | 0.976760 | 0.976760 | 3 |
| FCFS | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.261670 | 0.261670 | 0.999976 | 0.977360 | 0.977360 | 3 |
| FCFS | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262255 | 0.262255 | 0.999932 | 0.976260 | 0.976260 | 3 |
| FCFS | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262244 | 0.262244 | 0.998728 | 0.976280 | 0.976280 | 3 |
| FCFS | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262031 | 0.262031 | 0.999224 | 0.976680 | 0.976680 | 3 |
| FCFS | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262084 | 0.262084 | 0.999569 | 0.976580 | 0.976580 | 3 |
| FCFS | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262010 | 0.262010 | 0.999280 | 0.976720 | 0.976720 | 3 |
| FCFS | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.261723 | 0.261723 | 0.999940 | 0.977260 | 0.977260 | 4 |
| FCFS | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262036 | 0.262036 | 0.999953 | 0.976670 | 0.976670 | 3 |
| FCFS | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262186 | 0.262186 | 0.999695 | 0.976390 | 0.976390 | 3 |
| FCFS | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.261840 | 0.261840 | 0.999806 | 0.977040 | 0.977040 | 3 |
| FCFS | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.261871 | 0.261871 | 0.998767 | 0.976980 | 0.976980 | 3 |
| FCFS | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262004 | 0.262004 | 0.999413 | 0.976730 | 0.976730 | 3 |
| FCFS | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262457 | 0.262457 | 0.998488 | 0.975880 | 0.975880 | 3 |
| FCFS | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.261765 | 0.261765 | 0.998490 | 0.977180 | 0.977180 | 3 |
| FCFS | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262212 | 0.262212 | 0.999271 | 0.976340 | 0.976340 | 3 |
| FCFS | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262393 | 0.262393 | 0.999555 | 0.976000 | 0.976000 | 3 |
| FCFS | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262340 | 0.262340 | 0.998789 | 0.976100 | 0.976100 | 3 |
| FCFS | trained-B | depth | always | 4/16/5000000 | 0 | 1 | 0.262057 | 0.262057 | 0.999983 | 0.976631 | 0.976631 | 4 |
| FCFS | trained-B | depth | always | 4/32/5000000 | 0 | 1 | 0.262052 | 0.262052 | 0.999978 | 0.976641 | 0.976641 | 5 |
| FCFS | trained-B | depth | always | 4/8/5000000 | 0 | 1 | 0.262078 | 0.262078 | 0.999997 | 0.976592 | 0.976592 | 3 |
| FCFS | trained-B | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.080088 | 0.080088 | 0.999995 | 0.882881 | 0.882881 | 8 |
| FCFS | trained-B | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139794 | 0.139794 | 0.999991 | 0.945381 | 0.945381 | 7 |
| FCFS | trained-B | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.262069 | 0.262069 | 0.999989 | 0.976608 | 0.976608 | 4 |
| FCFS | trained-B | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.262057 | 0.262057 | 0.999983 | 0.976631 | 0.976631 | 4 |
| FCFS | trained-B | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266270 | 0.266270 | 0.999978 | 0.968799 | 0.968799 | 12 |
| FCFS | trained-B | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266247 | 0.266247 | 0.999983 | 0.968841 | 0.968841 | 25 |
| FCFS | trained-B | depth | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 4 |
| FCFS | trained-B | depth | always | 4/32/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 4 |
| FCFS | trained-B | depth | always | 4/8/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 3 |
| FCFS | trained-B | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.080100 | 0.080100 | 1.000000 | 0.882812 | 0.882812 | 14 |
| FCFS | trained-B | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139814 | 0.139814 | 1.000000 | 0.945312 | 0.945312 | 5 |
| FCFS | trained-B | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 4 |
| FCFS | trained-B | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 4 |
| FCFS | trained-B | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266333 | 0.266333 | 1.000000 | 0.968683 | 0.968683 | 10 |
| FCFS | trained-B | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266297 | 0.266297 | 1.000000 | 0.968750 | 0.968750 | 25 |
| FCFS | trained-B | depth | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 3 |
| FCFS | trained-B | depth | always | 4/32/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 3 |
| FCFS | trained-B | depth | always | 4/8/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 5 |
| FCFS | trained-B | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.080100 | 0.080100 | 1.000000 | 0.882812 | 0.882812 | 8 |
| FCFS | trained-B | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139814 | 0.139814 | 1.000000 | 0.945312 | 0.945312 | 6 |
| FCFS | trained-B | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 6 |
| FCFS | trained-B | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 3 |
| FCFS | trained-B | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266260 | 0.266260 | 1.000000 | 0.968817 | 0.968817 | 14 |
| FCFS | trained-B | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266297 | 0.266297 | 1.000000 | 0.968750 | 0.968750 | 19 |
| FCFS | trained-B | depth | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 3 |
| FCFS | trained-B | depth | always | 4/32/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 3 |
| FCFS | trained-B | depth | always | 4/8/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 3 |
| FCFS | trained-B | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.080100 | 0.080100 | 1.000000 | 0.882812 | 0.882812 | 8 |
| FCFS | trained-B | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139814 | 0.139814 | 1.000000 | 0.945312 | 0.945312 | 6 |
| FCFS | trained-B | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 4 |
| FCFS | trained-B | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 3 |
| FCFS | trained-B | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266342 | 0.266342 | 1.000000 | 0.968667 | 0.968667 | 15 |
| FCFS | trained-B | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266297 | 0.266297 | 1.000000 | 0.968750 | 0.968750 | 19 |
| FCFS | trained-B | depth | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 3 |
| FCFS | trained-B | depth | always | 4/32/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 4 |
| FCFS | trained-B | depth | always | 4/8/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 3 |
| FCFS | trained-B | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.080100 | 0.080100 | 1.000000 | 0.882812 | 0.882812 | 13 |
| FCFS | trained-B | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139814 | 0.139814 | 1.000000 | 0.945312 | 0.945312 | 5 |
| FCFS | trained-B | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 4 |
| FCFS | trained-B | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 3 |
| FCFS | trained-B | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266284 | 0.266284 | 1.000000 | 0.968774 | 0.968774 | 11 |
| FCFS | trained-B | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266297 | 0.266297 | 1.000000 | 0.968750 | 0.968750 | 19 |
| FCFS | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 3 |
| FCFS | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 3 |
| FCFS | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 4 |
| FCFS | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 3 |
| FCFS | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 4 |
| FCFS | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 3 |
| FCFS | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 3 |
| FCFS | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 4 |
| FCFS | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 4 |
| FCFS | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 3 |
| FCFS | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 3 |
| FCFS | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 4 |
| FCFS | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 4 |
| FCFS | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 3 |
| FCFS | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 4 |
| FCFS | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 5 |
| FCFS | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 3 |
| FCFS | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 3 |
| FCFS | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 3 |
| FCFS | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262052 | 0.262052 | 0.999978 | 0.976641 | 0.976641 | 4 |
| FAI-inspired | trained-A | depth | always | 4/16/5000000 | 0 | 1 | 0.261776 | 0.261776 | 0.999369 | 0.977160 | 0.977160 | 7 |
| FAI-inspired | trained-A | depth | always | 4/32/5000000 | 0 | 1 | 0.261776 | 0.261776 | 0.999369 | 0.977160 | 0.977160 | 7 |
| FAI-inspired | trained-A | depth | always | 4/8/5000000 | 0 | 1 | 0.261770 | 0.261770 | 0.999357 | 0.977170 | 0.977170 | 6 |
| FAI-inspired | trained-A | high-quota | always | 4/16/5000000 | 0 | 3 | 0.261776 | 0.261776 | 0.999369 | 0.977160 | 0.977160 | 7 |
| FAI-inspired | trained-A | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.080147 | 0.080147 | 0.998328 | 0.882550 | 0.882550 | 11 |
| FAI-inspired | trained-A | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139751 | 0.139751 | 0.999223 | 0.945530 | 0.945530 | 8 |
| FAI-inspired | trained-A | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.261776 | 0.261776 | 0.999369 | 0.977160 | 0.977160 | 7 |
| FAI-inspired | trained-A | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.261776 | 0.261776 | 0.999369 | 0.977160 | 0.977160 | 7 |
| FAI-inspired | trained-A | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.265845 | 0.265845 | 0.999369 | 0.969583 | 0.969583 | 10 |
| FAI-inspired | trained-A | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.265862 | 0.265862 | 0.999369 | 0.969550 | 0.969550 | 22 |
| FAI-inspired | trained-A | depth | always | 4/16/5000000 | 0 | 1 | 0.262106 | 0.262106 | 0.999391 | 0.976540 | 0.976540 | 5 |
| FAI-inspired | trained-A | depth | always | 4/32/5000000 | 0 | 1 | 0.262106 | 0.262106 | 0.999391 | 0.976540 | 0.976540 | 5 |
| FAI-inspired | trained-A | depth | always | 4/8/5000000 | 0 | 1 | 0.262106 | 0.262106 | 0.999391 | 0.976540 | 0.976540 | 5 |
| FAI-inspired | trained-A | high-quota | always | 4/16/5000000 | 0 | 3 | 0.262106 | 0.262106 | 0.999391 | 0.976540 | 0.976540 | 5 |
| FAI-inspired | trained-A | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.080115 | 0.080115 | 0.998945 | 0.882730 | 0.882730 | 9 |
| FAI-inspired | trained-A | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139818 | 0.139818 | 0.999640 | 0.945300 | 0.945300 | 8 |
| FAI-inspired | trained-A | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.262106 | 0.262106 | 0.999391 | 0.976540 | 0.976540 | 5 |
| FAI-inspired | trained-A | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.262106 | 0.262106 | 0.999391 | 0.976540 | 0.976540 | 5 |
| FAI-inspired | trained-A | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266313 | 0.266313 | 0.999391 | 0.968720 | 0.968720 | 10 |
| FAI-inspired | trained-A | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266311 | 0.266311 | 0.999391 | 0.968723 | 0.968723 | 20 |
| FAI-inspired | trained-A | depth | always | 4/16/5000000 | 0 | 1 | 0.262420 | 0.262420 | 0.999526 | 0.975950 | 0.975950 | 5 |
| FAI-inspired | trained-A | depth | always | 4/32/5000000 | 0 | 1 | 0.262420 | 0.262420 | 0.999526 | 0.975950 | 0.975950 | 5 |
| FAI-inspired | trained-A | depth | always | 4/8/5000000 | 0 | 1 | 0.262420 | 0.262420 | 0.999526 | 0.975950 | 0.975950 | 5 |
| FAI-inspired | trained-A | high-quota | always | 4/16/5000000 | 0 | 3 | 0.262420 | 0.262420 | 0.999526 | 0.975950 | 0.975950 | 5 |
| FAI-inspired | trained-A | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.079873 | 0.079873 | 0.998196 | 0.884080 | 0.884080 | 10 |
| FAI-inspired | trained-A | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139581 | 0.139581 | 0.998357 | 0.946110 | 0.946110 | 7 |
| FAI-inspired | trained-A | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.262420 | 0.262420 | 0.999526 | 0.975950 | 0.975950 | 5 |
| FAI-inspired | trained-A | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.262420 | 0.262420 | 0.999526 | 0.975950 | 0.975950 | 5 |
| FAI-inspired | trained-A | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266715 | 0.266715 | 0.999526 | 0.967982 | 0.967982 | 10 |
| FAI-inspired | trained-A | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266739 | 0.266739 | 0.999526 | 0.967937 | 0.967937 | 22 |
| FAI-inspired | trained-A | depth | always | 4/16/5000000 | 0 | 1 | 0.262106 | 0.262106 | 0.999162 | 0.976540 | 0.976540 | 5 |
| FAI-inspired | trained-A | depth | always | 4/32/5000000 | 0 | 1 | 0.262106 | 0.262106 | 0.999162 | 0.976540 | 0.976540 | 5 |
| FAI-inspired | trained-A | depth | always | 4/8/5000000 | 0 | 1 | 0.262106 | 0.262106 | 0.999162 | 0.976540 | 0.976540 | 5 |
| FAI-inspired | trained-A | high-quota | always | 4/16/5000000 | 0 | 3 | 0.262106 | 0.262106 | 0.999162 | 0.976540 | 0.976540 | 5 |
| FAI-inspired | trained-A | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.080217 | 0.080217 | 0.999248 | 0.882160 | 0.882160 | 11 |
| FAI-inspired | trained-A | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.140085 | 0.140085 | 0.998993 | 0.944390 | 0.944390 | 7 |
| FAI-inspired | trained-A | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.262106 | 0.262106 | 0.999162 | 0.976540 | 0.976540 | 5 |
| FAI-inspired | trained-A | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.262106 | 0.262106 | 0.999162 | 0.976540 | 0.976540 | 5 |
| FAI-inspired | trained-A | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266264 | 0.266264 | 0.999162 | 0.968809 | 0.968809 | 11 |
| FAI-inspired | trained-A | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266311 | 0.266311 | 0.999162 | 0.968723 | 0.968723 | 22 |
| FAI-inspired | trained-A | depth | always | 4/16/5000000 | 0 | 1 | 0.261632 | 0.261632 | 0.999585 | 0.977430 | 0.977430 | 5 |
| FAI-inspired | trained-A | depth | always | 4/32/5000000 | 0 | 1 | 0.261632 | 0.261632 | 0.999585 | 0.977430 | 0.977430 | 5 |
| FAI-inspired | trained-A | depth | always | 4/8/5000000 | 0 | 1 | 0.261632 | 0.261632 | 0.999585 | 0.977430 | 0.977430 | 5 |
| FAI-inspired | trained-A | high-quota | always | 4/16/5000000 | 0 | 3 | 0.261632 | 0.261632 | 0.999585 | 0.977430 | 0.977430 | 5 |
| FAI-inspired | trained-A | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.079941 | 0.079941 | 0.997957 | 0.883700 | 0.883700 | 11 |
| FAI-inspired | trained-A | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139359 | 0.139359 | 0.998641 | 0.946870 | 0.946870 | 7 |
| FAI-inspired | trained-A | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.261632 | 0.261632 | 0.999585 | 0.977430 | 0.977430 | 5 |
| FAI-inspired | trained-A | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.261632 | 0.261632 | 0.999585 | 0.977430 | 0.977430 | 5 |
| FAI-inspired | trained-A | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.265622 | 0.265622 | 0.999604 | 0.969994 | 0.969994 | 11 |
| FAI-inspired | trained-A | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.265667 | 0.265667 | 0.999585 | 0.969910 | 0.969910 | 21 |
| FAI-inspired | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262329 | 0.262329 | 0.999088 | 0.976120 | 0.976120 | 5 |
| FAI-inspired | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262260 | 0.262260 | 0.999857 | 0.976250 | 0.976250 | 5 |
| FAI-inspired | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.261994 | 0.261994 | 0.999897 | 0.976750 | 0.976750 | 5 |
| FAI-inspired | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.261670 | 0.261670 | 0.999976 | 0.977360 | 0.977360 | 5 |
| FAI-inspired | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262255 | 0.262255 | 0.999932 | 0.976260 | 0.976260 | 6 |
| FAI-inspired | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262244 | 0.262244 | 0.998728 | 0.976280 | 0.976280 | 5 |
| FAI-inspired | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262031 | 0.262031 | 0.999224 | 0.976680 | 0.976680 | 5 |
| FAI-inspired | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262084 | 0.262084 | 0.999569 | 0.976580 | 0.976580 | 5 |
| FAI-inspired | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262015 | 0.262015 | 0.999308 | 0.976710 | 0.976710 | 5 |
| FAI-inspired | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.261723 | 0.261723 | 0.999940 | 0.977260 | 0.977260 | 5 |
| FAI-inspired | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262036 | 0.262036 | 0.999953 | 0.976670 | 0.976670 | 5 |
| FAI-inspired | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262186 | 0.262186 | 0.999695 | 0.976390 | 0.976390 | 5 |
| FAI-inspired | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.261840 | 0.261840 | 0.999806 | 0.977040 | 0.977040 | 4 |
| FAI-inspired | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.261871 | 0.261871 | 0.998767 | 0.976980 | 0.976980 | 5 |
| FAI-inspired | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262010 | 0.262010 | 0.999388 | 0.976720 | 0.976720 | 5 |
| FAI-inspired | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262457 | 0.262457 | 0.998488 | 0.975880 | 0.975880 | 5 |
| FAI-inspired | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.261765 | 0.261765 | 0.998490 | 0.977180 | 0.977180 | 5 |
| FAI-inspired | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262212 | 0.262212 | 0.999271 | 0.976340 | 0.976340 | 5 |
| FAI-inspired | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262393 | 0.262393 | 0.999555 | 0.976000 | 0.976000 | 5 |
| FAI-inspired | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262340 | 0.262340 | 0.998789 | 0.976100 | 0.976100 | 5 |
| FAI-inspired | trained-B | depth | always | 4/16/5000000 | 0 | 1 | 0.262088 | 0.262088 | 1.000000 | 0.976572 | 0.976572 | 11 |
| FAI-inspired | trained-B | depth | always | 4/32/5000000 | 0 | 1 | 0.262088 | 0.262088 | 1.000000 | 0.976572 | 0.976572 | 11 |
| FAI-inspired | trained-B | depth | always | 4/8/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| FAI-inspired | trained-B | high-quota | always | 4/16/5000000 | 0 | 3 | 0.262085 | 0.262085 | 0.999999 | 0.976579 | 0.976579 | 17 |
| FAI-inspired | trained-B | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.080100 | 0.080100 | 1.000000 | 0.882812 | 0.882812 | 11 |
| FAI-inspired | trained-B | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139814 | 0.139814 | 1.000000 | 0.945312 | 0.945312 | 11 |
| FAI-inspired | trained-B | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.262090 | 0.262090 | 1.000000 | 0.976569 | 0.976569 | 11 |
| FAI-inspired | trained-B | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.262088 | 0.262088 | 1.000000 | 0.976572 | 0.976572 | 11 |
| FAI-inspired | trained-B | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266291 | 0.266291 | 0.999991 | 0.968760 | 0.968760 | 21 |
| FAI-inspired | trained-B | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266297 | 0.266297 | 1.000000 | 0.968750 | 0.968750 | 27 |
| FAI-inspired | trained-B | depth | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| FAI-inspired | trained-B | depth | always | 4/32/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| FAI-inspired | trained-B | depth | always | 4/8/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| FAI-inspired | trained-B | high-quota | always | 4/16/5000000 | 0 | 3 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 17 |
| FAI-inspired | trained-B | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.080100 | 0.080100 | 1.000000 | 0.882812 | 0.882812 | 11 |
| FAI-inspired | trained-B | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139814 | 0.139814 | 1.000000 | 0.945312 | 0.945312 | 11 |
| FAI-inspired | trained-B | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| FAI-inspired | trained-B | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| FAI-inspired | trained-B | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266333 | 0.266333 | 1.000000 | 0.968683 | 0.968683 | 21 |
| FAI-inspired | trained-B | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266297 | 0.266297 | 1.000000 | 0.968750 | 0.968750 | 27 |
| FAI-inspired | trained-B | depth | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| FAI-inspired | trained-B | depth | always | 4/32/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| FAI-inspired | trained-B | depth | always | 4/8/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| FAI-inspired | trained-B | high-quota | always | 4/16/5000000 | 0 | 3 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 21 |
| FAI-inspired | trained-B | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.080100 | 0.080100 | 1.000000 | 0.882812 | 0.882812 | 11 |
| FAI-inspired | trained-B | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139814 | 0.139814 | 1.000000 | 0.945312 | 0.945312 | 11 |
| FAI-inspired | trained-B | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| FAI-inspired | trained-B | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| FAI-inspired | trained-B | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266260 | 0.266260 | 1.000000 | 0.968817 | 0.968817 | 20 |
| FAI-inspired | trained-B | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266297 | 0.266297 | 1.000000 | 0.968750 | 0.968750 | 27 |
| FAI-inspired | trained-B | depth | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| FAI-inspired | trained-B | depth | always | 4/32/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| FAI-inspired | trained-B | depth | always | 4/8/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| FAI-inspired | trained-B | high-quota | always | 4/16/5000000 | 0 | 3 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 17 |
| FAI-inspired | trained-B | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.080100 | 0.080100 | 1.000000 | 0.882812 | 0.882812 | 11 |
| FAI-inspired | trained-B | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139814 | 0.139814 | 1.000000 | 0.945312 | 0.945312 | 11 |
| FAI-inspired | trained-B | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| FAI-inspired | trained-B | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| FAI-inspired | trained-B | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266342 | 0.266342 | 1.000000 | 0.968667 | 0.968667 | 21 |
| FAI-inspired | trained-B | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266297 | 0.266297 | 1.000000 | 0.968750 | 0.968750 | 27 |
| FAI-inspired | trained-B | depth | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| FAI-inspired | trained-B | depth | always | 4/32/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| FAI-inspired | trained-B | depth | always | 4/8/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| FAI-inspired | trained-B | high-quota | always | 4/16/5000000 | 0 | 3 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 17 |
| FAI-inspired | trained-B | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.080100 | 0.080100 | 1.000000 | 0.882812 | 0.882812 | 11 |
| FAI-inspired | trained-B | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139814 | 0.139814 | 1.000000 | 0.945312 | 0.945312 | 11 |
| FAI-inspired | trained-B | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| FAI-inspired | trained-B | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| FAI-inspired | trained-B | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266284 | 0.266284 | 1.000000 | 0.968774 | 0.968774 | 20 |
| FAI-inspired | trained-B | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266297 | 0.266297 | 1.000000 | 0.968750 | 0.968750 | 27 |
| FAI-inspired | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| FAI-inspired | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| FAI-inspired | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| FAI-inspired | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| FAI-inspired | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| FAI-inspired | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| FAI-inspired | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| FAI-inspired | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| FAI-inspired | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| FAI-inspired | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| FAI-inspired | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| FAI-inspired | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| FAI-inspired | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| FAI-inspired | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| FAI-inspired | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| FAI-inspired | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| FAI-inspired | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| FAI-inspired | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| FAI-inspired | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| FAI-inspired | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262062 | 0.262062 | 0.999987 | 0.976621 | 0.976621 | 11 |
| FAI-inspired | trained-A | one-window-causal | always | 4/16/5000000 | 0 | 1 | 0.261770 | 0.261770 | 0.999357 | 0.977170 | 0.977170 | 5 |
| FAI-inspired | trained-A | one-window-causal | always | 4/16/5000000 | 0 | 1 | 0.262106 | 0.262106 | 0.999391 | 0.976540 | 0.976540 | 5 |
| FAI-inspired | trained-A | one-window-causal | always | 4/16/5000000 | 0 | 1 | 0.262420 | 0.262420 | 0.999526 | 0.975950 | 0.975950 | 4 |
| FAI-inspired | trained-A | one-window-causal | always | 4/16/5000000 | 0 | 1 | 0.262106 | 0.262106 | 0.999162 | 0.976540 | 0.976540 | 5 |
| FAI-inspired | trained-A | one-window-causal | always | 4/16/5000000 | 0 | 1 | 0.261632 | 0.261632 | 0.999585 | 0.977430 | 0.977430 | 5 |
| FAI-inspired | trained-B | one-window-causal | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| FAI-inspired | trained-B | one-window-causal | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| FAI-inspired | trained-B | one-window-causal | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| FAI-inspired | trained-B | one-window-causal | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| FAI-inspired | trained-B | one-window-causal | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 11 |
| RR | trained-A | rr-quantum | always | 4/16/5000000 | 0 | 5 | 0.261772 | 0.261772 | 0.999361 | 0.977168 | 0.977168 | 7 |
| RR | trained-A | rr-quantum | always | 4/16/5000000 | 0 | 5 | 0.262106 | 0.262106 | 0.999391 | 0.976540 | 0.976540 | 5 |
| RR | trained-A | rr-quantum | always | 4/16/5000000 | 0 | 5 | 0.262420 | 0.262420 | 0.999526 | 0.975950 | 0.975950 | 5 |
| RR | trained-A | rr-quantum | always | 4/16/5000000 | 0 | 5 | 0.262106 | 0.262106 | 0.999162 | 0.976540 | 0.976540 | 6 |
| RR | trained-A | rr-quantum | always | 4/16/5000000 | 0 | 5 | 0.261631 | 0.261631 | 0.999589 | 0.977432 | 0.977432 | 6 |
| RR | trained-B | rr-quantum | always | 4/16/5000000 | 0 | 5 | 0.262087 | 0.262087 | 0.999998 | 0.976574 | 0.976574 | 17 |
| RR | trained-B | rr-quantum | always | 4/16/5000000 | 0 | 5 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 17 |
| RR | trained-B | rr-quantum | always | 4/16/5000000 | 0 | 5 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 17 |
| RR | trained-B | rr-quantum | always | 4/16/5000000 | 0 | 5 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 17 |
| RR | trained-B | rr-quantum | always | 4/16/5000000 | 0 | 5 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 17 |
| RR1 | trained-A | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.080147 | 0.080147 | 0.998330 | 0.882550 | 0.882550 | 6 |
| RR1 | trained-A | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139751 | 0.139751 | 0.999226 | 0.945530 | 0.945530 | 5 |
| RR1 | trained-A | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.261776 | 0.261776 | 0.999377 | 0.977160 | 0.977160 | 3 |
| RR1 | trained-A | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.261776 | 0.261776 | 0.999377 | 0.977160 | 0.977160 | 3 |
| RR1 | trained-A | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.265845 | 0.265845 | 0.999377 | 0.969583 | 0.969583 | 9 |
| RR1 | trained-A | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.265862 | 0.265862 | 0.999377 | 0.969550 | 0.969550 | 19 |
| RR1 | trained-A | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.080115 | 0.080115 | 0.998955 | 0.882730 | 0.882730 | 5 |
| RR1 | trained-A | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139818 | 0.139818 | 0.999640 | 0.945300 | 0.945300 | 4 |
| RR1 | trained-A | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.262106 | 0.262106 | 0.999391 | 0.976540 | 0.976540 | 3 |
| RR1 | trained-A | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.262106 | 0.262106 | 0.999391 | 0.976540 | 0.976540 | 3 |
| RR1 | trained-A | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266313 | 0.266313 | 0.999391 | 0.968720 | 0.968720 | 9 |
| RR1 | trained-A | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266311 | 0.266311 | 0.999391 | 0.968723 | 0.968723 | 19 |
| RR1 | trained-A | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.079873 | 0.079873 | 0.998196 | 0.884080 | 0.884080 | 5 |
| RR1 | trained-A | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139581 | 0.139581 | 0.998357 | 0.946110 | 0.946110 | 4 |
| RR1 | trained-A | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.262420 | 0.262420 | 0.999526 | 0.975950 | 0.975950 | 3 |
| RR1 | trained-A | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.262420 | 0.262420 | 0.999526 | 0.975950 | 0.975950 | 3 |
| RR1 | trained-A | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266715 | 0.266715 | 0.999526 | 0.967982 | 0.967982 | 8 |
| RR1 | trained-A | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266739 | 0.266739 | 0.999526 | 0.967937 | 0.967937 | 19 |
| RR1 | trained-A | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.080219 | 0.080219 | 0.999247 | 0.882150 | 0.882150 | 5 |
| RR1 | trained-A | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.140088 | 0.140088 | 0.998994 | 0.944380 | 0.944380 | 4 |
| RR1 | trained-A | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.262106 | 0.262106 | 0.999162 | 0.976540 | 0.976540 | 4 |
| RR1 | trained-A | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.262106 | 0.262106 | 0.999162 | 0.976540 | 0.976540 | 3 |
| RR1 | trained-A | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266264 | 0.266264 | 0.999162 | 0.968809 | 0.968809 | 10 |
| RR1 | trained-A | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266311 | 0.266311 | 0.999162 | 0.968723 | 0.968723 | 20 |
| RR1 | trained-A | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.079941 | 0.079941 | 0.997957 | 0.883700 | 0.883700 | 7 |
| RR1 | trained-A | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139359 | 0.139359 | 0.998641 | 0.946870 | 0.946870 | 5 |
| RR1 | trained-A | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.261632 | 0.261632 | 0.999585 | 0.977430 | 0.977430 | 3 |
| RR1 | trained-A | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.261632 | 0.261632 | 0.999585 | 0.977430 | 0.977430 | 3 |
| RR1 | trained-A | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.265629 | 0.265629 | 0.999585 | 0.969980 | 0.969980 | 9 |
| RR1 | trained-A | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.265667 | 0.265667 | 0.999585 | 0.969910 | 0.969910 | 19 |
| RR1 | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262329 | 0.262329 | 0.999088 | 0.976120 | 0.976120 | 3 |
| RR1 | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262255 | 0.262255 | 0.999871 | 0.976260 | 0.976260 | 4 |
| RR1 | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.261989 | 0.261989 | 0.999892 | 0.976760 | 0.976760 | 3 |
| RR1 | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.261670 | 0.261670 | 0.999976 | 0.977360 | 0.977360 | 3 |
| RR1 | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262255 | 0.262255 | 0.999932 | 0.976260 | 0.976260 | 3 |
| RR1 | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262239 | 0.262239 | 0.998729 | 0.976290 | 0.976290 | 4 |
| RR1 | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262031 | 0.262031 | 0.999224 | 0.976680 | 0.976680 | 3 |
| RR1 | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262084 | 0.262084 | 0.999569 | 0.976580 | 0.976580 | 3 |
| RR1 | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262015 | 0.262015 | 0.999308 | 0.976710 | 0.976710 | 3 |
| RR1 | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.261723 | 0.261723 | 0.999940 | 0.977260 | 0.977260 | 4 |
| RR1 | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262036 | 0.262036 | 0.999953 | 0.976670 | 0.976670 | 3 |
| RR1 | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262186 | 0.262186 | 0.999695 | 0.976390 | 0.976390 | 4 |
| RR1 | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.261824 | 0.261824 | 0.999798 | 0.977070 | 0.977070 | 4 |
| RR1 | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.261866 | 0.261866 | 0.998804 | 0.976990 | 0.976990 | 3 |
| RR1 | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262010 | 0.262010 | 0.999388 | 0.976720 | 0.976720 | 3 |
| RR1 | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262457 | 0.262457 | 0.998488 | 0.975880 | 0.975880 | 3 |
| RR1 | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.261765 | 0.261765 | 0.998490 | 0.977180 | 0.977180 | 3 |
| RR1 | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262212 | 0.262212 | 0.999271 | 0.976340 | 0.976340 | 3 |
| RR1 | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262393 | 0.262393 | 0.999555 | 0.976000 | 0.976000 | 4 |
| RR1 | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262340 | 0.262340 | 0.998789 | 0.976100 | 0.976100 | 4 |
| RR1 | trained-B | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.080100 | 0.080100 | 1.000000 | 0.882812 | 0.882812 | 6 |
| RR1 | trained-B | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139814 | 0.139814 | 1.000000 | 0.945312 | 0.945312 | 4 |
| RR1 | trained-B | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 3 |
| RR1 | trained-B | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 3 |
| RR1 | trained-B | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266313 | 0.266313 | 0.999999 | 0.968721 | 0.968721 | 9 |
| RR1 | trained-B | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266297 | 0.266297 | 1.000000 | 0.968750 | 0.968750 | 19 |
| RR1 | trained-B | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.080100 | 0.080100 | 1.000000 | 0.882812 | 0.882812 | 6 |
| RR1 | trained-B | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139814 | 0.139814 | 1.000000 | 0.945312 | 0.945312 | 4 |
| RR1 | trained-B | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 3 |
| RR1 | trained-B | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 3 |
| RR1 | trained-B | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266333 | 0.266333 | 1.000000 | 0.968683 | 0.968683 | 10 |
| RR1 | trained-B | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266297 | 0.266297 | 1.000000 | 0.968750 | 0.968750 | 19 |
| RR1 | trained-B | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.080100 | 0.080100 | 1.000000 | 0.882812 | 0.882812 | 6 |
| RR1 | trained-B | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139814 | 0.139814 | 1.000000 | 0.945312 | 0.945312 | 4 |
| RR1 | trained-B | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 4 |
| RR1 | trained-B | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 4 |
| RR1 | trained-B | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266260 | 0.266260 | 1.000000 | 0.968817 | 0.968817 | 9 |
| RR1 | trained-B | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266297 | 0.266297 | 1.000000 | 0.968750 | 0.968750 | 19 |
| RR1 | trained-B | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.080100 | 0.080100 | 1.000000 | 0.882812 | 0.882812 | 5 |
| RR1 | trained-B | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139814 | 0.139814 | 1.000000 | 0.945312 | 0.945312 | 4 |
| RR1 | trained-B | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 3 |
| RR1 | trained-B | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 3 |
| RR1 | trained-B | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266342 | 0.266342 | 1.000000 | 0.968667 | 0.968667 | 10 |
| RR1 | trained-B | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266297 | 0.266297 | 1.000000 | 0.968750 | 0.968750 | 19 |
| RR1 | trained-B | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.080100 | 0.080100 | 1.000000 | 0.882812 | 0.882812 | 5 |
| RR1 | trained-B | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139814 | 0.139814 | 1.000000 | 0.945312 | 0.945312 | 4 |
| RR1 | trained-B | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 3 |
| RR1 | trained-B | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 3 |
| RR1 | trained-B | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266284 | 0.266284 | 1.000000 | 0.968774 | 0.968774 | 9 |
| RR1 | trained-B | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266297 | 0.266297 | 1.000000 | 0.968750 | 0.968750 | 19 |
| RR1 | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 3 |
| RR1 | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 3 |
| RR1 | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 3 |
| RR1 | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 3 |
| RR1 | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 3 |
| RR1 | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 3 |
| RR1 | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 3 |
| RR1 | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 3 |
| RR1 | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 3 |
| RR1 | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 3 |
| RR1 | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 4 |
| RR1 | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 3 |
| RR1 | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 3 |
| RR1 | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 3 |
| RR1 | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 3 |
| RR1 | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 3 |
| RR1 | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 3 |
| RR1 | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 3 |
| RR1 | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 3 |
| RR1 | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262068 | 0.262068 | 0.999991 | 0.976611 | 0.976611 | 3 |
| RR10 | trained-A | depth | always | 4/16/5000000 | 0 | 1 | 0.261770 | 0.261770 | 0.999357 | 0.977170 | 0.977170 | 6 |
| RR10 | trained-A | depth | always | 4/32/5000000 | 0 | 1 | 0.261770 | 0.261770 | 0.999357 | 0.977170 | 0.977170 | 6 |
| RR10 | trained-A | depth | always | 4/8/5000000 | 0 | 1 | 0.261770 | 0.261770 | 0.999357 | 0.977170 | 0.977170 | 6 |
| RR10 | trained-A | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.080145 | 0.080145 | 0.998315 | 0.882560 | 0.882560 | 8 |
| RR10 | trained-A | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139748 | 0.139748 | 0.999210 | 0.945540 | 0.945540 | 7 |
| RR10 | trained-A | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.261770 | 0.261770 | 0.999357 | 0.977170 | 0.977170 | 6 |
| RR10 | trained-A | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.261770 | 0.261770 | 0.999357 | 0.977170 | 0.977170 | 6 |
| RR10 | trained-A | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.265837 | 0.265837 | 0.999357 | 0.969596 | 0.969596 | 10 |
| RR10 | trained-A | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.265855 | 0.265855 | 0.999357 | 0.969563 | 0.969563 | 20 |
| RR10 | trained-A | depth | always | 4/16/5000000 | 0 | 1 | 0.262106 | 0.262106 | 0.999391 | 0.976540 | 0.976540 | 5 |
| RR10 | trained-A | depth | always | 4/32/5000000 | 0 | 1 | 0.262106 | 0.262106 | 0.999391 | 0.976540 | 0.976540 | 5 |
| RR10 | trained-A | depth | always | 4/8/5000000 | 0 | 1 | 0.262106 | 0.262106 | 0.999391 | 0.976540 | 0.976540 | 5 |
| RR10 | trained-A | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.080113 | 0.080113 | 0.998948 | 0.882740 | 0.882740 | 11 |
| RR10 | trained-A | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139818 | 0.139818 | 0.999640 | 0.945300 | 0.945300 | 6 |
| RR10 | trained-A | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.262106 | 0.262106 | 0.999391 | 0.976540 | 0.976540 | 5 |
| RR10 | trained-A | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.262106 | 0.262106 | 0.999391 | 0.976540 | 0.976540 | 5 |
| RR10 | trained-A | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266306 | 0.266306 | 0.999379 | 0.968733 | 0.968733 | 11 |
| RR10 | trained-A | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266311 | 0.266311 | 0.999391 | 0.968723 | 0.968723 | 20 |
| RR10 | trained-A | depth | always | 4/16/5000000 | 0 | 1 | 0.262420 | 0.262420 | 0.999526 | 0.975950 | 0.975950 | 5 |
| RR10 | trained-A | depth | always | 4/32/5000000 | 0 | 1 | 0.262420 | 0.262420 | 0.999526 | 0.975950 | 0.975950 | 5 |
| RR10 | trained-A | depth | always | 4/8/5000000 | 0 | 1 | 0.262420 | 0.262420 | 0.999526 | 0.975950 | 0.975950 | 5 |
| RR10 | trained-A | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.079873 | 0.079873 | 0.998196 | 0.884080 | 0.884080 | 8 |
| RR10 | trained-A | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139581 | 0.139581 | 0.998357 | 0.946110 | 0.946110 | 7 |
| RR10 | trained-A | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.262420 | 0.262420 | 0.999526 | 0.975950 | 0.975950 | 5 |
| RR10 | trained-A | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.262420 | 0.262420 | 0.999526 | 0.975950 | 0.975950 | 5 |
| RR10 | trained-A | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266715 | 0.266715 | 0.999526 | 0.967982 | 0.967982 | 11 |
| RR10 | trained-A | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266739 | 0.266739 | 0.999526 | 0.967937 | 0.967937 | 21 |
| RR10 | trained-A | depth | always | 4/16/5000000 | 0 | 1 | 0.262106 | 0.262106 | 0.999162 | 0.976540 | 0.976540 | 5 |
| RR10 | trained-A | depth | always | 4/32/5000000 | 0 | 1 | 0.262106 | 0.262106 | 0.999162 | 0.976540 | 0.976540 | 5 |
| RR10 | trained-A | depth | always | 4/8/5000000 | 0 | 1 | 0.262106 | 0.262106 | 0.999162 | 0.976540 | 0.976540 | 5 |
| RR10 | trained-A | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.080219 | 0.080219 | 0.999247 | 0.882150 | 0.882150 | 9 |
| RR10 | trained-A | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.140085 | 0.140085 | 0.998993 | 0.944390 | 0.944390 | 6 |
| RR10 | trained-A | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.262106 | 0.262106 | 0.999162 | 0.976540 | 0.976540 | 5 |
| RR10 | trained-A | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.262106 | 0.262106 | 0.999162 | 0.976540 | 0.976540 | 5 |
| RR10 | trained-A | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266264 | 0.266264 | 0.999162 | 0.968809 | 0.968809 | 10 |
| RR10 | trained-A | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266311 | 0.266311 | 0.999162 | 0.968723 | 0.968723 | 22 |
| RR10 | trained-A | depth | always | 4/16/5000000 | 0 | 1 | 0.261632 | 0.261632 | 0.999585 | 0.977430 | 0.977430 | 5 |
| RR10 | trained-A | depth | always | 4/32/5000000 | 0 | 1 | 0.261632 | 0.261632 | 0.999585 | 0.977430 | 0.977430 | 5 |
| RR10 | trained-A | depth | always | 4/8/5000000 | 0 | 1 | 0.261632 | 0.261632 | 0.999585 | 0.977430 | 0.977430 | 5 |
| RR10 | trained-A | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.079941 | 0.079941 | 0.997957 | 0.883700 | 0.883700 | 11 |
| RR10 | trained-A | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139359 | 0.139359 | 0.998641 | 0.946870 | 0.946870 | 7 |
| RR10 | trained-A | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.261632 | 0.261632 | 0.999585 | 0.977430 | 0.977430 | 5 |
| RR10 | trained-A | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.261632 | 0.261632 | 0.999585 | 0.977430 | 0.977430 | 5 |
| RR10 | trained-A | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.265629 | 0.265629 | 0.999585 | 0.969980 | 0.969980 | 9 |
| RR10 | trained-A | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.265667 | 0.265667 | 0.999585 | 0.969910 | 0.969910 | 20 |
| RR10 | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262329 | 0.262329 | 0.999088 | 0.976120 | 0.976120 | 4 |
| RR10 | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262255 | 0.262255 | 0.999871 | 0.976260 | 0.976260 | 5 |
| RR10 | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.261989 | 0.261989 | 0.999892 | 0.976760 | 0.976760 | 5 |
| RR10 | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.261670 | 0.261670 | 0.999976 | 0.977360 | 0.977360 | 5 |
| RR10 | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262255 | 0.262255 | 0.999932 | 0.976260 | 0.976260 | 6 |
| RR10 | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262239 | 0.262239 | 0.998729 | 0.976290 | 0.976290 | 5 |
| RR10 | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262031 | 0.262031 | 0.999224 | 0.976680 | 0.976680 | 5 |
| RR10 | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262084 | 0.262084 | 0.999569 | 0.976580 | 0.976580 | 5 |
| RR10 | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262010 | 0.262010 | 0.999280 | 0.976720 | 0.976720 | 5 |
| RR10 | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.261723 | 0.261723 | 0.999940 | 0.977260 | 0.977260 | 4 |
| RR10 | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262036 | 0.262036 | 0.999953 | 0.976670 | 0.976670 | 5 |
| RR10 | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262186 | 0.262186 | 0.999695 | 0.976390 | 0.976390 | 5 |
| RR10 | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.261829 | 0.261829 | 0.999781 | 0.977060 | 0.977060 | 4 |
| RR10 | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.261866 | 0.261866 | 0.998804 | 0.976990 | 0.976990 | 4 |
| RR10 | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262010 | 0.262010 | 0.999388 | 0.976720 | 0.976720 | 5 |
| RR10 | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262463 | 0.262463 | 0.998516 | 0.975870 | 0.975870 | 5 |
| RR10 | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.261765 | 0.261765 | 0.998490 | 0.977180 | 0.977180 | 5 |
| RR10 | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262212 | 0.262212 | 0.999271 | 0.976340 | 0.976340 | 5 |
| RR10 | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262393 | 0.262393 | 0.999555 | 0.976000 | 0.976000 | 5 |
| RR10 | trained-A | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262340 | 0.262340 | 0.998789 | 0.976100 | 0.976100 | 5 |
| RR10 | trained-B | depth | always | 4/16/5000000 | 0 | 1 | 0.262088 | 0.262088 | 1.000000 | 0.976572 | 0.976572 | 17 |
| RR10 | trained-B | depth | always | 4/32/5000000 | 0 | 1 | 0.262088 | 0.262088 | 1.000000 | 0.976572 | 0.976572 | 17 |
| RR10 | trained-B | depth | always | 4/8/5000000 | 0 | 1 | 0.262088 | 0.262088 | 1.000000 | 0.976572 | 0.976572 | 17 |
| RR10 | trained-B | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.080100 | 0.080100 | 1.000000 | 0.882812 | 0.882812 | 41 |
| RR10 | trained-B | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139814 | 0.139814 | 1.000000 | 0.945312 | 0.945312 | 25 |
| RR10 | trained-B | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.262090 | 0.262090 | 1.000000 | 0.976569 | 0.976569 | 17 |
| RR10 | trained-B | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.262088 | 0.262088 | 1.000000 | 0.976572 | 0.976572 | 17 |
| RR10 | trained-B | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266291 | 0.266291 | 0.999991 | 0.968760 | 0.968760 | 25 |
| RR10 | trained-B | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266297 | 0.266297 | 1.000000 | 0.968750 | 0.968750 | 33 |
| RR10 | trained-B | depth | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 17 |
| RR10 | trained-B | depth | always | 4/32/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 17 |
| RR10 | trained-B | depth | always | 4/8/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 17 |
| RR10 | trained-B | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.080100 | 0.080100 | 1.000000 | 0.882812 | 0.882812 | 33 |
| RR10 | trained-B | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139814 | 0.139814 | 1.000000 | 0.945312 | 0.945312 | 25 |
| RR10 | trained-B | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 21 |
| RR10 | trained-B | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 17 |
| RR10 | trained-B | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266333 | 0.266333 | 1.000000 | 0.968683 | 0.968683 | 25 |
| RR10 | trained-B | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266297 | 0.266297 | 1.000000 | 0.968750 | 0.968750 | 33 |
| RR10 | trained-B | depth | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 17 |
| RR10 | trained-B | depth | always | 4/32/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 17 |
| RR10 | trained-B | depth | always | 4/8/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 17 |
| RR10 | trained-B | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.080100 | 0.080100 | 1.000000 | 0.882812 | 0.882812 | 33 |
| RR10 | trained-B | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139814 | 0.139814 | 1.000000 | 0.945312 | 0.945312 | 25 |
| RR10 | trained-B | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 31 |
| RR10 | trained-B | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 25 |
| RR10 | trained-B | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266260 | 0.266260 | 1.000000 | 0.968817 | 0.968817 | 25 |
| RR10 | trained-B | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266297 | 0.266297 | 1.000000 | 0.968750 | 0.968750 | 33 |
| RR10 | trained-B | depth | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 17 |
| RR10 | trained-B | depth | always | 4/32/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 17 |
| RR10 | trained-B | depth | always | 4/8/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 17 |
| RR10 | trained-B | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.080100 | 0.080100 | 1.000000 | 0.882812 | 0.882812 | 33 |
| RR10 | trained-B | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139814 | 0.139814 | 1.000000 | 0.945312 | 0.945312 | 25 |
| RR10 | trained-B | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 21 |
| RR10 | trained-B | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 17 |
| RR10 | trained-B | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266342 | 0.266342 | 1.000000 | 0.968667 | 0.968667 | 23 |
| RR10 | trained-B | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266297 | 0.266297 | 1.000000 | 0.968750 | 0.968750 | 33 |
| RR10 | trained-B | depth | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 17 |
| RR10 | trained-B | depth | always | 4/32/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 17 |
| RR10 | trained-B | depth | always | 4/8/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 17 |
| RR10 | trained-B | n-expansion | always | 16/16/5000000 | 0 | 1 | 0.080100 | 0.080100 | 1.000000 | 0.882812 | 0.882812 | 33 |
| RR10 | trained-B | n-expansion | always | 8/16/5000000 | 0 | 1 | 0.139814 | 0.139814 | 1.000000 | 0.945312 | 0.945312 | 25 |
| RR10 | trained-B | trained-robustness | always | 4/16/5000000 | 0 | 3 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 21 |
| RR10 | trained-B | trained-robustness | always | 4/16/5000000 | 3 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 17 |
| RR10 | trained-B | trained-robustness | bernoulli-0.75 | 4/16/5000000 | 0 | 1 | 0.266284 | 0.266284 | 1.000000 | 0.968774 | 0.968774 | 30 |
| RR10 | trained-B | trained-robustness | periodic-48/64 | 4/16/5000000 | 0 | 1 | 0.266297 | 0.266297 | 1.000000 | 0.968750 | 0.968750 | 33 |
| RR10 | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 17 |
| RR10 | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 25 |
| RR10 | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 17 |
| RR10 | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 17 |
| RR10 | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 17 |
| RR10 | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 17 |
| RR10 | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 17 |
| RR10 | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 17 |
| RR10 | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 17 |
| RR10 | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 17 |
| RR10 | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 17 |
| RR10 | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 17 |
| RR10 | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 17 |
| RR10 | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 17 |
| RR10 | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 17 |
| RR10 | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 17 |
| RR10 | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 17 |
| RR10 | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 17 |
| RR10 | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262094 | 0.262094 | 1.000000 | 0.976562 | 0.976562 | 17 |
| RR10 | trained-B | n4-confirmation | always | 4/16/5000000 | 0 | 1 | 0.262078 | 0.262078 | 0.999997 | 0.976592 | 0.976592 | 9 |

Raw Jain includes the Heavy source and is expected to be low under asymmetric demand. It is not by itself a fairness verdict. Sparse Jain excludes the configured Heavy source.

## Unavailable measurements

- `joint_backlog_quota_compliance`: RTL endpoints expose per-source backlog summaries, not a joint per-cycle all-source backlog trace.
- `dynamic_weighted_cgof_entitlement`: RTL endpoints do not expose the dynamic per-window class trajectory needed to reconstruct CGOF (2:1) entitlements.
- `finite_heavy_completion`: RTL endpoints have no finite Heavy workload, burst ID, or burst completion trace.
- `completed_memory_bandwidth`: No calibrated CXL platform or completed-byte measurement is present.
- `memory_response_latency`: Generation-to-fire is scheduler waiting, not an issue-to-response CXL measurement.
- `application_slowdown`: No application or calibrated CXL system harness is present.
