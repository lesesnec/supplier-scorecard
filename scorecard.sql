-- Supplier scorecard. Tables: receipts, ncrs (see generate_sample.py for columns).

-- name: scorecard
WITH r AS (
    SELECT supplier, COUNT(*) AS receipts,
           SUM(received_date > promised_date) AS late
    FROM receipts GROUP BY supplier
), n AS (
    SELECT supplier,
           COUNT(*) AS ncrs_all,
           SUM(cause = 'supplier') AS ncrs_supplier,
           COUNT(DISTINCT CASE WHEN cause = 'supplier' THEN receipt_id END) AS receipts_with_supplier_defect,
           SUM(cause = 'supplier' AND found_at <> 'incoming') AS escapes
    FROM ncrs GROUP BY supplier
)
SELECT r.supplier, r.receipts,
       ROUND(1.0 * (r.receipts - r.late) / r.receipts, 3) AS on_time_rate,
       COALESCE(n.ncrs_all, 0) AS ncrs_all,
       ROUND(1.0 * COALESCE(n.ncrs_all, 0) / r.receipts, 3) AS raw_ncrs_per_receipt,
       COALESCE(n.ncrs_supplier, 0) AS ncrs_supplier,
       COALESCE(n.receipts_with_supplier_defect, 0) AS bad_receipts,
       COALESCE(n.escapes, 0) AS escapes
FROM r LEFT JOIN n USING (supplier)
ORDER BY r.supplier;

-- name: cause_mix
SELECT supplier, cause, COUNT(*) AS ncrs FROM ncrs GROUP BY supplier, cause ORDER BY supplier, ncrs DESC;
