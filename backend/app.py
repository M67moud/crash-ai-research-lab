"""FastAPI backend: system status, data quality, and the three labs (read-only summaries).
Research only: no betting, no account control, no scraping."""
import os, sqlite3
from fastapi import FastAPI
app = FastAPI(title="CRASH AI RESEARCH LAB")
@app.get("/health")
def health():
    return {"status": "ok", "database_configured": bool(os.getenv("DATABASE_URL"))}
@app.get("/api/status")
def status():
    return {"service": "crash-ai-research-lab", "cost_limit_usd": 0,
            "labs": ["statistical_lab", "fairness_lab", "predictive_lab"],
            "note": "Synthetic data is labelled; past rounds do not reveal the next round."}
@app.get("/api/data-quality")
def data_quality():
    # Local SQLite fallback for development; production uses Neon PostgreSQL via DATABASE_URL.
    path = os.getenv("SQLITE_PATH", "data/crash_lab.sqlite3")
    if not os.path.exists(path):
        return {"rounds": 0, "note": "no local database yet"}
    con = sqlite3.connect(path)
    try:
        rounds = con.execute("SELECT COUNT(*) FROM rounds").fetchone()[0]
        synthetic = con.execute("""SELECT COUNT(*) FROM rounds r
            JOIN data_sources s ON s.id=r.source_id WHERE s.is_synthetic=1""").fetchone()[0]
        return {"rounds": rounds, "synthetic_rounds": synthetic, "real_rounds": rounds - synthetic}
    finally:
        con.close()
@app.get("/api/labs/statistical")
def statistical_lab():
    return {"lab": "statistical", "tools": ["distribution", "autocorrelation", "runs_test", "ks", "chi_square"]}
@app.get("/api/labs/fairness")
def fairness_lab():
    return {"lab": "fairness", "note": "Verification only from data the game UI lawfully exposes; nothing is assumed."}
@app.get("/api/labs/predictive")
def predictive_lab():
    return {"lab": "predictive", "note": "Temporal-split comparison vs baselines; no predictive claim without beating baselines on unseen data."}
