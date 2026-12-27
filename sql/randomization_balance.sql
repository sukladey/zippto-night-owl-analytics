WITH ranked_assignments AS (
    SELECT
        customer_id,
        experiment_group,
        assigned_at,
        ROW_NUMBER() OVER (
            PARTITION BY customer_id
            ORDER BY assigned_at
        ) AS rn
    FROM experiment_assignment
    WHERE assigned_at >= '2026-09-28'
      AND assigned_at < '2026-11-23'
),
assignments AS (
    SELECT customer_id, experiment_group, assigned_at
    FROM ranked_assignments
    WHERE rn = 1
)
SELECT
    a.experiment_group,
    COUNT(*) AS assigned_users,
    COUNT(DISTINCT c.city) AS represented_cities,
    ROUND(AVG(DATEDIFF(a.assigned_at, c.signup_date)), 2)
        AS avg_days_since_signup,
    MIN(c.signup_date) AS earliest_signup,
    MAX(c.signup_date) AS latest_signup
FROM assignments a
INNER JOIN customers c
    ON a.customer_id = c.customer_id
GROUP BY a.experiment_group
ORDER BY a.experiment_group;
