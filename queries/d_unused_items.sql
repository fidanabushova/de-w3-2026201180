-- d) Heç vaxt istifadə olunmamış elementlər — anti-join
SELECT i.item_id, i.title, i.category, i.price
FROM dim_item i
LEFT JOIN fact_event f ON f.item_key = i.item_key
WHERE f.item_key IS NULL
ORDER BY i.item_id;
