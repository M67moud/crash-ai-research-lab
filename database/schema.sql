-- PostgreSQL schema (Neon / Oracle / local Docker). Mirrors the SQLite schema.
CREATE TABLE IF NOT EXISTS games(
 id BIGSERIAL PRIMARY KEY, slug TEXT UNIQUE NOT NULL, name TEXT NOT NULL,
 provider TEXT, provider_status TEXT NOT NULL DEFAULT 'unknown',
 config_path TEXT, notes TEXT, created_at TIMESTAMPTZ DEFAULT now());
CREATE TABLE IF NOT EXISTS data_sources(
 id BIGSERIAL PRIMARY KEY, name TEXT UNIQUE NOT NULL, kind TEXT NOT NULL,
 is_synthetic BOOLEAN NOT NULL DEFAULT FALSE, description TEXT);
CREATE TABLE IF NOT EXISTS images(
 id BIGSERIAL PRIMARY KEY, path TEXT NOT NULL, sha256 TEXT UNIQUE,
 captured_at_utc TIMESTAMPTZ, ocr_text TEXT, ocr_confidence REAL);
CREATE TABLE IF NOT EXISTS rounds(
 id BIGSERIAL PRIMARY KEY,
 game_id BIGINT NOT NULL REFERENCES games(id),
 source_id BIGINT NOT NULL REFERENCES data_sources(id),
 external_round_id TEXT, multiplier NUMERIC NOT NULL CHECK(multiplier>=1.0),
 occurred_at_utc TIMESTAMPTZ NOT NULL, occurred_at_cairo TIMESTAMPTZ NOT NULL,
 players_count INTEGER, total_bets NUMERIC, total_cashouts NUMERIC,
 verification_status TEXT NOT NULL DEFAULT 'unverified',
 ocr_confidence REAL, image_id BIGINT REFERENCES images(id),
 dedupe_key TEXT UNIQUE NOT NULL, created_at TIMESTAMPTZ DEFAULT now());
CREATE TABLE IF NOT EXISTS experiments(
 id BIGSERIAL PRIMARY KEY, name TEXT NOT NULL, model_name TEXT NOT NULL,
 game_id BIGINT REFERENCES games(id), started_at TIMESTAMPTZ, finished_at TIMESTAMPTZ,
 params_json JSONB, metrics_json JSONB, notes TEXT);
CREATE INDEX IF NOT EXISTS idx_rounds_game_time ON rounds(game_id, occurred_at_utc);
