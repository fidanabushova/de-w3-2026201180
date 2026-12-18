# Qərar jurnalı · M2026201180

## Q0. Generatora hansı ID verilir
- **Seçim:** `python gen_w3.py 2026201180`.
- **Rədd edilən:** `M2026201180`.
- **Niyə:** generator `int()` istifadə edir və "M" ilə `ValueError` verir.

## Q1. Fakt cədvəlinin dənəvərliyi
- **Seçim:** bir sətir = bir hadisə (`event_id`), `quantity` ölçü kimi saxlanılır.
- **Rədd edilən:** (a) hər ədədi ayrıca sətir etmək; (b) gün × element × filial üzrə aqreqat.
- **Niyə:** (a) 25 000 sətri 62 889-a çıxarardı (quantity cəmi), amma yeni məlumat verməzdi. (b) şəxsi itirərdi, onda SCD2 analizi mümkün olmazdı.

## Q2. Surroqat açar
- **Seçim:** `dim_person.person_key` (SEQUENCE), `person_id` isə təbii açar kimi ayrıca sütunda qalır.
- **Rədd edilən:** `person_id`-ni PK etmək.
- **Niyə:** SCD2-də bir şəxsin bir neçə versiyası olur. #129-un 3 versiyası var, ona görə `person_id` unikal deyil.

## Q3. SCD tipi
- **Seçim:** SCD tip 2, yarımaçıq aralıq `[valid_from, valid_to)`, `valid_to = 9999-12-31`, `is_current`.
- **Rədd edilən:** SCD1 (üstündən yazmaq) və SCD3 (`previous_branch` sütunu).
- **Niyə:** SCD1 filial gəlirini yerdəyişdirir (məsələn Səbail: SCD1-də +7 019.90, yəni +1.56%). SCD3 yalnız bir əvvəlki dəyəri saxlayır. Dəyişiklik cari versiyadan fərqlənmirsə, yeni versiya yaradılmır (6 hal).

## Q4. Fakt cədvəli nə vaxt qurulur
- **Seçim:** ölçülər yüklənir, sonra SCD2 tətbiq olunur, ən sonda `build_fact.py` faktı point-in-time join ilə qurur.
- **Rədd edilən:** faktı əvvəl yükləyib sonra `UPDATE` ilə yenidən bağlamaq.
- **Niyə:** DuckDB FK ilə istinad olunan sətri yeniləməyə icazə vermir. FK-ları silmək tapşırığın tələbinə ziddir.

## Q5. Top-3 üçün RANK və DENSE_RANK
- **Seçim:** `RANK`.
- **Rədd edilən:** `DENSE_RANK` və `ROW_NUMBER`.
- **Niyə:** bərabərlik çoxdur. `DENSE_RANK <= 3` 41 sətir verir, `RANK <= 3` isə 35 sətir. `ROW_NUMBER` bərabər elementlərdən birini təsadüfi atardı.

## Q6. İndeks
- **Seçim:** `fact(date_key)` və `fact(item_key)` üzərində indeks yaradıldı və ölçüldü.
- **Rədd edilən:** indekslərin sürət verdiyini yoxlamadan iddia etmək.
- **Niyə:** EXPLAIN ANALYZE sürətlənmə göstərmədi: plan eyni qaldı, `Index Scan` yoxdur (Total Time 8.60 → 10.90 ms).
