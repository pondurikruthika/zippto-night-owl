-- Zippto Night Owl SQL Queries (M1-M4)
SELECT COUNT(*) AS q1_delivered_orders FROM orders WHERE status = 'DELIVERED' AND is_test = FALSE;
