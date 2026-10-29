-- Additive Wash2Go Paystack/payment-settlement migration.
-- Run once against the existing Wash2Go database after taking a backup.
-- Existing bookings/payments are not backfilled as paid. Existing active
-- bookings remain legacy and must be reconciled by an administrator.

ALTER TABLE `washer_profiles`
  ADD COLUMN `paystack_recipient_code` VARCHAR(100) NULL,
  ADD COLUMN `payout_bank_name` VARCHAR(100) NULL,
  ADD COLUMN `payout_account_name` VARCHAR(100) NULL,
  ADD COLUMN `payout_account_last4` CHAR(4) NULL,
  ADD COLUMN `payout_recovery_balance` DECIMAL(10,2) NOT NULL DEFAULT 0,
  ADD CONSTRAINT `chk_washer_profiles_payout_recovery_balance`
    CHECK (`payout_recovery_balance` >= 0);

ALTER TABLE `bookings`
  MODIFY COLUMN `status`
    ENUM('pending','assigned','accepted','arrived','in_progress','completed','cancelled')
    NOT NULL DEFAULT 'pending',
  ADD COLUMN `arrived_at` DATETIME NULL;

ALTER TABLE `payments`
  ADD COLUMN `authorization_url` VARCHAR(500) NULL,
  ADD COLUMN `last_error` VARCHAR(255) NULL,
  ADD UNIQUE KEY `uq_payments_paystack_transaction` (`paystack_transaction_id`);

