-- ════════════════════════════════════════════════════════════════
-- MOROCCAN ROAD ACCIDENT PREVENTION & PREDICTION SYSTEM
-- Database Schema — MySQL 8+
-- ════════════════════════════════════════════════════════════════

CREATE DATABASE IF NOT EXISTS moroccan_accidents
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE moroccan_accidents;

-- ─────────────────────────────────────────
-- 1. REGIONS
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS regions (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    name_fr     VARCHAR(100) NOT NULL,
    name_ar     VARCHAR(100),
    population  INT UNSIGNED DEFAULT 0,
    area_km2    DECIMAL(10,2) DEFAULT 0,
    risk_score  DECIMAL(5,3) DEFAULT 0.000,
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_risk (risk_score),
    INDEX idx_name (name_fr)
) ENGINE=InnoDB;

-- ─────────────────────────────────────────
-- 2. ROADS
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS roads (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    name        VARCHAR(50) NOT NULL,
    type        ENUM('autoroute','national','regional','provincial','urban') NOT NULL,
    speed_limit INT UNSIGNED DEFAULT 60,
    num_lanes   TINYINT UNSIGNED DEFAULT 2,
    `condition` ENUM('Good','Fair','Poor','Under construction') DEFAULT 'Good',
    risk_level  DECIMAL(5,3) DEFAULT 0.000,
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_type (type),
    INDEX idx_risk (risk_level)
) ENGINE=InnoDB;

-- ─────────────────────────────────────────
-- 3. ACCIDENTS (main fact table)
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS accidents (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    accident_id     VARCHAR(20) UNIQUE NOT NULL,
    `date`          DATE NOT NULL,
    `time`          TIME NOT NULL,
    latitude        DECIMAL(10,8) NOT NULL,
    longitude       DECIMAL(11,8) NOT NULL,
    region_id       INT,
    road_id         INT,
    severity        TINYINT NOT NULL DEFAULT 1 COMMENT '1=light, 2=serious, 3=fatal',
    num_vehicles    TINYINT UNSIGNED DEFAULT 1,
    num_injured     SMALLINT UNSIGNED DEFAULT 0,
    num_dead        SMALLINT UNSIGNED DEFAULT 0,
    cause           VARCHAR(100),
    vehicle_type    VARCHAR(50),
    driver_age      TINYINT UNSIGNED,
    driver_gender   ENUM('Male','Female') DEFAULT 'Male',
    road_condition  VARCHAR(50),
    description     TEXT,
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (region_id) REFERENCES regions(id) ON DELETE SET NULL,
    FOREIGN KEY (road_id)   REFERENCES roads(id)   ON DELETE SET NULL,

    INDEX idx_date (date),
    INDEX idx_severity (severity),
    INDEX idx_region (region_id),
    INDEX idx_coords (latitude, longitude),
    INDEX idx_cause (cause),
    INDEX idx_date_severity (date, severity)
) ENGINE=InnoDB;

-- ─────────────────────────────────────────
-- 4. WEATHER CONDITIONS
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS weather_conditions (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    accident_id     INT NOT NULL,
    temperature     DECIMAL(5,2),
    humidity        TINYINT UNSIGNED,
    visibility      VARCHAR(20),
    rain            BOOLEAN DEFAULT FALSE,
    fog             BOOLEAN DEFAULT FALSE,
    wind_speed      DECIMAL(5,2),
    weather_desc    VARCHAR(50),
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (accident_id) REFERENCES accidents(id) ON DELETE CASCADE,
    INDEX idx_accident (accident_id)
) ENGINE=InnoDB;

-- ─────────────────────────────────────────
-- 5. PREDICTIONS
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS predictions (
    id                  INT AUTO_INCREMENT PRIMARY KEY,
    zone_id             INT NOT NULL,
    predicted_risk_score DECIMAL(5,3) NOT NULL,
    predicted_accidents  INT UNSIGNED DEFAULT 0,
    prediction_date     DATE NOT NULL,
    model_used          VARCHAR(50) NOT NULL,
    confidence          DECIMAL(5,3) DEFAULT 0.000,
    features_json       JSON,
    created_at          TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    INDEX idx_zone (zone_id),
    INDEX idx_date (prediction_date),
    INDEX idx_risk (predicted_risk_score)
) ENGINE=InnoDB;

