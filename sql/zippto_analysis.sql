
-- ============================================================
-- ZIPTTO NIGHT OWL | OPERATIONS & UNIT ECONOMICS ANALYSIS
-- Database: zippto_night_owl
-- MySQL: 8.0+
--
-- Analysis period: 2026-08-03 to 2026-11-22
-- Night operations: 00:00–04:00 IST
-- Night launch: 2026-09-28
-- Night fixed store cost: ₹2,300 per enabled store per night
-- ============================================================

USE zippto_night_owl;


-- ============================================================
-- Q1. WEEKLY DELIVERED ORDERS — ALL 16 WEEKS
-- ============================================================

SELECT
    YEARWEEK(order_date, 3) AS year_week,
    COUNT(*) AS delivered_orders
FROM orders_clean
WHERE status = 'delivered'
GROUP BY YEARWEEK(order_date, 3)
ORDER BY year_week;


-- ============================================================
-- Q2. NET GMV BY CITY SINCE NIGHT LAUNCH
-- Refunds use refunds_clean.gmv (negative refunded GMV).
-- ============================================================

WITH delivered_gmv AS (
    SELECT
        city,
        SUM(gmv) AS delivered_gmv
    FROM orders_clean
    WHERE status = 'delivered'
      AND order_date >= '2026-09-28'
      AND order_date < '2026-11-23'
    GROUP BY city
),
refund_gmv AS (
    SELECT
        o.city,
        SUM(r.gmv) AS refund_gmv
    FROM refunds_clean r
    INNER JOIN orders_clean o
        ON r.base_order_id = o.order_id
    WHERE o.status = 'delivered'
      AND o.order_date >= '2026-09-28'
      AND o.order_date < '2026-11-23'
    GROUP BY o.city
)
SELECT
    d.city,
    ROUND(d.delivered_gmv, 2) AS delivered_gmv_inr,
    ROUND(COALESCE(r.refund_gmv, 0), 2) AS refund_gmv_inr,
    ROUND(
        d.delivered_gmv + COALESCE(r.refund_gmv, 0),
        2
    ) AS net_gmv_inr,
    RANK() OVER (
        ORDER BY d.delivered_gmv + COALESCE(r.refund_gmv, 0) DESC
    ) AS city_rank
FROM delivered_gmv d
LEFT JOIN refund_gmv r
    ON d.city = r.city
ORDER BY net_gmv_inr DESC;

-- ============================================================
-- Q3. NIGHT ORDER SHARE SINCE LAUNCH
-- ============================================================

SELECT
    COUNT(*) AS total_delivered_orders,
    SUM(day_type = 'Night') AS night_orders,
    SUM(day_type = 'Day') AS day_orders,
    ROUND(
        100.0 * SUM(day_type = 'Night')
        / NULLIF(COUNT(*), 0),
        2
    ) AS night_order_share_pct
FROM orders_clean
WHERE status = 'delivered'
  AND order_date >= '2026-09-28'
  AND order_date < '2026-11-23';


-- ============================================================
-- Q4. AVERAGE ORDER VALUE — NIGHT VS DAY
-- ============================================================

SELECT
    day_type,
    COUNT(*) AS delivered_orders,
    ROUND(SUM(gmv), 2) AS total_gmv_inr,
    ROUND(
        SUM(gmv) / NULLIF(COUNT(*), 0),
        2
    ) AS average_order_value_inr
FROM orders_clean
WHERE status = 'delivered'
  AND order_date >= '2026-09-28'
  AND order_date < '2026-11-23'
GROUP BY day_type
ORDER BY
    CASE
        WHEN day_type = 'Day' THEN 1
        WHEN day_type = 'Night' THEN 2
        ELSE 3
    END;


-- ============================================================
-- Q5. ON-TIME DELIVERY RATE — NIGHT VS DAY
-- ============================================================

SELECT
    day_type,
    COUNT(*) AS delivered_orders,
    SUM(is_on_time = 1) AS on_time_orders,
    ROUND(
        100.0 * SUM(is_on_time = 1)
        / NULLIF(COUNT(*), 0),
        2
    ) AS on_time_delivery_pct
FROM orders_clean
WHERE status = 'delivered'
  AND order_date >= '2026-09-28'
  AND order_date < '2026-11-23'
GROUP BY day_type
ORDER BY
    CASE
        WHEN day_type = 'Day' THEN 1
        WHEN day_type = 'Night' THEN 2
        ELSE 3
    END;


