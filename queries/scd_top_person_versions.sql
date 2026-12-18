-- SCD2: ən çox dəyişikliyi olan şəxsin bütün versiyaları
WITH change_count AS (
    SELECT person_id, COUNT(*) - 1 AS n_changes
    FROM dim_person
    GROUP BY person_id
),
top_person AS (
    SELECT person_id
    FROM change_count
    ORDER BY n_changes DESC, person_id
    LIMIT 1
)
SELECT v.person_key, v.person_id, v.name, v.home_branch, v.plan,
       v.valid_from, v.valid_to, v.is_current,
       (SELECT COUNT(*) FROM fact_event f WHERE f.person_key = v.person_key) AS event_rows
FROM dim_person v
JOIN top_person USING (person_id)
ORDER BY v.valid_from;
