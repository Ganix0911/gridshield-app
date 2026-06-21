-- GridShield Database Schema
-- Creates tables and seeds initial substation data

CREATE TABLE IF NOT EXISTS substations (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    location VARCHAR(200) NOT NULL,
    status VARCHAR(20) DEFAULT 'normal'
);

CREATE TABLE IF NOT EXISTS telemetry (
    id SERIAL PRIMARY KEY,
    substation_id INTEGER REFERENCES substations(id),
    voltage FLOAT,
    current_amp FLOAT,
    temperature FLOAT,
    status VARCHAR(20) DEFAULT 'normal',
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create index for faster telemetry queries
CREATE INDEX IF NOT EXISTS idx_telemetry_substation ON telemetry(substation_id);
CREATE INDEX IF NOT EXISTS idx_telemetry_timestamp ON telemetry(timestamp DESC);

-- Seed data: 5 substations
INSERT INTO substations (name, location, status)
SELECT * FROM (VALUES
    ('Substation Alpha', 'New Delhi, Sector 14', 'normal'),
    ('Substation Beta',  'Mumbai, Andheri East', 'normal'),
    ('Substation Gamma', 'Bangalore, Whitefield', 'normal'),
    ('Substation Delta', 'Chennai, T. Nagar', 'normal'),
    ('Substation Epsilon', 'Kolkata, Salt Lake', 'normal')
) AS seed(name, location, status)
WHERE NOT EXISTS (SELECT 1 FROM substations);
