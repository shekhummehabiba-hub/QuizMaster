-- Create an empty MySQL database, then configure DATABASE_URL and run:
-- python -m flask --app app init-db
-- SQLAlchemy creates the tables from app.py models. This file is only the database bootstrap.
CREATE DATABASE IF NOT EXISTS quizmaster_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