CREATE TABLE `booking_settlements` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `booking_id` INT NOT NULL,
  `payment_id` INT NOT NULL,
  `gross_amount` DECIMAL(10,2) NOT NULL,
  `commission_percent` DECIMAL(5,2) NOT NULL,
  `commission_amount` DECIMAL(10,2) NOT NULL,
  `washer_earnings` DECIMAL(10,2) NOT NULL,
  `callout_fee_paid` DECIMAL(10,2) NOT NULL DEFAULT 0,
  `refunded_amount` DECIMAL(10,2) NOT NULL DEFAULT 0,
  `washer_earnings_reversed_amount` DECIMAL(10,2) NOT NULL DEFAULT 0,
  `commission_reversed_amount` DECIMAL(10,2) NOT NULL DEFAULT 0,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_settlements_booking` (`booking_id`),
  UNIQUE KEY `uq_settlements_payment` (`payment_id`),
  CONSTRAINT `fk_settlements_booking`
    FOREIGN KEY (`booking_id`) REFERENCES `bookings` (`id`),
  CONSTRAINT `fk_settlements_payment`
    FOREIGN KEY (`payment_id`) REFERENCES `payments` (`id`),
  CONSTRAINT `chk_settlements_commission_percent`
    CHECK (`commission_percent` BETWEEN 0 AND 100),
  CONSTRAINT `chk_settlements_amounts`
    CHECK (`gross_amount` >= 0 AND `commission_amount` >= 0
      AND `washer_earnings` >= 0 AND `refunded_amount` >= 0
      AND `washer_earnings_reversed_amount` >= 0
      AND `commission_reversed_amount` >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE `commission_entries` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `settlement_id` INT NOT NULL,
  `event_key` VARCHAR(120) NOT NULL,
  `entry_type` ENUM('earned','reversed') NOT NULL,
  `amount` DECIMAL(10,2) NOT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_commission_event_key` (`event_key`),
  CONSTRAINT `fk_commission_entries_settlement`
    FOREIGN KEY (`settlement_id`) REFERENCES `booking_settlements` (`id`),
  CONSTRAINT `chk_commission_entries_amount` CHECK (`amount` >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE `payouts` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `booking_id` INT NOT NULL,
  `settlement_id` INT NOT NULL,
  `recipient_code` VARCHAR(100) NULL,
  `amount` DECIMAL(10,2) NOT NULL,
  `gross_earnings` DECIMAL(10,2) NOT NULL,
  `recovery_offset` DECIMAL(10,2) NOT NULL DEFAULT 0,
  `currency` CHAR(3) NOT NULL DEFAULT 'NGN',
  `status` ENUM('queued','processing','paid','blocked','review')
    NOT NULL DEFAULT 'queued',
  `next_attempt_at` DATETIME NULL,
  `last_error` VARCHAR(255) NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
    ON UPDATE CURRENT_TIMESTAMP,
  `paid_at` DATETIME NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_payouts_booking` (`booking_id`),
  KEY `idx_payouts_retry` (`status`,`next_attempt_at`),
  CONSTRAINT `fk_payouts_booking`
    FOREIGN KEY (`booking_id`) REFERENCES `bookings` (`id`),
  CONSTRAINT `fk_payouts_settlement`
    FOREIGN KEY (`settlement_id`) REFERENCES `booking_settlements` (`id`),
  CONSTRAINT `chk_payouts_amounts`
    CHECK (`amount` >= 0 AND `gross_earnings` >= 0
      AND `recovery_offset` >= 0
      AND `amount` + `recovery_offset` <= `gross_earnings`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE `payout_attempts` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `payout_id` INT NOT NULL,
  `reference` VARCHAR(100) NOT NULL,
  `amount` DECIMAL(10,2) NOT NULL,
  `status` ENUM('initiating','pending','otp','success','failed','reversed','uncertain')
    NOT NULL DEFAULT 'initiating',
  `paystack_transfer_id` VARCHAR(50) NULL,
  `transfer_code` VARCHAR(100) NULL,
  `last_error` VARCHAR(255) NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
    ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_payout_attempts_reference` (`reference`),
  UNIQUE KEY `uq_payout_attempts_transfer_id` (`paystack_transfer_id`),
  KEY `idx_payout_attempts_payout` (`payout_id`,`status`),
  CONSTRAINT `fk_payout_attempts_payout`
    FOREIGN KEY (`payout_id`) REFERENCES `payouts` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE `refunds` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `booking_id` INT NOT NULL,
  `payment_id` INT NOT NULL,
  `reference` VARCHAR(100) NOT NULL,
  `idempotency_key` VARCHAR(120) NULL,
  `amount` DECIMAL(10,2) NOT NULL,
  `reason` VARCHAR(255) NOT NULL,
  `status` ENUM('pending','queued','success','failed','review')
    NOT NULL DEFAULT 'pending',
  `paystack_refund_id` VARCHAR(50) NULL,
  `requested_by_user_id` INT NULL,
  `reviewed_by_user_id` INT NULL,
  `last_error` VARCHAR(255) NULL,
  `next_attempt_at` DATETIME NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `processed_at` DATETIME NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_refunds_reference` (`reference`),
  UNIQUE KEY `uq_refunds_idempotency_key` (`idempotency_key`),
  UNIQUE KEY `uq_refunds_paystack_refund_id` (`paystack_refund_id`),
  KEY `idx_refunds_booking` (`booking_id`,`status`),
  KEY `idx_refunds_retry` (`status`,`next_attempt_at`),
  CONSTRAINT `fk_refunds_booking`
    FOREIGN KEY (`booking_id`) REFERENCES `bookings` (`id`),
  CONSTRAINT `fk_refunds_payment`
    FOREIGN KEY (`payment_id`) REFERENCES `payments` (`id`),
  CONSTRAINT `fk_refunds_requester`
    FOREIGN KEY (`requested_by_user_id`) REFERENCES `users` (`id`),
  CONSTRAINT `fk_refunds_reviewer`
    FOREIGN KEY (`reviewed_by_user_id`) REFERENCES `users` (`id`),
  CONSTRAINT `chk_refunds_amount` CHECK (`amount` > 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE `paystack_webhook_events` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `payload_hash` CHAR(64) NOT NULL,
  `event_name` VARCHAR(80) NOT NULL,
  `reference` VARCHAR(100) NULL,
  `received_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_webhook_payload_hash` (`payload_hash`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
