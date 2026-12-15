import csv, hashlib
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
CAIRO=ZoneInfo("Africa/Cairo")
def parse_time(value):
    """Naive times are Africa/Cairo; aware times keep their zone. Returns (utc_iso, cairo_iso)."""
    dt=datetime.fromisoformat(str(value).strip().replace("Z","+00:00"))
    if dt.tzinfo is None: dt=dt.replace(tzinfo=CAIRO)
    return dt.astimezone(timezone.utc).isoformat(), dt.astimezone(CAIRO).isoformat()
def _opt_float(v):
    return None if v is None or str(v).strip()=="" else float(v)
def _opt_int(v):
    return None if v is None or str(v).strip()=="" else int(float(v))
def insert_round(con, game_slug, source_name, multiplier, occurred_at,
                 external_round_id=None, players_count=None, total_bets=None,
                 total_cashouts=None, verification_status="unverified",
                 ocr_confidence=None, image_id=None, commit=True):
    m=float(multiplier)
    if not (1.0 <= m <= 100000): raise ValueError(f"multiplier out of range: {m}")
    if ocr_confidence is not None and not (0 <= float(ocr_confidence) <= 1):
        raise ValueError("ocr_confidence must be between 0 and 1")
    game=con.execute("SELECT id FROM games WHERE slug=?", (game_slug,)).fetchone()
    if game is None: raise ValueError(f"unknown game slug: {game_slug}")
    source=con.execute("SELECT id FROM data_sources WHERE name=?", (source_name,)).fetchone()
    if source is None: raise ValueError(f"unknown source: {source_name}")
    utc_iso, cairo_iso = parse_time(occurred_at)
    key_src = f"{game_slug}|{external_round_id}" if external_round_id else \
              f"{game_slug}|{source_name}|{utc_iso}|{m}"
    dedupe=hashlib.sha256(key_src.encode()).hexdigest()
    cur=con.execute("""INSERT OR IGNORE INTO rounds(game_id,source_id,external_round_id,
      multiplier,occurred_at_utc,occurred_at_cairo,players_count,total_bets,total_cashouts,
      verification_status,ocr_confidence,image_id,dedupe_key) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)""",
      (game[0],source[0],external_round_id or None,m,utc_iso,cairo_iso,players_count,
       total_bets,total_cashouts,verification_status,ocr_confidence,image_id,dedupe))
    if commit: con.commit()
    return cur.rowcount==1
def import_csv(con, path, source_name="manual_csv"):
    inserted=duplicates=0; errors=[]
    with open(path, newline="", encoding="utf-8-sig") as f:
        for i,row in enumerate(csv.DictReader(f), start=2):
            try:
                ok=insert_round(con, row["game_slug"].strip(), source_name,
                    row["multiplier"], row["occurred_at"],
                    external_round_id=(row.get("external_round_id") or "").strip() or None,
                    players_count=_opt_int(row.get("players_count")),
                    total_bets=_opt_float(row.get("total_bets")),
                    total_cashouts=_opt_float(row.get("total_cashouts")),
                    verification_status=(row.get("verification_status") or "unverified").strip(),
                    ocr_confidence=_opt_float(row.get("ocr_confidence")), commit=False)
                inserted += ok; duplicates += (not ok)
            except Exception as e: errors.append({"line":i,"error":str(e)})
    con.commit()
    return {"inserted":inserted,"duplicates":duplicates,"errors":errors}
def data_quality(con):
    q=lambda sql: con.execute(sql).fetchone()[0]
    return {"rounds":q("SELECT COUNT(*) FROM rounds"),
      "games":q("SELECT COUNT(*) FROM games"),
      "synthetic_rounds":q("SELECT COUNT(*) FROM rounds r JOIN data_sources s ON s.id=r.source_id WHERE s.is_synthetic=1"),
      "missing_players":q("SELECT COUNT(*) FROM rounds WHERE players_count IS NULL"),
      "missing_external_id":q("SELECT COUNT(*) FROM rounds WHERE external_round_id IS NULL"),
      "unverified":q("SELECT COUNT(*) FROM rounds WHERE verification_status='unverified'")}
