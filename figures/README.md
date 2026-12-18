# Figures (drafts)

Regenerate everything (recomputes chart data from `data/processed` and `data/raw`):

```powershell
python -m src.figures
```

Redraw from the exported CSVs only, for design changes:

```powershell
python -m src.figures --draw
```

Every chart's plotted values are in `data/`. Each chart states which measurement family it uses:

- **Historical** (2000-01 on): shot location (four zone rates) and corner share, plus pace in H2. No tracking or play-type data exists before 2013-14.
- **Tracking era** (2013-14 on): the revised five-layer framework (`src/specs.py`), break-free features unless stated. Features hit by the 2024-25 tracking change are shown to 2023-24 only.

| Chart | Family | Shows | Data |
|---|---|---|---|
| `fig1_three_point_shift.png` | Historical | League 3PA rate and the SD of team 3PA rates, 2000-26 | `fig1_three_point_shift.csv` |
| `fig2_historical_diversity.png` | Historical | Diversity index (2000-15 = 100), H1 and H2, single seasons and 3-season means | `fig2_historical_diversity.csv` |
| `fig3_pair_distances.png` | Historical | 10th / 25th / 50th / 75th / 90th percentile of H1 pair distances by era | `fig3_pair_distances.csv` |
| `fig4_convergence_by_dimension.png` | Tracking era | Index (2015-18 = 100) by dimension and composite, 2013-26 | `fig4_convergence_by_dimension.csv` |
| `fig5_outlier_profiles.png` | Tracking era | 2018-19 Houston and 2015-16 Golden State, SD from their season's average | `fig5_outlier_profiles.csv` |
| `fig6_uniqueness_vs_ortg.png` | Tracking era | Uniqueness vs relative offensive rating, 390 team-seasons, Spearman with franchise-resampled interval | `fig6_uniqueness_vs_ortg.csv`, `fig6_stats.csv` |
| `fig7_same_style_different_results.png` | Tracking era | 2023-24 Indiana vs its two closest offenses: style distance by dimension, then results | `fig7a_style_distance.csv`, `fig7b_results.csv` |
| `appendix/figA1_robustness.png` | Tracking era | 2021-24 diversity index for every specification and variant, leave-one-franchise-out ranges | `figA1_robustness.csv` |

Performance numbers (offensive rating, four factors) appear only in charts 6-7 and are joined after the style distances are computed.
