-- =====================================================================
-- WASH2GO DATABASE SCHEMA (corrected design)
--
-- HOW TO RUN (MySQL Workbench):
--   1. First import your `state` and `lga` dump (the one you sent me).
--   2. Make sure your Wash2Go database is the selected/default schema
--      (double-click it in the left panel so its name turns bold),
--      or uncomment the USE line below and put your database name.
--   3. Open this file and click the lightning bolt (Execute All).
--
-- Run this on a database that has NO bookings/users yet. Part 2 creates
-- brand-new tables, so if you already created tables from your old
-- Workbench model, drop those first (they were: user, vehicle, booking,
-- payment, review, admin, wash_package, washer).
--
-- Conventions used everywhere:
--   * table names are plural, snake_case (users, bookings, ...)
--   * every table has a primary key called `id`
--   * foreign keys are named <thing>_id (customer_id, service_id, ...)
-- =====================================================================

-- USE wash2go;

-- =====================================================================
-- PART 1: Tidy the imported `state` and `lga` tables
-- =====================================================================

RENAME TABLE `state` TO `states`, `lga` TO `lgas`;

ALTER TABLE `states`
  CHANGE `state_id` `id` INT NOT NULL AUTO_INCREMENT,
  CHANGE `state_name` `name` VARCHAR(80) NOT NULL;

ALTER TABLE `states`
  CONVERT TO CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- lga.state_id was a different integer type from state.state_id
-- (signed vs unsigned), which makes a foreign key impossible. Fixed here.
ALTER TABLE `lgas`
  CHANGE `lga_id` `id` INT NOT NULL AUTO_INCREMENT,
  CHANGE `state_id` `state_id` INT NOT NULL,
  CHANGE `lga_name` `name` VARCHAR(50) NOT NULL;

ALTER TABLE `lgas`
  CONVERT TO CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

ALTER TABLE `lgas`
  ADD CONSTRAINT `fk_lgas_state`
  FOREIGN KEY (`state_id`) REFERENCES `states` (`id`);

-- Obvious data fixes (typos, stray spaces, one duplicate row)
UPDATE `states` SET `name` = 'Abuja (FCT)' WHERE `id` = 37;
UPDATE `states` SET `name` = 'Nasarawa'    WHERE `id` = 25;

UPDATE `lgas` SET `name` = 'Guyuk'          WHERE `id` = 23;
UPDATE `lgas` SET `name` = 'Anaocha'        WHERE `id` = 74;
UPDATE `lgas` SET `name` = 'Onitsha North'  WHERE `id` = 87;
UPDATE `lgas` SET `name` = 'Ekeremor'       WHERE `id` = 113;
UPDATE `lgas` SET `name` = 'Yenagoa'        WHERE `id` = 119;
UPDATE `lgas` SET `name` = 'Ikwo'           WHERE `id` = 218;
UPDATE `lgas` SET `name` = 'Shongom'        WHERE `id` = 284;
UPDATE `lgas` SET `name` = 'Obowo'          WHERE `id` = 300;
UPDATE `lgas` SET `name` = 'Albasu'         WHERE `id` = 366;
UPDATE `lgas` SET `name` = 'Owan East'      WHERE `id` = 239;
UPDATE `lgas` SET `name` = 'Badagry'        WHERE `id` = 508;
UPDATE `lgas` SET `name` = 'Surulere'       WHERE `id` = 522;
UPDATE `lgas` SET `name` = 'Saki East'      WHERE `id` = 661;

-- Row 784 is a duplicate of row 286 (both 'Ahiazu-Mbaise' in Imo State)
DELETE FROM `lgas` WHERE `id` = 784;


-- =====================================================================
-- PART 2: Create the Wash2Go tables
-- =====================================================================

