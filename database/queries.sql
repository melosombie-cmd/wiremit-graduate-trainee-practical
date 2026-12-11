-- ============================================================
-- WIREMIT TRANSFER SERVICE
-- File: database/queries.sql
-- Purpose: The three SQL queries requested in Task 1.
--
-- Monetary columns are stored as integer cents.
-- Divide by 100.0 when displaying USD.
-- ============================================================

-- QUERY A:
-- List PENDING transfers older than one hour, with customer
-- and recipient names. Expected sample result: transfers 1 and 5.

SELECT
    t.id AS transfer_id,
    c.full_name AS customer_name,
    r.full_name AS recipient_name,
    t.amount / 100.0 AS amount_usd,
    t.fee / 100.0 AS fee_usd,
    t.total / 100.0 AS total_usd,
    t.status,
    t.created_at
FROM transfers AS t
JOIN customers AS c
    ON c.id = t.customer_id
JOIN recipients AS r
    ON r.id = t.recipient_id
   AND r.customer_id = t.customer_id
WHERE t.status = 'PENDING'
  AND t.created_at < strftime('%Y-%m-%dT%H:%M:%fZ', 'now', '-1 hour')
ORDER BY t.created_at ASC;


-- QUERY B:
-- Show total transfer amounts and fees per customer for the
-- current calendar month, highest total amount first.
-- This includes all statuses because the brief does not specify
-- a status filter. The totals are displayed in USD.

SELECT
    c.id AS customer_id,
    c.full_name AS customer_name,
    SUM(t.amount) / 100.0 AS total_amount_usd,
    SUM(t.fee) / 100.0 AS total_fees_usd
FROM customers AS c
JOIN transfers AS t
    ON t.customer_id = c.id
WHERE t.created_at >= strftime('%Y-%m-%dT%H:%M:%fZ', 'now', 'start of month')
  AND t.created_at < strftime('%Y-%m-%dT%H:%M:%fZ', 'now', 'start of month', '+1 month')
GROUP BY c.id, c.full_name
ORDER BY SUM(t.amount) DESC;


-- QUERY C:
-- List customers who have never sent a transfer.
-- Expected sample result: Peter Ndlovu.

SELECT
    c.id,
    c.full_name,
    c.email
FROM customers AS c
WHERE NOT EXISTS (
    SELECT 1
    FROM transfers AS t
    WHERE t.customer_id = c.id
)
ORDER BY c.id;