-- ============================================================
-- Q6. CONTRIBUTION MARGIN PER ORDER — NIGHT VS DAY
--
-- Variable contribution:
-- Net revenue + refunds - rider cost - packaging cost
--
-- Fixed night cost:
-- All night-enabled stores × ₹2,300 × 56 nights.
--
-- Fixed costs are calculated independently of order volume,
-- so stores with zero night orders are still included.
-- ============================================================

WITH refund_impact AS (
    SELECT
        o.city,
        o.day_type,
        SUM(r.refund_net_revenue) AS refund_net_revenue
    FROM refunds_clean r
    INNER JOIN orders_clean o
        ON r.base_order_id = o.order_id
    WHERE o.status = 'delivered'
      AND o.order_date >= '2026-09-28'
      AND o.order_date < '2026-11-23'
    GROUP BY
        o.city,
        o.day_type
),
city_variable AS (
    SELECT
        o.city,
        o.day_type,
        COUNT(*) AS order_count,
        SUM(o.net_revenue)
            + COALESCE(MAX(r.refund_net_revenue), 0)
            - SUM(o.rider_cost)
            - SUM(o.packaging_cost) AS variable_contribution
    FROM orders_clean o
    LEFT JOIN refund_impact r
        ON o.city = r.city
       AND o.day_type = r.day_type
    WHERE o.status = 'delivered'
      AND o.order_date >= '2026-09-28'
      AND o.order_date < '2026-11-23'
    GROUP BY
        o.city,
        o.day_type
),
fixed_total AS (
    SELECT
        COUNT(*) * 2300 * 56 AS fixed_store_cost
    FROM stores
    WHERE night_enabled = 1
),
day_type_totals AS (
    SELECT
        day_type,
        SUM(order_count) AS order_count,
        SUM(variable_contribution) AS variable_contribution
    FROM city_variable
    GROUP BY day_type
)
SELECT
    d.day_type,
    d.order_count,
    ROUND(
        d.variable_contribution,
        2
    ) AS variable_contribution_inr,
    ROUND(
        CASE
            WHEN d.day_type = 'Night'
                THEN f.fixed_store_cost
            ELSE 0
        END,
        2
    ) AS fixed_store_cost_inr,
    ROUND(
        d.variable_contribution
        - CASE
            WHEN d.day_type = 'Night'
                THEN f.fixed_store_cost
            ELSE 0
          END,
        2
    ) AS total_contribution_inr,
    ROUND(
        (
            d.variable_contribution
            - CASE
                WHEN d.day_type = 'Night'
                    THEN f.fixed_store_cost
                ELSE 0
              END
        ) / NULLIF(d.order_count, 0),
        2
    ) AS contribution_per_order_inr
FROM day_type_totals d
CROSS JOIN fixed_total f
ORDER BY
    CASE
        WHEN d.day_type = 'Day' THEN 1
        WHEN d.day_type = 'Night' THEN 2
        ELSE 3
    END;


-- ============================================================
-- Q7. CITY-LEVEL NIGHT CONTRIBUTION PER ORDER
--
-- Fixed cost is allocated using each city's count of
-- night-enabled stores, including stores with zero orders.
-- ============================================================

WITH refund_impact AS (
    SELECT
        o.city,
        SUM(r.refund_net_revenue) AS refund_net_revenue
    FROM refunds_clean r
    INNER JOIN orders_clean o
        ON r.base_order_id = o.order_id
    WHERE o.status = 'delivered'
      AND o.day_type = 'Night'
      AND o.order_date >= '2026-09-28'
      AND o.order_date < '2026-11-23'
    GROUP BY o.city
),
city_variable AS (
    SELECT
        o.city,
        COUNT(*) AS night_orders,
        SUM(o.net_revenue)
            + COALESCE(MAX(r.refund_net_revenue), 0)
            - SUM(o.rider_cost)
            - SUM(o.packaging_cost) AS variable_contribution
    FROM orders_clean o
    LEFT JOIN refund_impact r
        ON o.city = r.city
    WHERE o.status = 'delivered'
      AND o.day_type = 'Night'
      AND o.order_date >= '2026-09-28'
      AND o.order_date < '2026-11-23'
    GROUP BY o.city
),
city_fixed AS (
    SELECT
        city,
        SUM(night_enabled = 1) AS night_enabled_stores,
        SUM(night_enabled = 1) * 2300 * 56 AS fixed_store_cost
    FROM stores
    GROUP BY city
)
SELECT
    f.city,
    COALESCE(v.night_orders, 0) AS night_orders,
    f.night_enabled_stores,
    ROUND(
        COALESCE(v.variable_contribution, 0),
        2
    ) AS variable_contribution_inr,
    ROUND(
        f.fixed_store_cost,
        2
    ) AS fixed_store_cost_inr,
    ROUND(
        COALESCE(v.variable_contribution, 0)
        - f.fixed_store_cost,
        2
    ) AS total_contribution_inr,
    ROUND(
        (
            COALESCE(v.variable_contribution, 0)
            - f.fixed_store_cost
        ) / NULLIF(v.night_orders, 0),
        2
    ) AS contribution_per_night_order_inr
