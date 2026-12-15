import argparse, json, pathlib
from .db import init_db, connect, upsert_game, upsert_source
from .ingest import import_csv, data_quality
from .synthetic import generate
from .stats import load_rounds, summarize
from .models import compare
DB="data/crash_lab.sqlite3"
def seed_games(con):
    for p in sorted(pathlib.Path("configs/games").glob("*.json")):
        c=json.loads(p.read_text(encoding="utf-8"))
        upsert_game(con,c["slug"],c["name"],c.get("provider"),c.get("provider_status","unknown"),str(p),c.get("source_note"))
    upsert_source(con,"manual_csv","manual",False,"Hand-entered rounds from a lawful source")
    upsert_source(con,"screenshot_ocr","screenshot",False,"Screenshot OCR, human-reviewed")
    upsert_source(con,"synthetic_demo","synthetic",True,"SYNTHETIC demo data - not real rounds")
def main():
    ap=argparse.ArgumentParser(prog="crash_lab"); sub=ap.add_subparsers(dest="cmd",required=True)
    sub.add_parser("init"); sub.add_parser("seed-games"); sub.add_parser("quality")
    g=sub.add_parser("generate-synthetic"); g.add_argument("--rounds",type=int,default=2000); g.add_argument("--game",default=None)
    i=sub.add_parser("import-csv"); i.add_argument("path")
    a=sub.add_parser("analyze"); a.add_argument("--game",default="aviator")
    c=sub.add_parser("compare"); c.add_argument("--game",default="aviator")
    args=ap.parse_args(); con=init_db(DB)
    if args.cmd=="init": print("database ready:",DB)
    elif args.cmd=="seed-games": seed_games(con); print("games seeded")
    elif args.cmd=="quality": print(json.dumps(data_quality(con),ensure_ascii=False,indent=2))
    elif args.cmd=="generate-synthetic":
        seed_games(con)
        games=[args.game] if args.game else [r[0] for r in con.execute("SELECT slug FROM games ORDER BY slug")]
        print({g:generate(con,g,args.rounds) for g in games})
    elif args.cmd=="import-csv": seed_games(con); print(json.dumps(import_csv(con,args.path),ensure_ascii=False,indent=2))
    elif args.cmd=="analyze":
        df=load_rounds(con,args.game); print(json.dumps(summarize(df),ensure_ascii=False,indent=2,default=str))
    elif args.cmd=="compare":
        df=load_rounds(con,args.game); print(json.dumps(compare(df),ensure_ascii=False,indent=2,default=str))
if __name__=="__main__": main()
