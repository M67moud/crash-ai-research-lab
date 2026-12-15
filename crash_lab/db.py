import sqlite3, pathlib
SCHEMA = """
CREATE TABLE IF NOT EXISTS games(
 id INTEGER PRIMARY KEY, slug TEXT UNIQUE NOT NULL, name TEXT NOT NULL,
 provider TEXT, provider_status TEXT NOT NULL DEFAULT 'unknown',
 config_path TEXT, notes TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS data_sources(
 id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL, kind TEXT NOT NULL,
 is_synthetic INTEGER NOT NULL DEFAULT 0, description TEXT);
CREATE TABLE IF NOT EXISTS images(
 id INTEGER PRIMARY KEY, path TEXT NOT NULL, sha256 TEXT UNIQUE,
 captured_at_utc TEXT, ocr_text TEXT, ocr_confidence REAL);
CREATE TABLE IF NOT EXISTS rounds(
 id INTEGER PRIMARY KEY,
 game_id INTEGER NOT NULL REFERENCES games(id),
 source_id INTEGER NOT NULL REFERENCES data_sources(id),
 external_round_id TEXT, multiplier REAL NOT NULL CHECK(multiplier>=1.0),
 occurred_at_utc TEXT NOT NULL, occurred_at_cairo TEXT NOT NULL,
 players_count INTEGER, total_bets REAL, total_cashouts REAL,
 verification_status TEXT NOT NULL DEFAULT 'unverified',
 ocr_confidence REAL, image_id INTEGER REFERENCES images(id),
 dedupe_key TEXT UNIQUE NOT NULL,
 created_at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS experiments(
 id INTEGER PRIMARY KEY, name TEXT NOT NULL, model_name TEXT NOT NULL,
 game_id INTEGER REFERENCES games(id), started_at TEXT, finished_at TEXT,
 params_json TEXT, metrics_json TEXT, notes TEXT);
CREATE INDEX IF NOT EXISTS idx_rounds_game_time ON rounds(game_id, occurred_at_utc);
CREATE INDEX IF NOT EXISTS idx_rounds_source ON rounds(source_id);
"""
def connect(path="data/crash_lab.sqlite3"):
    p=pathlib.Path(path); p.parent.mkdir(parents=True, exist_ok=True)
    con=sqlite3.connect(p); con.row_factory=sqlite3.Row
    con.execute("PRAGMA foreign_keys=ON"); return con
def init_db(path="data/crash_lab.sqlite3"):
    con=connect(path); con.executescript(SCHEMA); con.commit(); return con
def upsert_game(con, slug, name, provider=None, provider_status="unknown", config_path=None, notes=None):
    con.execute("""INSERT INTO games(slug,name,provider,provider_status,config_path,notes)
      VALUES(?,?,?,?,?,?) ON CONFLICT(slug) DO UPDATE SET name=excluded.name,
      provider=excluded.provider, provider_status=excluded.provider_status,
      config_path=excluded.config_path, notes=excluded.notes""",
      (slug,name,provider,provider_status,config_path,notes)); con.commit()
    return con.execute("SELECT id FROM games WHERE slug=?", (slug,)).fetchone()[0]
def upsert_source(con, name, kind, is_synthetic=False, description=None):
    con.execute("""INSERT INTO data_sources(name,kind,is_synthetic,description) VALUES(?,?,?,?)
      ON CONFLICT(name) DO UPDATE SET kind=excluded.kind,
      is_synthetic=excluded.is_synthetic, description=excluded.description""",
      (name,kind,int(is_synthetic),description)); con.commit()
    return con.execute("SELECT id FROM data_sources WHERE name=?", (name,)).fetchone()[0]
