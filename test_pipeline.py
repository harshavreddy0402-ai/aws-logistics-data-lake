import json,tempfile,unittest
from pathlib import Path
from pipeline import LocalStore,run,ROOT
class TestLake(unittest.TestCase):
    def test_manifest_and_replay(self):
        with tempfile.TemporaryDirectory() as d:
            store=LocalStore(d)
            store.put("landing/input.csv",(ROOT/"shipments.csv").read_bytes())
            first=run(store,"landing/input.csv")
            self.assertEqual(first,run(store,"landing/input.csv"))
            self.assertEqual((first["accepted"],first["rejected"]),(4,3))
            gold=json.loads(store.get(first["outputs"]["gold"]))
            self.assertEqual(gold,[{"month":"2026-12","region":"CA","shipments":1,"total_cost_cents":22000,"delivered":1},{"month":"2026-12","region":"TX","shipments":3,"total_cost_cents":25650,"delivered":1}])
            self.assertTrue((Path(d)/"manifests"/(first["run_id"]+".json")).exists())
