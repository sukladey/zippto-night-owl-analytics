WITH ranked_assignments AS (
    SELECT
        customer_id,
        experiment_group,
        ROW_NUMBER() OVER (
            PARTITION BY customer_id
            ORDER BY assigned_at
        ) AS rn
    FROM experiment_assignment
    WHERE assigned_at >= '2026-09-28'
      AND assigned_at < '2026-11-23'
),
assignments AS (
    SELECT customer_id, experiment_group
    FROM ranked_assignments
    WHERE rn = 1
)
SELECT
    a.experiment_group,
    COUNT(*) AS assigned_users,
    ROUND(AVG(c.age), 2) AS average_customer_age,
    COUNT(DISTINCT c.city) AS represented_cities
FROM assignments a
INNER JOIN customers c
    ON a.customer_id = c.customer_id
GROUP BY a.experiment_group;
