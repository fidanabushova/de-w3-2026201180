# Həftə 3 — Hesabat · Fidan Abuşova · ID 2026201180 · M656a

## 1. Domen
`python gen_w3.py 2026201180` → **kitabxana** (oxucu, kitab, götürmə). Filiallar: **Səbail, Nəsimi, Nərimanov**.

**Biznes prosesi.** Kitabxananın üç filialı var: Səbail, Nəsimi və Nərimanov. Oxucu istənilən filiala gəlib bir və ya bir neçə nüsxə kitab götürür; hər götürmə tarixi, oxucusu, kitabı, filialı və nüsxə sayı ilə qeyd olunur. Hər oxucunun bir ev filialı və planı (`standart` və ya `premium`) var. İl ərzində oxucu ev filialını və ya planını dəyişə bilir, ona görə köhnə götürmələr o vaxtkı filiala və plana aid qalmalıdır.

**Dənəvərlik:** fakt cədvəlinin bir sətri bir götürmə hadisəsidir (`event_id`): bir şəxs, bir element, bir filial, bir gün və `quantity` ədəd.

## 2. Sxem
- Əl ilə çəkilmiş sxem üçün nəzərdə tutulan fayl: `schema/star_schema_hand.jpg` (göndərilən ZIP-də bu foto yoxdur; tələbə əlavə etməlidir). Kodla çəkilmiş sxem: `schema/star_schema.md`. DDL: `schema.sql`.
- Sxemdə fakt `fact_event` və 4 ölçü var: `dim_date`, `dim_person` (SCD2), `dim_item`, `dim_branch`. DDL-də PK/FK, NOT NULL və 10 CHECK məhdudiyyəti var.

## 3. Yükləmə (SQLAlchemy, parametrli)

| Cədvəl | Sətir |
|---|---:|
| dim_date | 332 |
| dim_branch | 3 |
| dim_item | 300 |
| dim_person | 800 → 844 (SCD2-dən sonra) |
| fact_event | 25 000, gəlir 1 279 140.96 |

## 4. SCD tip 2
50 dəyişiklikdən **44-ü** tətbiq olundu, **6-sı** heç nə dəyişmirdi (no-op). 43 şəxsin 1-dən çox versiyası var. Versiya aralıqları üst-üstə düşmür. 922 hadisə köhnə versiyaya bağlıdır. Ən çox dəyişən şəxs #129-dur, onun 3 versiyası var (Nərimanov/premium → Səbail/standart → Nərimanov/premium).

## 5. Analitik sorğular (`queries/`)
- **a. Filial × ay (CTE):** 33 sətir. İlk sətirlər: Nərimanov, 1-ci ay — 779 hadisə, 2 005 ədəd, 40 537.79; 2-ci ay — 737 hadisə, 1 828 ədəd, 37 862.54.
- **b. Top-3:** `RANK` seçdim. 35 sətir qaytarır. `DENSE_RANK` bərabərliklərdə daha çox element qaytarır (41 sətir).
- **c. LAG:** ən böyük artım Nərimanov, 10-cu ay (+11.12%), ən böyük düşüş Nərimanov, 7-ci ay (−14.56%).
- **d. Anti-join:** 0 element. Yoxlama sorğusu (d2) göstərir ki, 300 kitabın hamısı ən azı 61 dəfə götürülüb, Nərimanov filialında da istifadə olunmamış kitab yoxdur.
- **e. SCD2 və SCD1:**

| Filial | SCD2 | SCD1 | Fərq | % |
|---|---:|---:|---:|---:|
| Nərimanov | 397 398.02 | 390 766.26 | −6 631.76 | −1.67 |
| Nəsimi | 430 528.90 | 430 140.76 | −388.14 | −0.09 |
| Səbail | 451 214.04 | 458 233.94 | +7 019.90 | +1.56 |

Cəm dəyişmir, amma filiallar arasında bölgü dəyişir. Tarixi performans üçün SCD2, bugünkü müştəri bazası üçün SCD1 uyğundur.

- **f. EXPLAIN ANALYZE:** ən yavaş sorğu `b_top3_items_per_month` (10.14 ms). İndeksdən sonra Total Time 8.60 → 10.90 ms. Plan dəyişdimi? Xeyr: operatorlar eynidir, `Index Scan` istifadə olunmadı. DuckDB sütunlu bazadır və bütün cədvəli oxuyan aqreqat sorğularda ART indeksindən istifadə etmir; bu qədər kiçik fərq ölçmə səs-küyüdür.

## 6. SQL injection
Sətir birləşdirmə ilə `"Nərimanov' OR '1'='1"` girişi 244 əvəzinə **844 sətir** qaytardı (bütün filiallar). Parametrli sorğu ilə eyni giriş **0 sətir** verdi, çünki giriş adi mətn kimi müqayisə olundu.

## Məsləhətlərdən öyrəndiklərim
- Mermaid `erDiagram` ilə sxem kod kimi Git-də saxlanılır.
- `dim_date` `range` ilə bir INSERT … SELECT-də yarandı.
- `QUALIFY` pəncərə funksiyasını alt sorğusuz filtrlədi.