-- ─────────────────────────────────────────
-- 6. ALERTS
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS alerts (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    zone_id     INT NOT NULL,
    severity    ENUM('RED','ORANGE','PREVENTIVE','IMMEDIATE') NOT NULL,
    message     TEXT NOT NULL,
    action_rec  TEXT,
    risk_score  DECIMAL(5,3),
    confidence  DECIMAL(5,3),
    sent_at     TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    sent_to     VARCHAR(255),
    status      ENUM('active','acknowledged','resolved','expired') DEFAULT 'active',
    resolved_at TIMESTAMP NULL,

    INDEX idx_zone (zone_id),
    INDEX idx_severity (severity),
    INDEX idx_status (status),
    INDEX idx_sent (sent_at)
) ENGINE=InnoDB;

-- ─────────────────────────────────────────
-- 7. RECOMMENDATIONS
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS recommendations (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    region_id   INT,
    road_id     INT,
    type        ENUM('infrastructure','enforcement','education','emergency','policy') NOT NULL,
    title       VARCHAR(200) NOT NULL,
    description TEXT NOT NULL,
    priority    ENUM('critical','high','medium','low') DEFAULT 'medium',
    estimated_cost VARCHAR(50),
    estimated_impact VARCHAR(200),
    status      ENUM('proposed','approved','in_progress','completed','rejected') DEFAULT 'proposed',
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    FOREIGN KEY (region_id) REFERENCES regions(id) ON DELETE SET NULL,
    FOREIGN KEY (road_id)   REFERENCES roads(id)   ON DELETE SET NULL,

    INDEX idx_priority (priority),
    INDEX idx_status (status),
    INDEX idx_type (type)
) ENGINE=InnoDB;

-- ─────────────────────────────────────────
-- 8. USERS (for dashboard access)
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS users (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    username    VARCHAR(50) UNIQUE NOT NULL,
    email       VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role        ENUM('admin','analyst','authority','viewer') DEFAULT 'viewer',
    last_login  TIMESTAMP NULL,
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    INDEX idx_role (role)
) ENGINE=InnoDB;

-- ════════════════════════════════════════════════════════════════
-- VIEWS for common queries
-- ════════════════════════════════════════════════════════════════

CREATE OR REPLACE VIEW v_accident_summary AS
SELECT
    a.id,
    a.accident_id,
    a.date,
    a.time,
    a.latitude,
    a.longitude,
    r.name_fr AS region_name,
    rd.name AS road_name,
    rd.type AS road_type,
    a.severity,
    a.num_injured,
    a.num_dead,
    a.cause,
    a.vehicle_type,
    a.driver_age,
    a.driver_gender,
    w.temperature,
    w.weather_desc,
    w.visibility
FROM accidents a
LEFT JOIN regions r ON a.region_id = r.id
LEFT JOIN roads rd ON a.road_id = rd.id
LEFT JOIN weather_conditions w ON w.accident_id = a.id;

CREATE OR REPLACE VIEW v_region_stats AS
SELECT
    r.id,
    r.name_fr,
    COUNT(a.id) AS total_accidents,
    SUM(a.num_dead) AS total_deaths,
    SUM(a.num_injured) AS total_injuries,
    AVG(a.severity) AS avg_severity,
    r.risk_score
FROM regions r
LEFT JOIN accidents a ON a.region_id = r.id
GROUP BY r.id, r.name_fr, r.risk_score;

CREATE OR REPLACE VIEW v_daily_stats AS
SELECT
    a.date,
    COUNT(*) AS accidents,
    SUM(a.num_dead) AS deaths,
    SUM(a.num_injured) AS injuries,
    AVG(a.severity) AS avg_severity
FROM accidents a
GROUP BY a.date
ORDER BY a.date;
