SELECT
    COUNT(*) AS assignment_rows,
    COUNT(DISTINCT customer_id) AS unique_customers,
    COUNT(*) - COUNT(DISTINCT customer_id) AS duplicate_assignments
FROM experiment_assignment
WHERE assigned_at >= '2026-09-28'
  AND assigned_at < '2026-11-23';

SELECT
    experiment_group,
    COUNT(*) AS assignment_rows,
    COUNT(DISTINCT customer_id) AS unique_customers
FROM experiment_assignment
WHERE assigned_at >= '2026-09-28'
  AND assigned_at < '2026-11-23'
GROUP BY experiment_group;
