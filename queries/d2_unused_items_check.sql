-- d) yoxlama: anti-join boşdursa, səbəbi — elementlərin hamısı istifadə olunub.
-- NOT EXISTS ilə eyni anti-join + :branch filialında heç vaxt istifadə olunmayan elementlər
SELECT
    (SELECT COUNT(*) FROM dim_item) AS items_total,
    (SELECT COUNT(DISTINCT item_key) FROM fact_event) AS items_used,
    (SELECT COUNT(*) FROM dim_item i
      WHERE NOT EXISTS (SELECT 1 FROM fact_event f WHERE f.item_key = i.item_key)) AS never_used,
    (SELECT COUNT(*) FROM dim_item i
      WHERE NOT EXISTS (SELECT 1 FROM fact_event f JOIN dim_branch b USING (branch_key)
                        WHERE f.item_key = i.item_key AND b.branch_name = :branch)) AS never_used_in_branch,
    (SELECT MIN(cnt) FROM (SELECT COUNT(*) AS cnt FROM fact_event GROUP BY item_key)) AS min_events_per_item;
