# NourishOS U.S. National Suitability Analysis

Research/analysis artifacts answering: if NourishOS expands beyond Miami-Dade, which U.S. cities offer the best fit for socioeconomic impact and scientific insight?

## Method (prototype composite — not a validated policy index)

Data: [USDA ERS Food Environment Atlas](https://www.ers.usda.gov/data-products/food-environment-atlas) county-level public aggregate data (2025 release); county geometries from Census cartographic boundary files (2023, 500k).

Composite score per county (percentile blend, 0–1):

| Component | Weight | Inputs |
|---|---|---|
| Food-access need (higher need = more impact opportunity) | 45% | % low-income & low-access population (2019), poverty rate (2021) |
| Regional agricultural capacity | 35% | Direct farm sales per capita and % farms with direct sales, averaged over counties within 100 miles; farmers' markets per 1,000 pop |
| Affordability / operating-cost proxy | 20% | Inverse median household income (weak proxy; a proper cost-of-living index is future work) |

Cities are ranked by the score of their principal county. Miami-Dade (FIPS 12086) is included as the baseline.

## Headline results

Miami-Dade scores **0.351**, ranking **59th of 71** ranked cities — confirming the hypothesis that Miami is a weak candidate on affordability and local agricultural capacity, though its need signal is also weaker than expected (low % low-income/low-access in the Atlas).

Top-10 (see `nourishos_city_ranking.csv` for all 71):

1. Richmond, VA — 0.715
2. Jackson, MS — 0.642
3. Baltimore, MD — 0.642
4. New Orleans, LA — 0.628
5. Philadelphia, PA — 0.612
6. Fresno, CA — 0.603
7. Detroit, MI — 0.600
8. St. Louis, MO — 0.597
9. Columbia, SC — 0.591
10. Eugene, OR — 0.586

Interpretation: the strongest candidates combine high food-access need with strong surrounding agriculture (Mid-Atlantic/South/Midwest corridor and California's Central Valley). Boston/New York/Chicago rank mid-pack mostly due to cost; Bryan's Mississippi River intuition shows up clearly in the national choropleth, but the agricultural-capacity signal is strongest where direct-market farming is dense, not just commodity cropland.

![U.S. national suitability map](nourishos_us_suitability_map.png)

## Caveats

- Prototype composite on public aggregate data only; weights are judgment calls, labeled as such per repo truth rules.
- Affordability is proxied by inverse median household income — no housing-cost data in the Atlas.
- Food insecurity (FOODINSEC_21_23) is state-level in the Atlas and not used in the county composite.
- "Regional" agriculture uses a 100-mile centroid radius — a crude metro-foodshed approximation.
- USDA uses `-9999` as a missing-data sentinel; all negative values are masked to NaN before scoring and foodshed averaging.
- Hartford, CT is dropped: Connecticut's counties were replaced by planning regions in the 2023 Census boundaries, so its legacy county FIPS has no geometry.

## Reproduce

```bash
# download the Food Environment Atlas CSV zip from USDA ERS into /tmp/fea and census counties shapefile into /tmp/counties
python3 analysis/us-national-suitability/us_national_suitability.py
```
(paths in the script are /tmp-based; adjust as needed)
