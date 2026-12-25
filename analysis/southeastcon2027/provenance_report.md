# NourishOS SoutheastCon 2027 provenance and coverage audit

Generated: 2026-12-25T21:29:33.724362+00:00

## Chain-of-custody checks

- Recomputed tract rows: 706; committed scored rows: 706.
- GEOID merge result: `{'both': 706, 'left_only': 0, 'right_only': 0}`.
- Maximum absolute difference between recomputed and committed scores: 0.000 points; validation passed: `True`.
- Input extract SHA-256: `bd9d0779cc83dd947d478b4137471847ecd6ae50d5020cfdae89c5f1b4ab4c8e`.
- Scoring configuration SHA-256: `5313b741df91964ee835b39020fe8a747f1825d20363b83f4180650956a85668`.
- Production scoring script SHA-256: `8a1825b875ba4eb53186573119602da8cbdeac3d3694a8f701119b0cee2c2119`.

## Input coverage

| Field | Source | Vintage | Coverage | Used by | Estimate? |
|---|---:|---:|---:|---|---:|
| `population` | CDC | 2025 release (model-based estimates) | 706/706 (100.0%) | production_opportunity_score | False |
| `median_income` | U.S. Census Bureau | 2020-2024 | 690/706 (97.7%) | affordability_need_score | False |
| `poverty_rate` | U.S. Census Bureau | 2020-2024 | 698/706 (98.9%) | food_access_gap_score;affordability_need_score | False |
| `no_vehicle_rate` | U.S. Census Bureau | 2020-2024 | 698/706 (98.9%) | food_access_gap_score | False |
| `no_internet_rate` | U.S. Census Bureau | 2020-2024 | 698/706 (98.9%) | context/not used in derived scores | False |
| `diabetes_rate` | CDC | 2025 release (model-based estimates) | 698/706 (98.9%) | nutrition_health_burden_score | True |
| `obesity_rate` | CDC | 2025 release (model-based estimates) | 698/706 (98.9%) | nutrition_health_burden_score | True |
| `high_blood_pressure_rate` | CDC | 2025 release (model-based estimates) | 698/706 (98.9%) | nutrition_health_burden_score | True |
| `poor_physical_health_rate` | CDC | 2025 release (model-based estimates) | 698/706 (98.9%) | nutrition_health_burden_score | True |
| `food_insecurity_social_need_rate` | CDC | 2025 release (model-based estimates) | 0/706 (0.0%) | affordability_need_score | True |
| `snap_participation_rate` | CDC | 2025 release (model-based estimates) | 0/706 (0.0%) | food_access_gap_score;affordability_need_score | True |
| `disability_rate` | CDC | 2025 release (model-based estimates) | 698/706 (98.9%) | context/not used in derived scores | True |
| `low_income_low_access_flag` | USDA Economic Research Service | 2025 SRAM release | 706/706 (100.0%) | food_access_gap_score | False |
| `low_income_low_access_share` | USDA Economic Research Service | 2025 SRAM release | 700/706 (99.2%) | food_access_gap_score | False |
| `low_access_population` | USDA Economic Research Service | 2025 SRAM release | 706/706 (100.0%) | food_access_gap_score | False |
| `nri_risk_score` | FEMA | NRI 2024 release | 706/706 (100.0%) | resilience_risk_score | False |
| `nri_social_vulnerability_score` | FEMA | NRI 2024 release | 706/706 (100.0%) | resilience_risk_score | False |
| `nri_community_resilience_score` | FEMA | NRI 2024 release | 706/706 (100.0%) | resilience_risk_score | False |

## Provenance observations

- Completely missing inputs: `food_insecurity_social_need_rate`, `snap_participation_rate`. They remain null in the scoring chain and reduce the input set used by access and affordability subscores.
- `distribution_infrastructure` has a configured 10% nominal weight but no tract-level distribution-capacity input in this extract. The implementation re-normalizes over available components, so the nominal weight has no empirical effect here.
- The source registry does not carry per-file SHA-256 hashes for the tract extract inputs; this analysis adds hashes for the exact files used, but upstream raw-file hash capture remains a remediation item.
- `census_acs_2023` is a legacy source identifier: its registry vintage is 2020--2024 because the key-free Census Reporter mirror resolves to the 2024 ACS 5-year release.
- The CDC registry note says food-insecurity and SNAP social-need measures are included, but both fields are empty in the merged tract extract. This inconsistency is surfaced rather than silently corrected.

## Sensitivity summary

- `iterations`: 1000
- `random_seed`: 20261225
- `tracts`: 706
- `top_decile_size`: 71
- `spearman_rho_mean`: 0.9871783287626386
- `spearman_rho_p05`: 0.9697425030685536
- `spearman_rho_min`: 0.9239227601274909
- `mean_abs_rank_change_mean`: 23.27098866855524
- `mean_abs_rank_change_p95`: 39.215864022662885
- `max_abs_rank_change_median`: 108.75
- `max_abs_rank_change_p95`: 223.0999999999999
- `top_decile_overlap_mean`: 0.8515211267605635
- `top_decile_overlap_p05`: 0.7323943661971831
- `top_decile_overlap_min`: 0.6619718309859155
- `tracts_rank_p10_p90_width_gt_100`: 171
- `tracts_rank_p10_p90_width_gt_200`: 6
