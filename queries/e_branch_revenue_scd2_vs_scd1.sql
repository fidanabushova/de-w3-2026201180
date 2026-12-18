-- e) Şəxsin ev filialı üzrə gəlir: SCD2 (hadisə anındakı filial) və SCD1 (cari filial)
WITH scd2 AS (                       -- fakt hadisə tarixindəki versiyaya bağlıdır
    SELECT v.home_branch AS branch, SUM(f.revenue) AS revenue_scd2
    FROM fact_event f
    JOIN dim_person v USING (person_key)
    GROUP BY 1
),
scd1 AS (                            -- bütün tarix cari versiyaya yazılır (tarix "üstündən yazılır")
    SELECT cur.home_branch AS branch, SUM(f.revenue) AS revenue_scd1
    FROM fact_event f
    JOIN dim_person v   USING (person_key)
    JOIN dim_person cur ON cur.person_id = v.person_id AND cur.is_current
    GROUP BY 1
)
SELECT branch, revenue_scd2, revenue_scd1,
       revenue_scd1 - revenue_scd2 AS diff,
       ROUND(100.0 * (revenue_scd1 - revenue_scd2) / revenue_scd2, 2) AS diff_pct
FROM scd2 JOIN scd1 USING (branch)
ORDER BY branch;
