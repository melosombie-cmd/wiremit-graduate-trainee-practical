-- ============================================================
-- WIREMIT TRANSFER SERVICE
-- File: database/schema.sql
-- Purpose: Create the customers, recipients and transfers tables.
--
-- MONEY STORAGE:
-- SQLite does not have a true fixed-precision DECIMAL type.
-- Store all money as INTEGER CENTS to avoid floating-point errors.
-- Example: USD 100.00 is stored as 10000.
-- ============================================================

PRAGMA foreign_keys = ON;

CREATE TABLE customers (
    id          INTEGER PRIMARY KEY,
    full_name   TEXT NOT NULL CHECK (length(trim(full_name)) BETWEEN 1 AND 100),
    email       TEXT NOT NULL UNIQUE CHECK (length(trim(email)) > 0),
    created_at  TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
);

CREATE TABLE recipients (
    id          INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL,
    full_name   TEXT NOT NULL CHECK (length(trim(full_name)) BETWEEN 1 AND 100),
    created_at  TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),

    CONSTRAINT fk_recipient_customer
        FOREIGN KEY (customer_id) REFERENCES customers(id),

    -- The pair is unique so transfers can enforce recipient ownership.
    CONSTRAINT uq_recipient_customer UNIQUE (customer_id, id)
);

CREATE TABLE transfers (
    id          INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL,
    recipient_id INTEGER NOT NULL,

    -- All monetary columns are integer cents, not dollar amounts.
    amount      INTEGER NOT NULL CHECK (amount BETWEEN 1000 AND 100000),
    fee         INTEGER NOT NULL CHECK (fee >= 200),
    total       INTEGER NOT NULL CHECK (total = amount + fee),

    status      TEXT NOT NULL DEFAULT 'PENDING'
                CHECK (status IN ('PENDING', 'PAID', 'FAILED', 'CANCELLED')),

    created_at  TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),

    -- This composite FK prevents a customer using another customer's recipient.
    CONSTRAINT fk_transfer_recipient_owner
        FOREIGN KEY (customer_id, recipient_id)
        REFERENCES recipients(customer_id, id)
);

-- Indexes support the required customer and pending-transfer queries.
CREATE INDEX idx_transfers_customer_created
    ON transfers(customer_id, created_at DESC);

CREATE INDEX idx_transfers_status_created
    ON transfers(status, created_at);
