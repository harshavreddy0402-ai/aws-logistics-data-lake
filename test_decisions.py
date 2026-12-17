"""Boundary cases for Cost outliers."""
import unittest
import portal


class DecisionTests(unittest.TestCase):
    def test_empty_snapshot(self):
        self.assertEqual(list(portal.decision_rows([])), [])

    def test_boundary_and_render(self):
        rows = [dict(region="TX", shipment_id=i, cost_cents=c) for i,c in enumerate([100,100,100,900])]
        result = list(portal.decision_rows(rows))
        self.assertEqual(result[-1]["assessment"], "Review above median")
        self.assertEqual(result[-1]["excess_usd"], 8)
        app = portal.project("Test", "", "#000", "fixture", {
            "shipments": portal.page("Source", "", rows=rows)})
        portal.add_analysis(app)
        self.assertIn("Cost outliers", portal.render(app, {"page":"analysis"}))


if __name__ == "__main__":
    unittest.main()
