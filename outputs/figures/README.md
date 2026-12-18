# Chart drafts: preview gallery

Drafts for editorial selection (the article will use about 7–9). Regenerate with `python -m src.viz`. Each chart: `drafts/<stem>.png` (300 dpi), `.svg` (text as outlines), `data/` CSV of the plotted numbers, source in `src/viz/charts/`. Charts 01–04 use the historical shot-location measure (2000–01 on); 05–15 use the tracking-era framework (2013–14 on).

| # | Chart | Takeaway | Where | Overlaps | Use |
|---|---|---|---|---|---|
| 01 | [three point vs convergence](drafts/01_three_point_vs_convergence.png) ([mobile](drafts/01_three_point_vs_convergence_mobile.png)) | League 3PA rate went from 17% to 42%, but the spread between teams stayed around 4 points: a league shift is not convergence. | Opening: separates the two ideas the article rests on. | 02 (same data at team level). | main |
| 02 | [every team three point rate](drafts/02_every_team_three_point_rate.png) | Every team moved up together; Houston 2016–20 was the one far outlier. | Opening, after 01, or instead of 01's top panel. | 01. | main (or swap with 01) |
| 03 | [historical shot diversity](drafts/03_historical_shot_diversity.png) ([mobile](drafts/03_historical_shot_diversity_mobile.png)) | Shot profiles converged from the late 2000s, before the Warriors era; 2023–24 is the low of 26 seasons; 2024–26 partly rebounded. | Flagship chart: the historical answer. | 04 (which features drive it), 08 (robustness). | main |
| 04 | [shot selection spread](drafts/04_shot_selection_spread.png) | Corner share converged on every scale; midrange gaps shrank only in points because midrange shrank. | Shot-selection section, after 03. | 03. | main or appendix |
| 04b | [shot selection court](drafts/04b_shot_selection_court.png) ([mobile](drafts/04b_shot_selection_court_mobile.png)) | Same finding as 04 on a half-court: midrange fell from 33% to 11% of shots and threes doubled, but only corner share converged. | Alternative to 04 (use one, not both). | 04 (same data), 01. | main (alternative to 04) |
| 05 | [decline by dimension](drafts/05_decline_by_dimension.png) ([mobile](drafts/05_decline_by_dimension_mobile.png)) | Ball movement and tempo converged most (−25%, −22%); half-court shot creation least (−7%). | Core finding: which dimensions converged. | 06 (same numbers over time). | main |
| 06 | [five dimensions over time](drafts/06_five_dimensions_over_time.png) | Each dimension took its own path; shot creation and tempo bounced back after 2023–24, responsibility kept falling. | Follows 05, or replaces it if one chart must cover time and dimension. | 05, 15. | main or appendix |
| 07 | [pair distances](drafts/07_pair_distances.png) | The whole distribution of team-pair distances moved left, so ordinary teams converged, not only the extremes. | Supports the 'everyone, not just outliers' point. | 09 (upper tail). | main |
| 08 | [appendix methodology](drafts/08_appendix_methodology.png) | All 16 specifications put 2021–24 diversity at 80–89% of 2015–18; no single franchise drives it. | Methodology appendix. | 05, 03. | appendix |
| 09 | [distinctiveness over time](drafts/09_distinctiveness_over_time.png) | The most extreme offenses (Houston 2018–19, Golden State 2015–17) have no equal since 2020; Miami 2025–26 comes closest. | Team section opener. | 07, 12. | main |
| 10 | [warriors vs rockets](drafts/10_warriors_vs_rockets.png) | Golden State stood out on movement (off-screen, cuts, passing); Houston on isolation and threes off the dribble. | Case study: the two outlier offenses. | 11. | main |
| 11 | [league vs outliers](drafts/11_league_vs_outliers.png) | The league passed Golden State's three-point rate but moved away from its identity; it moved toward Houston's shot mix, not its isolation. | Directly after 10. | 10. | main |
| 11b | [league distance to outliers](drafts/11b_league_distance_to_outliers.png) ([mobile](drafts/11b_league_distance_to_outliers_mobile.png)) | Against fixed references, the average offense moved from 1.94 to 2.82 away from 2015–16 Golden State; its distance from 2018–19 Houston has stayed at 2.10–2.31 since. | Directly after 10; a simpler alternative to the top half of 11. | 11 (same data). | main (alternative to 11) |
| 12 | [distinctive vs unique](drafts/12_distinctive_vs_unique.png) | The two measures mostly agree; a few teams have no close match without being far from the league. | Definitions box or appendix. | 09, 13. | appendix |
| 13 | [uniqueness vs results](drafts/13_uniqueness_vs_results.png) | Unique offenses are only loosely tied to better offense (ρ 0.18; 0.12 without GSW and HOU) and not to wins. | Style vs results section. | 14. | main |
| 14 | [similar style different results](drafts/14_similar_style_different_results.png) | 2023–24 Indiana and its two closest matches shared a style but finished 10–11 points apart in offensive rating. | Style vs results section, after 13. | 13. | main |
| 15 | [rebound](drafts/15_rebound.png) | Diversity partly returned in 2024–26, in tempo and shot creation; responsibility kept converging; Miami adds the most. | Closing section: is diversity coming back? | 06, 09. | main |
| 16 | [closest pair](drafts/16_closest_pair.png) ([mobile](drafts/16_closest_pair_mobile.png)) | 2013–14 Atlanta and 2016–17 Sacramento are the closest pair from different seasons (0.42, 2nd of 73,515); relative to their own leagues they are far apart, because the league moved between them. | Short subsection on 'offensive twins', after 11/11b. | 14 (similar style, different results). | main |
| 17 | [measuring offensive identity](drafts/17_measuring_offensive_identity.png) ([mobile](drafts/17_measuring_offensive_identity_mobile.png)) | Where / How / Who became shot selection, shot creation + tempo, ball movement + responsibility after feature validation; similarity is computed on style, results are judged afterwards. | Method box near the top of the article, or the start of the appendix. | 08 (robustness). | main or appendix |

