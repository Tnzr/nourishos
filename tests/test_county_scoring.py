import copy
import json
import math
import unittest

from app.services.county_scoring import CONFIG, DERIVED, composite, percentile, score_rows


class CountyScoringTests(unittest.TestCase):
    def test_percentile_extremes_ties_missing(self):
        self.assertEqual(percentile([1, 2, 3], 1), 0)
        self.assertEqual(percentile([1, 2, 3], 3), 100)
        self.assertEqual(percentile([2, 2, 2], 2), 50)
        self.assertEqual(percentile([1, 2, 2, 3], 2), 50)
        self.assertIsNone(percentile([1, None], 1))
        self.assertIsNone(percentile([1, 2], None))
        self.assertIsNone(percentile([1, 2], math.nan))

    def test_config_weights_and_orientation(self):
        scores = {key: 100 for key in DERIVED}
        result, parts = composite(scores)
        self.assertAlmostEqual(result, 25.0)
        self.assertEqual(sum(p['weight'] for p in parts.values()), 1)
        self.assertEqual(CONFIG['methodology_version'], 'prototype.v0.1')
        scores['food_access_gap_score'] = None
        self.assertIsNone(composite(scores)[0])

    def test_missing_input_propagates_not_zero(self):
        fields = set().union(*(s['inputs'] for s in DERIVED.values()))
        rows = [{"geography_id": "00123", **dict.fromkeys(fields, 0)}, {"geography_id": "00124", **dict.fromkeys(fields, 10)}]
        original = copy.deepcopy(rows)
        rows[0]['poverty_rate'] = None
        result = score_rows(rows)
        self.assertIsNone(result[0]['affordability_need_score'])
        self.assertIsNone(result[0]['resilience_risk_score'])
        self.assertIsNone(result[0]['food_sovereignty_score'])
        self.assertEqual(result[0]['geography_id'], '00123')
        self.assertEqual(result[0]['food_access_gap_score'], 0)
        self.assertEqual(original[0]['poverty_rate'], 0)
        self.assertEqual(rows[0]['low_income_low_access_rate'], 0)
        json.dumps(result, allow_nan=False)

    def test_invalid_weights_rejected(self):
        with self.assertRaises(ValueError):
            composite({}, {'access_capacity': 1})


if __name__ == '__main__':
    unittest.main()
