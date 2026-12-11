-- ============================================================
-- WIREMIT TRANSFER SERVICE
-- File: database/sample_data.sql
-- Purpose: Insert the assessment's minimum sample records.
--
-- All money values are integer cents:
-- USD 100.00 = 10000; USD 3.00 = 300.
-- Timestamps are UTC and relative to the time this script runs.
-- ============================================================

PRAGMA foreign_keys = ON;

INSERT INTO customers (id, full_name, email, created_at) VALUES
(1, 'John Banda', 'john@example.com', strftime('%Y-%m-%dT%H:%M:%fZ', 'now', '-30 days')),
(2, 'Mary Moyo', 'mary@example.com', strftime('%Y-%m-%dT%H:%M:%fZ', 'now', '-20 days')),
(3, 'Peter Ndlovu', 'peter@example.com', strftime('%Y-%m-%dT%H:%M:%fZ', 'now', '-10 days'));

INSERT INTO recipients (id, customer_id, full_name, created_at) VALUES
(1, 1, 'David Banda', strftime('%Y-%m-%dT%H:%M:%fZ', 'now', '-25 days')),
(2, 1, 'Sarah Banda', strftime('%Y-%m-%dT%H:%M:%fZ', 'now', '-24 days')),
(3, 2, 'James Moyo', strftime('%Y-%m-%dT%H:%M:%fZ', 'now', '-18 days')),
(4, 2, 'Grace Moyo', strftime('%Y-%m-%dT%H:%M:%fZ', 'now', '-17 days'));

INSERT INTO transfers
    (id, customer_id, recipient_id, amount, fee, total, status, created_at)
VALUES
-- Customer 1: John Banda
(1, 1, 1, 10000, 300, 10300, 'PENDING',
 strftime('%Y-%m-%dT%H:%M:%fZ', 'now', '-2 hours')),
(2, 1, 2, 5000, 200, 5200, 'PAID',
 strftime('%Y-%m-%dT%H:%M:%fZ', 'now', '-30 minutes')),
(3, 1, 1, 100000, 3000, 103000, 'FAILED',
 strftime('%Y-%m-%dT%H:%M:%fZ', 'now', '-2 days')),
(4, 1, 2, 1000, 200, 1200, 'CANCELLED',
 strftime('%Y-%m-%dT%H:%M:%fZ', 'now', '-5 days')),
(5, 1, 1, 6667, 200, 6867, 'PENDING',
 strftime('%Y-%m-%dT%H:%M:%fZ', 'now', '-90 minutes')),

-- Customer 2: Mary Moyo
(6, 2, 3, 20000, 600, 20600, 'PAID',
 strftime('%Y-%m-%dT%H:%M:%fZ', 'now', '-3 hours')),
(7, 2, 4, 2000, 200, 2200, 'PENDING',
 strftime('%Y-%m-%dT%H:%M:%fZ', 'now', '-20 minutes')),
(8, 2, 3, 50000, 1500, 51500, 'FAILED',
 strftime('%Y-%m-%dT%H:%M:%fZ', 'now', '-40 days')),
(9, 2, 4, 7500, 225, 7725, 'PAID',
 strftime('%Y-%m-%dT%H:%M:%fZ', 'now', '-10 days')),
(10, 2, 3, 1000, 200, 1200, 'CANCELLED',
 strftime('%Y-%m-%dT%H:%M:%fZ', 'now', '-45 days'));
