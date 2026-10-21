CREATE TABLE IF NOT EXISTS users (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(100) NOT NULL,
                    email VARCHAR(100) UNIQUE NOT NULL,
                    phone VARCHAR(20),
                    password_hash VARCHAR(200) NOT NULL
                );

CREATE TABLE IF NOT EXISTS crops (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(50) UNIQUE NOT NULL
                );

CREATE TABLE IF NOT EXISTS markets (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(100) NOT NULL,
                    location VARCHAR(100) NOT NULL,
                    lat FLOAT,
                    lng FLOAT,
                    spoilage_risk VARCHAR(20)
                );

CREATE TABLE IF NOT EXISTS sellers (
                    id SERIAL PRIMARY KEY,
                    market_id INTEGER REFERENCES markets(id),
                    name VARCHAR(100),
                    phone VARCHAR(20),
                    email VARCHAR(100),
                    address TEXT
                );

CREATE TABLE IF NOT EXISTS market_prices (
                    id SERIAL PRIMARY KEY,
                    market_id INTEGER REFERENCES markets(id),
                    crop_id INTEGER REFERENCES crops(id),
                    price_per_kg FLOAT NOT NULL,
                    date DATE NOT NULL,
                    is_predicted BOOLEAN DEFAULT FALSE,
                    UNIQUE(market_id, crop_id, date, is_predicted)
                );

CREATE TABLE IF NOT EXISTS farm_data (
                    id SERIAL PRIMARY KEY,
                    user_id INTEGER REFERENCES users(id),
                    crop_id INTEGER REFERENCES crops(id),
                    quantity_kg FLOAT,
                    harvest_date DATE,
                    location VARCHAR(200),
                    storage_details TEXT
                );

CREATE TABLE IF NOT EXISTS user_state (
                user_id INTEGER PRIMARY KEY REFERENCES users(id),
                data JSONB NOT NULL DEFAULT '{}'::jsonb
            );

CREATE TABLE IF NOT EXISTS imported_prices (
 user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
 crop TEXT NOT NULL, market TEXT NOT NULL, state TEXT NOT NULL, district TEXT NOT NULL,
 variety TEXT NOT NULL, report_date DATE NOT NULL, price DOUBLE PRECISION NOT NULL,
 source_file TEXT NOT NULL, uploaded_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 PRIMARY KEY(user_id,crop,market,state,district,variety,report_date)
);