## Previews

### Historical evolution

**01_three_point_vs_convergence**: League 3PA rate went from 17% to 42%, but the spread between teams stayed around 4 points: a league shift is not convergence.

![01_three_point_vs_convergence](drafts/01_three_point_vs_convergence.png)

**02_every_team_three_point_rate**: Every team moved up together; Houston 2016–20 was the one far outlier.

![02_every_team_three_point_rate](drafts/02_every_team_three_point_rate.png)

**03_historical_shot_diversity**: Shot profiles converged from the late 2000s, before the Warriors era; 2023–24 is the low of 26 seasons; 2024–26 partly rebounded.

![03_historical_shot_diversity](drafts/03_historical_shot_diversity.png)

**04_shot_selection_spread**: Corner share converged on every scale; midrange gaps shrank only in points because midrange shrank.

![04_shot_selection_spread](drafts/04_shot_selection_spread.png)

**04b_shot_selection_court**: Same finding as 04 on a half-court: midrange fell from 33% to 11% of shots and threes doubled, but only corner share converged.

![04b_shot_selection_court](drafts/04b_shot_selection_court.png)

### Dimensions of offensive identity

**05_decline_by_dimension**: Ball movement and tempo converged most (−25%, −22%); half-court shot creation least (−7%).

![05_decline_by_dimension](drafts/05_decline_by_dimension.png)

**06_five_dimensions_over_time**: Each dimension took its own path; shot creation and tempo bounced back after 2023–24, responsibility kept falling.

![06_five_dimensions_over_time](drafts/06_five_dimensions_over_time.png)

**07_pair_distances**: The whole distribution of team-pair distances moved left, so ordinary teams converged, not only the extremes.

![07_pair_distances](drafts/07_pair_distances.png)

### Methodology

**08_appendix_methodology**: All 16 specifications put 2021–24 diversity at 80–89% of 2015–18; no single franchise drives it.

![08_appendix_methodology](drafts/08_appendix_methodology.png)

### Distinctive and unique offenses

**09_distinctiveness_over_time**: The most extreme offenses (Houston 2018–19, Golden State 2015–17) have no equal since 2020; Miami 2025–26 comes closest.

![09_distinctiveness_over_time](drafts/09_distinctiveness_over_time.png)

**10_warriors_vs_rockets**: Golden State stood out on movement (off-screen, cuts, passing); Houston on isolation and threes off the dribble.

![10_warriors_vs_rockets](drafts/10_warriors_vs_rockets.png)

**11_league_vs_outliers**: The league passed Golden State's three-point rate but moved away from its identity; it moved toward Houston's shot mix, not its isolation.

![11_league_vs_outliers](drafts/11_league_vs_outliers.png)

**11b_league_distance_to_outliers**: Against fixed references, the average offense moved from 1.94 to 2.82 away from 2015–16 Golden State; its distance from 2018–19 Houston has stayed at 2.10–2.31 since.

![11b_league_distance_to_outliers](drafts/11b_league_distance_to_outliers.png)

**12_distinctive_vs_unique**: The two measures mostly agree; a few teams have no close match without being far from the league.

![12_distinctive_vs_unique](drafts/12_distinctive_vs_unique.png)

### Effectiveness

**13_uniqueness_vs_results**: Unique offenses are only loosely tied to better offense (ρ 0.18; 0.12 without GSW and HOU) and not to wins.

![13_uniqueness_vs_results](drafts/13_uniqueness_vs_results.png)

**14_similar_style_different_results**: 2023–24 Indiana and its two closest matches shared a style but finished 10–11 points apart in offensive rating.

![14_similar_style_different_results](drafts/14_similar_style_different_results.png)

### Recent developments

**15_rebound**: Diversity partly returned in 2024–26, in tempo and shot creation; responsibility kept converging; Miami adds the most.

![15_rebound](drafts/15_rebound.png)

### Distinctive and unique offenses

**16_closest_pair**: 2013–14 Atlanta and 2016–17 Sacramento are the closest pair from different seasons (0.42, 2nd of 73,515); relative to their own leagues they are far apart, because the league moved between them.

![16_closest_pair](drafts/16_closest_pair.png)

### Methodology

**17_measuring_offensive_identity**: Where / How / Who became shot selection, shot creation + tempo, ball movement + responsibility after feature validation; similarity is computed on style, results are judged afterwards.

![17_measuring_offensive_identity](drafts/17_measuring_offensive_identity.png)
