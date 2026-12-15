import numpy as np
from datetime import datetime, timedelta, timezone
from .ingest import insert_round
def crash_multipliers(n, rng, survival=0.97):
    """Synthetic only: P(M>=x)=survival/x for x>=1, clipped at 1.00.
    An assumption for pipeline testing, NOT a claim about any real game."""
    u=rng.uniform(0,1,n); return np.maximum(1.0, survival/np.maximum(u,1e-9))
def generate(con, game_slug, rounds=2000, seed=42, start=None):
    rng=np.random.default_rng(seed)
    start=start or datetime(2026,12,1,tzinfo=timezone.utc)
    inserted=0
    for i,m in enumerate(crash_multipliers(rounds,rng)):
        t=start+timedelta(seconds=30*i)
        inserted += insert_round(con, game_slug, "synthetic_demo", round(float(m),2),
            t.isoformat(), external_round_id=f"synthetic-{game_slug}-{seed}-{i}",
            verification_status="synthetic", commit=False)
    con.commit(); return inserted
