CREATE TABLE IF NOT EXISTS tickets (
    id SERIAL PRIMARY KEY,
    request_id VARCHAR(64) NOT NULL,
    requester_name TEXT NOT NULL,
    requester_email TEXT NOT NULL,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    category TEXT,
    priority TEXT,
    assigned_team TEXT,
    status TEXT NOT NULL DEFAULT 'queued',
    error_message TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_tickets_request_id ON tickets(request_id);

CREATE TABLE IF NOT EXISTS audit_logs (
    id SERIAL PRIMARY KEY,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    service_name VARCHAR(50) NOT NULL,
    request_id VARCHAR(64) NOT NULL,
    action VARCHAR(80) NOT NULL,
    status VARCHAR(20) NOT NULL,
    source VARCHAR(80) NOT NULL,
    payload TEXT
);

CREATE INDEX IF NOT EXISTS idx_audit_logs_request_id ON audit_logs(request_id);
CREATE INDEX IF NOT EXISTS idx_audit_logs_timestamp ON audit_logs(timestamp);

CREATE TABLE IF NOT EXISTS request_states (
    id SERIAL PRIMARY KEY,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    request_id VARCHAR(64) NOT NULL,
    state VARCHAR(30) NOT NULL CHECK (state IN ('RECEIVED', 'AUTHENTICATED', 'QUEUED', 'CONSUMED', 'PROCESSED', 'FAILED')),
    service_name VARCHAR(50) NOT NULL,
    status VARCHAR(20) NOT NULL,
    source VARCHAR(80) NOT NULL,
    details TEXT
);

CREATE INDEX IF NOT EXISTS idx_request_states_request_id ON request_states(request_id);
CREATE INDEX IF NOT EXISTS idx_request_states_state ON request_states(state);
CREATE INDEX IF NOT EXISTS idx_request_states_timestamp ON request_states(timestamp);