FROM city_fixed f
LEFT JOIN city_variable v
    ON f.city = v.city
WHERE f.night_enabled_stores > 0
ORDER BY contribution_per_night_order_inr ASC;


-- ============================================================
-- Q8. NIGHT CUSTOMER REPEAT RATE
--
-- Repeat customer = customer with more than one delivered
-- night order during the post-launch analysis period.
-- ============================================================

WITH customer_night_orders AS (
    SELECT
        customer_id,
        COUNT(*) AS night_order_count
    FROM orders_clean
    WHERE status = 'delivered'
      AND day_type = 'Night'
      AND order_date >= '2026-09-28'
      AND order_date < '2026-11-23'
    GROUP BY customer_id
)
SELECT
    COUNT(*) AS night_customers,
    SUM(night_order_count > 1) AS repeat_night_customers,
    ROUND(
        100.0 * SUM(night_order_count > 1)
        / NULLIF(COUNT(*), 0),
        2
    ) AS night_repeat_customer_rate_pct
FROM customer_night_orders;


-- ============================================================
-- Q9. REFUND RATE — NIGHT VS DAY
-- Refund rate = absolute refunded GMV / delivered GMV.
-- Refunds attributed to original order day type.
-- ============================================================

WITH delivered_gmv AS (
    SELECT
        day_type,
        SUM(gmv) AS delivered_gmv
    FROM orders_clean
    WHERE status = 'delivered'
      AND order_date >= '2026-09-28'
      AND order_date < '2026-11-23'
    GROUP BY day_type
),
refund_gmv AS (
    SELECT
        o.day_type,
        SUM(r.gmv) AS refund_gmv
    FROM refunds_clean r
    INNER JOIN orders_clean o
        ON r.base_order_id = o.order_id
    WHERE o.status = 'delivered'
      AND o.order_date >= '2026-09-28'
      AND o.order_date < '2026-11-23'
    GROUP BY o.day_type
)
SELECT
    d.day_type,
    ROUND(d.delivered_gmv, 2) AS delivered_gmv_inr,
    ROUND(
        COALESCE(r.refund_gmv, 0),
        2
    ) AS refund_gmv_inr,
    ROUND(
        100.0 * ABS(COALESCE(r.refund_gmv, 0))
        / NULLIF(d.delivered_gmv, 0),
        4
    ) AS refund_rate_pct
FROM delivered_gmv d
LEFT JOIN refund_gmv r
    ON d.day_type = r.day_type
ORDER BY
    CASE
        WHEN d.day_type = 'Day' THEN 1
        WHEN d.day_type = 'Night' THEN 2
        ELSE 3
    END;

-- ============================================================
-- Q10. RAW ORDER DATA DUPLICATE AUDIT
--
-- Duplicate rows = total raw rows - distinct order IDs.
-- ============================================================

SELECT
    COUNT(*) AS raw_order_rows,
    COUNT(DISTINCT order_id) AS unique_order_ids,
    COUNT(*) - COUNT(DISTINCT order_id)
        AS duplicate_rows_removed,
    SUM(order_id IS NULL) AS rows_with_null_order_id
FROM raw_orders;


-- ============================================================
-- Q11. RAW UTC TIMESTAMP QUALITY AUDIT
--
-- created_at is stored as text and contains mixed formats.
-- Normalize ISO 'T' and trailing 'Z' before parsing.
-- MIN/MAX are calculated on parsed datetime values,
-- not lexicographically on the original text.
-- ============================================================

