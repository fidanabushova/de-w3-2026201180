-- b) Hər ayın top-3 elementi (quantity cəminə görə)
-- RANK seçildi: bərabər dəyərli elementlər eyni yeri bölüşür, amma sonrakı yer
-- atlanır (1,1,3), ona görə "top-3" 3 mövqedən artıq yer yaratmır.
-- DENSE_RANK (1,1,2,3) bərabərliklərdə ayda daha çox element qaytarardı (REPORT.md).
WITH item_month AS (
    SELECT d.month, i.title, SUM(f.quantity) AS quantity, SUM(f.revenue) AS revenue
    FROM fact_event f
    JOIN dim_date d USING (date_key)
    JOIN dim_item i USING (item_key)
    GROUP BY d.month, i.title
)
SELECT month, title, quantity, revenue,
       RANK()       OVER (PARTITION BY month ORDER BY quantity DESC) AS rnk,
       DENSE_RANK() OVER (PARTITION BY month ORDER BY quantity DESC) AS dense_rnk
FROM item_month
QUALIFY rnk <= 3
ORDER BY month, rnk, title;
