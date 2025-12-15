CREATE TABLE IF NOT EXISTS locations (
id SERIAL PRIMARY KEY,
label TEXT,
lat DOUBLE PRECISION NOT NULL,
lon DOUBLE PRECISION NOT NULL,
created_at TIMESTAMP WITH TIME ZONE DEFAULT now()
);


CREATE TABLE IF NOT EXISTS weather_points (
id BIGSERIAL PRIMARY KEY,
location_id INTEGER NOT NULL REFERENCES locations(id) ON DELETE CASCADE,
ts TIMESTAMP WITH TIME ZONE NOT NULL, -- the timestep the data applies to (UTC)
retrieved_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now(),
is_forecast BOOLEAN NOT NULL,
temperature_c DOUBLE PRECISION,
wind_speed_m_s DOUBLE PRECISION,
humidity_percent DOUBLE PRECISION,
precip_mm DOUBLE PRECISION,
raw_json JSONB,
UNIQUE(location_id, ts, is_forecast)
);


-- populate the 10 requested locations
INSERT INTO locations (label, lat, lon) VALUES
('loc-1', 25.8600, -97.4200),
('loc-2', 25.9000, -97.5200),
('loc-3', 25.9000, -97.4800),
('loc-4', 25.9000, -97.4400),
('loc-5', 25.9000, -97.4000),
('loc-6', 25.9200, -97.3800),
('loc-7', 25.9400, -97.5400),
('loc-8', 25.9400, -97.5200),
('loc-9', 25.9400, -97.4800),
('loc-10',25.9400, -97.4400)
ON CONFLICT DO NOTHING;