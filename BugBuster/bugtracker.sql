-- BugBuster Database Schema
-- Run this script in MySQL to create the database and tables

CREATE DATABASE IF NOT EXISTS bugtracker;
USE bugtracker;

-- ---------------------------------------------------
-- Users table
-- ---------------------------------------------------
CREATE TABLE IF NOT EXISTS users (
    user_id    INT AUTO_INCREMENT PRIMARY KEY,
    name       VARCHAR(60)  NOT NULL,
    email      VARCHAR(80)  NOT NULL UNIQUE,
    password   VARCHAR(255) NOT NULL,               -- stored as hashed value
    role       ENUM('Tester', 'Developer') NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ---------------------------------------------------
-- Bugs table
-- ---------------------------------------------------
CREATE TABLE IF NOT EXISTS bugs (
    bug_id      INT AUTO_INCREMENT PRIMARY KEY,
    title       VARCHAR(100) NOT NULL,
    description TEXT,
    severity    ENUM('Critical', 'Major', 'Minor') NOT NULL,
    priority    ENUM('High', 'Medium', 'Low')      NOT NULL,
    status      ENUM('New', 'Open', 'Fixed', 'Closed') NOT NULL DEFAULT 'New',
    module      VARCHAR(50),
    reported_by INT NOT NULL,
    assigned_to INT,
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (reported_by) REFERENCES users(user_id),
    FOREIGN KEY (assigned_to) REFERENCES users(user_id)
);

-- ---------------------------------------------------
-- Audit log table
-- ---------------------------------------------------
CREATE TABLE IF NOT EXISTS audit_log (
    log_id     INT AUTO_INCREMENT PRIMARY KEY,
    bug_id     INT NOT NULL,
    old_status VARCHAR(20),
    new_status VARCHAR(20),
    changed_by INT NOT NULL,
    changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (bug_id)     REFERENCES bugs(bug_id),
    FOREIGN KEY (changed_by) REFERENCES users(user_id)
);

-- ---------------------------------------------------
-- Seed data – sample users (passwords are hashed)
-- Password for all sample users: "password123"
-- Hash generated with: werkzeug.security.generate_password_hash('password123')
-- ---------------------------------------------------
INSERT INTO users (name, email, password, role) VALUES
('Alice Tester',   'alice@bugbuster.com',
 'scrypt:32768:8:1$4czrXabINPHZuAIk$d6c6027b1f15e6470c20b3e44aaaf244e836913b2b37c03ccee2e1e4c3a9382257c8c57a23186c5f4732e7ac4778291227cf8205be2d70f3b5d0f025290afc06',
 'Tester'),
('Bob Developer',  'bob@bugbuster.com',
 'scrypt:32768:8:1$4czrXabINPHZuAIk$d6c6027b1f15e6470c20b3e44aaaf244e836913b2b37c03ccee2e1e4c3a9382257c8c57a23186c5f4732e7ac4778291227cf8205be2d70f3b5d0f025290afc06',
 'Developer'),
('Carol Tester',   'carol@bugbuster.com',
 'scrypt:32768:8:1$4czrXabINPHZuAIk$d6c6027b1f15e6470c20b3e44aaaf244e836913b2b37c03ccee2e1e4c3a9382257c8c57a23186c5f4732e7ac4778291227cf8205be2d70f3b5d0f025290afc06',
 'Tester'),
('Dave Developer', 'dave@bugbuster.com',
 'scrypt:32768:8:1$4czrXabINPHZuAIk$d6c6027b1f15e6470c20b3e44aaaf244e836913b2b37c03ccee2e1e4c3a9382257c8c57a23186c5f4732e7ac4778291227cf8205be2d70f3b5d0f025290afc06',
 'Developer');
