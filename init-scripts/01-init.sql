-- Database initialization script for PostgreSQL
-- This script will be executed when the PostgreSQL container starts for the first time

-- Create extensions if needed
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create indexes for better performance (will be created by SQLAlchemy, but good to have as backup)
-- Note: The actual tables will be created by the FastAPI application using SQLAlchemy

-- You can add any additional database setup here
-- For example, creating additional users, setting up permissions, etc.

-- Create a read-only user for monitoring (optional)
-- CREATE USER monitoring_user WITH PASSWORD 'monitoring_password';
-- GRANT CONNECT ON DATABASE user_management TO monitoring_user;
-- GRANT USAGE ON SCHEMA public TO monitoring_user;
-- GRANT SELECT ON ALL TABLES IN SCHEMA public TO monitoring_user;
-- ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO monitoring_user;