-- ---------------------------------------------------------------------
-- users: ONE table for everyone who can log in.
-- The `role` column says whether they are a customer, washer or admin.
-- ---------------------------------------------------------------------
CREATE TABLE `users` (
  `id`            INT NOT NULL AUTO_INCREMENT,
  `full_name`     VARCHAR(100) NOT NULL,
  `email`         VARCHAR(150) NOT NULL,
  `phone`         VARCHAR(20)  NULL,
  `password_hash` VARCHAR(255) NOT NULL,
  `role`          ENUM('customer','washer','admin') NOT NULL DEFAULT 'customer',
  `is_active`     TINYINT(1) NOT NULL DEFAULT 1,
  `created_at`    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_users_email` (`email`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ---------------------------------------------------------------------
-- washer_profiles: extra details that only washers have.
-- One row per washer user. Admin approval lives here.
-- lga_id is NULL until the washer completes their profile.
-- ---------------------------------------------------------------------
CREATE TABLE `washer_profiles` (
  `id`              INT NOT NULL AUTO_INCREMENT,
  `user_id`         INT NOT NULL,
  `lga_id`          INT NULL,
  `approval_status` ENUM('pending','approved','suspended') NOT NULL DEFAULT 'pending',
  `is_available`    TINYINT(1) NOT NULL DEFAULT 1,
  `created_at`      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_washer_profiles_user` (`user_id`),
  CONSTRAINT `fk_washer_profiles_user`
    FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_washer_profiles_lga`
    FOREIGN KEY (`lga_id`) REFERENCES `lgas` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ---------------------------------------------------------------------
-- vehicles: cars that belong to a customer.
-- ---------------------------------------------------------------------
CREATE TABLE `vehicles` (
  `id`           INT NOT NULL AUTO_INCREMENT,
  `user_id`      INT NOT NULL,
  `make`         VARCHAR(50) NOT NULL,
  `model`        VARCHAR(50) NOT NULL,
  `year`         SMALLINT NULL,
  `plate_number` VARCHAR(20) NOT NULL,
  `image_path`   VARCHAR(255) NULL,
  `created_at`   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_vehicles_user_plate` (`user_id`, `plate_number`),
  CONSTRAINT `fk_vehicles_user`
    FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ---------------------------------------------------------------------
-- services: the wash packages customers can book (managed by admin).
-- We hide a service with is_active = 0 instead of deleting it,
-- because old bookings still point to it.
-- ---------------------------------------------------------------------
CREATE TABLE `services` (
  `id`               INT NOT NULL AUTO_INCREMENT,
  `name`             VARCHAR(100) NOT NULL,
  `description`      TEXT NULL,
  `price`            DECIMAL(10,2) NOT NULL,
  `duration_minutes` INT NOT NULL,
  `is_active`        TINYINT(1) NOT NULL DEFAULT 1,
  `created_at`       DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ---------------------------------------------------------------------
-- bookings: the heart of the app.
--   customer_id -> the customer (users.id)
--   washer_id   -> assigned washer (washer_profiles.id), NULL until assigned
--   price       -> copied from services.price when the booking is made,
--                  so later price changes never alter old bookings
--
-- status flow (proposed, confirm before we build routes):
--   pending -> assigned -> accepted -> in_progress -> completed
--   'cancelled' is allowed before in_progress
-- ---------------------------------------------------------------------
CREATE TABLE `bookings` (
  `id`           INT NOT NULL AUTO_INCREMENT,
  `customer_id`  INT NOT NULL,
  `vehicle_id`   INT NOT NULL,
  `service_id`   INT NOT NULL,
  `washer_id`    INT NULL,
  `lga_id`       INT NOT NULL,
  `address`      VARCHAR(255) NOT NULL,
  `scheduled_at` DATETIME NOT NULL,
  `price`        DECIMAL(10,2) NOT NULL,
  `status`       ENUM('pending','assigned','accepted','in_progress','completed','cancelled')
                 NOT NULL DEFAULT 'pending',
  `notes`        VARCHAR(500) NULL,
  `created_at`   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at`   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_bookings_customer` (`customer_id`),
  KEY `idx_bookings_washer_time` (`washer_id`, `scheduled_at`),
  CONSTRAINT `fk_bookings_customer`
    FOREIGN KEY (`customer_id`) REFERENCES `users` (`id`),
  CONSTRAINT `fk_bookings_vehicle`
    FOREIGN KEY (`vehicle_id`) REFERENCES `vehicles` (`id`),
  CONSTRAINT `fk_bookings_service`
    FOREIGN KEY (`service_id`) REFERENCES `services` (`id`),
  CONSTRAINT `fk_bookings_washer`
    FOREIGN KEY (`washer_id`) REFERENCES `washer_profiles` (`id`),
  CONSTRAINT `fk_bookings_lga`
    FOREIGN KEY (`lga_id`) REFERENCES `lgas` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ---------------------------------------------------------------------
-- payments: one row per Paystack payment ATTEMPT.
-- A booking can have several rows (e.g. a failed attempt, then a retry).
-- `reference` is the unique code we send to Paystack and verify later.
-- We never store card details.
-- ---------------------------------------------------------------------
CREATE TABLE `payments` (
  `id`                      INT NOT NULL AUTO_INCREMENT,
  `booking_id`              INT NOT NULL,
  `reference`               VARCHAR(100) NOT NULL,
  `amount`                  DECIMAL(10,2) NOT NULL,
  `currency`                CHAR(3) NOT NULL DEFAULT 'NGN',
  `status`                  ENUM('pending','success','failed','abandoned','refunded')
                            NOT NULL DEFAULT 'pending',
  `channel`                 VARCHAR(30) NULL,
  `paystack_transaction_id` VARCHAR(50) NULL,
  `created_at`              DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `paid_at`                 DATETIME NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_payments_reference` (`reference`),
  CONSTRAINT `fk_payments_booking`
    FOREIGN KEY (`booking_id`) REFERENCES `bookings` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ---------------------------------------------------------------------
-- reviews: optional, one review per completed booking.
-- The customer and washer are found through the booking.
-- ---------------------------------------------------------------------
CREATE TABLE `reviews` (
  `id`         INT NOT NULL AUTO_INCREMENT,
  `booking_id` INT NOT NULL,
  `rating`     TINYINT NOT NULL,
  `comment`    TEXT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_reviews_booking` (`booking_id`),
  CONSTRAINT `chk_reviews_rating` CHECK (`rating` BETWEEN 1 AND 5),
  CONSTRAINT `fk_reviews_booking`
    FOREIGN KEY (`booking_id`) REFERENCES `bookings` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


-- =====================================================================
-- PART 3: Sample services for testing (prices are placeholders: edit them)
-- =====================================================================
INSERT INTO `services` (`name`, `description`, `price`, `duration_minutes`) VALUES
('Basic Exterior Wash', 'Hand wash, rinse and dry of the car exterior.', 3000.00, 30),
('Interior Cleaning',   'Vacuuming plus dashboard and seat wipe-down.',   4000.00, 45),
('Full Wash',           'Exterior wash and interior cleaning together.',  6500.00, 75),
('Premium Detailing',   'Full wash, polish, wax and tyre shine.',        15000.00, 150);
