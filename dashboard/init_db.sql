-- AV-PAP Database Schema

CREATE TABLE IF NOT EXISTS sla_probes (
    id SERIAL PRIMARY KEY,
    endpoint VARCHAR(255) NOT NULL,
    status_code INTEGER,
    response_time_ms INTEGER,
    is_error BOOLEAN DEFAULT FALSE,
    error_message TEXT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS security_scans (
    id SERIAL PRIMARY KEY,
    target_url VARCHAR(255) NOT NULL,
    issue_type VARCHAR(50) NOT NULL,
    details TEXT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS daily_sla_aggregations (
    id SERIAL PRIMARY KEY,
    date DATE NOT NULL UNIQUE,
    total_requests INTEGER DEFAULT 0,
    successful_requests INTEGER DEFAULT 0,
    average_latency_ms NUMERIC(10, 2),
    uptime_percentage NUMERIC(5, 2),
    security_issues_found INTEGER DEFAULT 0,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Index for faster querying
CREATE INDEX idx_sla_probes_timestamp ON sla_probes(timestamp);
CREATE INDEX idx_security_scans_timestamp ON security_scans(timestamp);
