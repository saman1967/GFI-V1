CREATE TABLE IF NOT EXISTS gfi_sources (
  id BIGSERIAL PRIMARY KEY,
  name VARCHAR(160) NOT NULL UNIQUE,
  category VARCHAR(60) NOT NULL,
  base_url TEXT,
  enabled BOOLEAN NOT NULL DEFAULT TRUE,
  reliability_weight DOUBLE PRECISION NOT NULL DEFAULT 0.5 CHECK (reliability_weight BETWEEN 0 AND 1),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS gfi_events (
  id BIGSERIAL PRIMARY KEY,
  title VARCHAR(500) NOT NULL,
  summary TEXT,
  category VARCHAR(80) NOT NULL,
  country_code CHAR(2),
  region VARCHAR(160),
  source_url TEXT,
  published_at TIMESTAMPTZ,
  detected_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  verification_status VARCHAR(30) NOT NULL DEFAULT 'unverified',
  raw_metadata JSONB NOT NULL DEFAULT '{}'::jsonb
);
CREATE INDEX IF NOT EXISTS idx_gfi_events_country_time ON gfi_events(country_code, detected_at DESC);
CREATE INDEX IF NOT EXISTS idx_gfi_events_category ON gfi_events(category);

CREATE TABLE IF NOT EXISTS gfi_event_sources (
  event_id BIGINT NOT NULL REFERENCES gfi_events(id) ON DELETE CASCADE,
  source_id BIGINT NOT NULL REFERENCES gfi_sources(id),
  source_record_id VARCHAR(200),
  source_url TEXT,
  observed_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  PRIMARY KEY(event_id, source_id, source_record_id)
);

CREATE TABLE IF NOT EXISTS gfi_predictions (
  id BIGSERIAL PRIMARY KEY,
  event_type VARCHAR(80) NOT NULL,
  country_code CHAR(2),
  horizon VARCHAR(30) NOT NULL,
  probability DOUBLE PRECISION CHECK (probability IS NULL OR (probability >= 0 AND probability <= 1)),
  impact_level VARCHAR(30) NOT NULL DEFAULT 'unknown',
  confidence_level VARCHAR(30) NOT NULL DEFAULT 'unassessed',
  status VARCHAR(30) NOT NULL DEFAULT 'research',
  explanation TEXT,
  model_version VARCHAR(80) NOT NULL DEFAULT 'untrained',
  valid_until TIMESTAMPTZ,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_gfi_predictions_country_time ON gfi_predictions(country_code, created_at DESC);

CREATE TABLE IF NOT EXISTS gfi_evidence (
  id BIGSERIAL PRIMARY KEY,
  prediction_id BIGINT NOT NULL REFERENCES gfi_predictions(id) ON DELETE CASCADE,
  source_id BIGINT REFERENCES gfi_sources(id),
  evidence_type VARCHAR(60) NOT NULL,
  description TEXT NOT NULL,
  source_url TEXT,
  observed_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS gfi_alerts (
  id BIGSERIAL PRIMARY KEY,
  prediction_id BIGINT REFERENCES gfi_predictions(id),
  severity VARCHAR(30) NOT NULL,
  title VARCHAR(300) NOT NULL,
  message TEXT NOT NULL,
  is_official BOOLEAN NOT NULL DEFAULT FALSE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS gfi_model_versions (
  id BIGSERIAL PRIMARY KEY,
  model_name VARCHAR(120) NOT NULL,
  version VARCHAR(80) NOT NULL,
  model_type VARCHAR(80) NOT NULL,
  training_window JSONB NOT NULL DEFAULT '{}'::jsonb,
  metrics JSONB NOT NULL DEFAULT '{}'::jsonb,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  UNIQUE(model_name, version)
);

CREATE TABLE IF NOT EXISTS gfi_forecast_outcomes (
  id BIGSERIAL PRIMARY KEY,
  prediction_id BIGINT NOT NULL REFERENCES gfi_predictions(id),
  outcome VARCHAR(30) NOT NULL,
  observed_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  verification_source TEXT,
  notes TEXT
);

CREATE TABLE IF NOT EXISTS gfi_accuracy_metrics (
  id BIGSERIAL PRIMARY KEY,
  model_version VARCHAR(80) NOT NULL,
  event_category VARCHAR(80) NOT NULL,
  sample_count INTEGER NOT NULL DEFAULT 0,
  brier_score DOUBLE PRECISION,
  precision_score DOUBLE PRECISION,
  recall_score DOUBLE PRECISION,
  calibration_error DOUBLE PRECISION,
  calculated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS gfi_audit_logs (
  id BIGSERIAL PRIMARY KEY,
  actor VARCHAR(160),
  action VARCHAR(120) NOT NULL,
  entity_type VARCHAR(80),
  entity_id VARCHAR(100),
  details JSONB NOT NULL DEFAULT '{}'::jsonb,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);


CREATE TABLE IF NOT EXISTS gfi_source_runs (
  id BIGSERIAL PRIMARY KEY,
  source_name VARCHAR(160) NOT NULL,
  status VARCHAR(20) NOT NULL,
  records_ingested INTEGER NOT NULL DEFAULT 0,
  error_message TEXT,
  checked_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_gfi_source_runs_name_time
  ON gfi_source_runs(source_name, checked_at DESC);
