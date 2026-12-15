import tempfile, unittest, pathlib
import numpy as np
from crash_lab.db import init_db, upsert_game, upsert_source
from crash_lab.ingest import insert_round, parse_time, data_quality
from crash_lab.synthetic import generate, crash_multipliers
from crash_lab.stats import load_rounds, summarize
from crash_lab.models import compare, make_features
class LabTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.con=init_db(str(pathlib.Path(self.tmp.name)/"t.sqlite3"))
        upsert_game(self.con,"aviator","Aviator","Spribe","reported")
        upsert_source(self.con,"manual_csv","manual",False)
        upsert_source(self.con,"synthetic_demo","synthetic",True)
    def tearDown(self): self.con.close(); self.tmp.cleanup()
    def test_timezone_cairo_to_utc(self):
        utc,cairo=parse_time("2026-12-16 01:00:00")
        self.assertTrue(utc.endswith("+00:00")); self.assertIn("+02:00",cairo)
    def test_dedupe_and_validation(self):
        args=dict(game_slug="aviator",source_name="manual_csv",multiplier=2.5,
                  occurred_at="2026-12-16 01:00:00",external_round_id="r1")
        self.assertTrue(insert_round(self.con,**args))
        self.assertFalse(insert_round(self.con,**args))
        with self.assertRaises(ValueError):
            insert_round(self.con,"aviator","manual_csv",0.5,"2026-12-16 01:01:00")
    def test_synthetic_stats_and_models(self):
        self.assertEqual(generate(self.con,"aviator",500,seed=1),500)
        df=load_rounds(self.con,"aviator",synthetic=True)
        s=summarize(df); self.assertEqual(s["n"],500); self.assertEqual(s["synthetic_share"],1.0)
        X,y,c=make_features(df); self.assertEqual(len(X),490)
        r=compare(df); self.assertEqual(r["n_train"]+r["n_test"],490)
        self.assertIn("ridge_lags",r["regression_log_multiplier"])
    def test_synthetic_distribution_shape(self):
        m=crash_multipliers(20000,np.random.default_rng(0))
        self.assertTrue(np.all(m>=1.0))
        self.assertAlmostEqual(float(np.mean(m>=2)),0.485,delta=0.03)
if __name__=="__main__": unittest.main()