WITH normalized_timestamps AS (
    SELECT
        NULLIF(TRIM(created_at), '') AS raw_timestamp,
        STR_TO_DATE(
            LEFT(
                REPLACE(
                    REPLACE(TRIM(created_at), 'T', ' '),
                    'Z',
                    ''
                ),
                19
            ),
            '%Y-%m-%d %H:%i:%s'
        ) AS parsed_timestamp
    FROM raw_orders
)
SELECT
    COUNT(*) AS raw_rows,
    SUM(raw_timestamp IS NOT NULL) AS rows_with_timestamp,
    SUM(parsed_timestamp IS NOT NULL)
        AS rows_with_parseable_timestamp,
    SUM(
        raw_timestamp IS NOT NULL
        AND parsed_timestamp IS NULL
    ) AS rows_with_unparseable_timestamp,
    MIN(parsed_timestamp) AS earliest_utc_timestamp,
    MAX(parsed_timestamp) AS latest_utc_timestamp
FROM normalized_timestamps;


-- ============================================================
-- Q12. FREE DELIVERY EXPERIMENT ANALYSIS
--
-- Primary metric:
-- Night orders per assigned user.
--
-- Secondary metrics:
-- Night conversion, GMV per assigned user,
-- contribution per assigned user, and night AOV.
--
-- All assigned users are retained, including users with
-- zero night orders.
--
-- Refunds are joined through the original order ID.
-- Fixed night-store costs are excluded from this
-- customer-level experiment comparison because they are
-- common operating costs, not customer-level variable costs.
--
-- One earliest assignment per customer is retained to
-- prevent duplicate assignment rows multiplying orders.
-- Validate assignment integrity separately before treating
-- the observed difference as causal.
-- ============================================================

WITH ranked_assignments AS (
    SELECT
        customer_id,
        experiment_group,
        assigned_at,
        ROW_NUMBER() OVER (
            PARTITION BY customer_id
            ORDER BY assigned_at ASC, experiment_group ASC
        ) AS assignment_rank
    FROM experiment_assignment
    WHERE assigned_at >= '2026-09-28'
      AND assigned_at < '2026-11-23'
),
assignments AS (
    SELECT
        customer_id,
        experiment_group,
        assigned_at
    FROM ranked_assignments
    WHERE assignment_rank = 1
),
refund_by_order AS (
    SELECT
        base_order_id,
        SUM(refund_net_revenue) AS refund_net_revenue
    FROM refunds_clean
    GROUP BY base_order_id
),
customer_night_metrics AS (
    SELECT
        a.customer_id,
        a.experiment_group,
        COUNT(o.order_id) AS night_orders,
        COALESCE(SUM(o.gmv), 0) AS night_gmv,
        COALESCE(
            SUM(
                o.net_revenue
                - o.rider_cost
                - o.packaging_cost
                + COALESCE(r.refund_net_revenue, 0)
            ),
            0
        ) AS night_variable_contribution
    FROM assignments a
    LEFT JOIN orders_clean o
        ON a.customer_id = o.customer_id
       AND o.status = 'delivered'
       AND o.day_type = 'Night'
       AND o.order_date >= '2026-09-28'
       AND o.order_date < '2026-11-23'
    LEFT JOIN refund_by_order r
        ON o.order_id = r.base_order_id
    GROUP BY
        a.customer_id,
        a.experiment_group
),
group_metrics AS (
    SELECT
        experiment_group,
        COUNT(*) AS assigned_users,
        SUM(night_orders > 0) AS converting_users,
        SUM(night_orders) AS total_night_orders,
        SUM(night_gmv) AS total_night_gmv,
        SUM(night_variable_contribution)
            AS total_night_variable_contribution
    FROM customer_night_metrics
    GROUP BY experiment_group
)
SELECT
    experiment_group,
    assigned_users,
    converting_users,
    total_night_orders,
    ROUND(
        100.0 * converting_users
        / NULLIF(assigned_users, 0),
        2
    ) AS night_conversion_pct,
    ROUND(
        total_night_orders
        / NULLIF(assigned_users, 0),
        4
    ) AS night_orders_per_user,
    ROUND(
        total_night_gmv
        / NULLIF(assigned_users, 0),
        2
    ) AS gmv_per_user_inr,
    ROUND(
        total_night_variable_contribution
        / NULLIF(assigned_users, 0),
        2
    ) AS contribution_per_user_inr,
    ROUND(
        total_night_gmv
        / NULLIF(total_night_orders, 0),
        2
    ) AS night_aov_inr
FROM group_metrics
ORDER BY experiment_group;


-- ============================================================
-- END OF ZIPTTO NIGHT OWL SQL ANALYSIS
-- ============================================================
