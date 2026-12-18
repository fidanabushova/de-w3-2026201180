# Həftə 3 — Fidan Abuşova üçün addım-addım təlimat

Bu paketdə tapşırığın kodu hazırdır. Datanı, bazanı, nəticələri, ekran görüntülərini və commit-ləri **siz öz kompüterinizdə** yaradırsınız. Ulduz sxemini isə **kağızda əl ilə** çəkirsiniz.

**Sizin domeniniz:** ID `M2026201180` ilə generator **kitabxana** (oxucu, kitab, götürmə) domenini və **Səbail, Nəsimi, Nərimanov** filiallarını verir. Generatoru işə salanda ekranda bu çap olunacaq. Kodda cədvəl adları ümumidir: `dim_person` (oxucu), `dim_item` (kitab), `fact_event` (götürmə). Ona görə ID dəyişsə də kod işləyir.

Bütün iş təxminən 1–1.5 saat çəkir.

---

## 0. Hazırlıq

1. Qovluğu Masaüstünə köçürün və adını dəyişin: **`de-w3-M2026201180`**.
2. **ID-ni yoxlayın:** `src\common.py`-də `STUDENT_ID = "M2026201180"`.
3. Qovluqda PowerShell açın:
```powershell
git init -b main
git config user.name "Fidan Abuşova"
git config user.email "sizin-github-emailiniz@example.com"
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

> **Ekran görüntüsü:** hər ekrandan əvvəl `.\ekran.ps1` işlədin, sonra `Win + Shift + S`, Paint, `screenshots` qovluğunda göstərilən adla saxlayın. Pəncərənin içinə klikləməyin, yoxsa çıxış dayanar.

---

## Addım 1 — Domen və data

**Ekran `screenshots\01_generator.png`:**
```powershell
mkdir data; cls; .\ekran.ps1; cd data; python ..\gen_w3.py 2026201180; cd ..; Get-ChildItem data\*.csv | Select-Object Name, Length
```
```powershell
git add .gitignore requirements.txt gen_w3.py ekran.ps1
git commit -m "Mühit: venv (duckdb, sqlalchemy, duckdb-engine), generator, .gitignore"
```

## Addım 2 — Sxem

1. **Kağızda çəkin:** ortada `fact_event`, dörd küncdə `dim_date`, `dim_person (SCD2)`, `dim_item`, `dim_branch`. Hər ölçüdən fakta **bir xətt** çəkin, dördünü də unutmayın. Hər cədvəlin sütunlarını yazın (aşağıdakı siyahı). Küncdə **əl ilə** adınızı, ID-nizi və tarixi yazın.
   - `fact_event`: event_id PK, date_key FK, person_key FK, item_key FK, branch_key FK, quantity, unit_price, revenue
   - `dim_date`: date_key PK, full_date, year, quarter, month, weekday, is_weekend
   - `dim_person (SCD2)`: person_key PK, person_id, name, home_branch, plan, valid_from, valid_to, is_current
   - `dim_item`: item_key PK, item_id, title, category, price
   - `dim_branch`: branch_key PK, branch_name
2. Şəklini çəkib **`schema\star_schema_hand.jpg`** adı ilə saxlayın.
3. DDL artıq `schema.sql`-dədir, kodla çəkilmiş sxem isə `schema\star_schema.md`-dədir.

```powershell
git add schema.sql schema\star_schema.md src\common.py
git commit -m "DDL: ulduz sxemi (PK/FK, NOT NULL, CHECK) və Mermaid sxem"
git add schema\star_schema_hand.jpg
git commit -m "Əl ilə çəkilmiş ulduz sxeminin şəkli"
```
(Şəkil hələ hazır deyilsə, son iki əmri sonra, şəkli saxlayandan sonra işlədin.)

## Addım 3 — Yükləmə, SCD2, fakt

**Ekran `screenshots\02_yukleme_scd2.png`** (yükləmə ~30 saniyə çəkir):
```powershell
cls; .\ekran.ps1; python src\load.py; python src\scd2.py; python src\build_fact.py; python src\run_query.py scd_top
```
Commit-ləri ayrı-ayrı edin:
```powershell
git add src\load.py
git commit -m "Yükləmə: SQLAlchemy ilə parametrli INSERT, dim_date range ilə"
git add src\build_fact.py
git commit -m "Fakt cədvəli: point-in-time join (SCD2-dən sonra)"
git add src\scd2.py queries\scd_top_person_versions.sql src\run_query.py
git commit -m "SCD tip 2: changes -> dim_person versiyaları və ən çox dəyişən şəxs sorğusu"
```

## Addım 4 — Analitik sorğular (hər qrup ayrıca commit)

**Ekran `screenshots\03_sorgu_a_c.png`:**
```powershell
cls; .\ekran.ps1; python src\run_query.py a_ 9; python src\run_query.py c_ 9
```
**Ekran `screenshots\04_sorgu_b.png`:**
```powershell
cls; .\ekran.ps1; python src\run_query.py b_ 18
```
**Ekran `screenshots\05_sorgu_d_e.png`:**
```powershell
cls; .\ekran.ps1; python src\run_query.py d_; python src\run_query.py d2 branch=Nərimanov; python src\run_query.py e_
```
```powershell
git add queries\a_branch_monthly.sql;               git commit -m "Sorğu a: filial üzrə aylıq hadisə sayı və gəlir (CTE)"
git add queries\b_top3_items_per_month.sql;         git commit -m "Sorğu b: hər ayın top-3 elementi — RANK və DENSE_RANK, QUALIFY"
git add queries\c_branch_growth_lag.sql;            git commit -m "Sorğu c: filial üzrə aylıq artım faizi (LAG)"
git add queries\d_unused_items.sql queries\d2_unused_items_check.sql; git commit -m "Sorğu d: istifadə olunmamış elementlər (anti-join)"
git add queries\e_branch_revenue_scd2_vs_scd1.sql;  git commit -m "Sorğu e: ev filialı üzrə gəlir — SCD2 və SCD1"
```

## Addım 5 — EXPLAIN ANALYZE və SQL injection

**Ekran `screenshots\06_explain_analyze.png`:**
```powershell
cls; .\ekran.ps1; python src\explain_index.py
```
**Ekran `screenshots\07_sql_injection.png`** (pəncərəni geniş açın):
```powershell
cls; .\ekran.ps1; python src\sql_injection_demo.py
```
```powershell
git add src\explain_index.py results\explain_before.txt results\explain_after.txt results\explain_summary.json
git commit -m "Sorğu f: ən yavaş sorğu üçün indeksdən əvvəl/sonra EXPLAIN ANALYZE"
git add src\sql_injection_demo.py results\injection_summary.json
git commit -m "SQL injection: lokal test bazasında sətir birləşdirmə və parametrli sorğu"
```

## Addım 6 — Hesabat

`REPORT.md` və `DECISIONS.md`-də `____` yerləri öz ekranlarınızdakı rəqəmlərlə doldurun. 1-ci bölmədə domeninizin biznes prosesini 3–4 cümlə ilə **öz sözlərinizlə** yazın.

```powershell
git add REPORT.md DECISIONS.md AI_USAGE.md README_FIDAN.md src\make_word.py
git commit -m "Hesabat: REPORT, DECISIONS, AI_USAGE"
git add screenshots
git commit -m "Ekran görüntüləri: generator, yükləmə/SCD2, sorğular, EXPLAIN, SQL injection"
```
**Ekran `screenshots\08_git.png`:**
```powershell
cls; .\ekran.ps1; git log --oneline; git status --short --ignored
```
```powershell
git add screenshots\08_git.png; git commit -m "Ekran görüntüsü: git log"
```

## Addım 7 — GitHub və təhvil

1. https://github.com/new səhifəsində **`de-w3-M2026201180`** adlı **Public** repozitoriya yaradın.
2. `<istifadəçi-adınız>` yerinə öz GitHub adınızı yazın:
```powershell
git remote add origin https://github.com/<istifadəçi-adınız>/de-w3-M2026201180.git
git push -u origin main
```
3. Classroom-da **Add or create → Link** ilə linki əlavə edib **Turn in** basın.

## Addım 8 — Word faylı (istəyə bağlı)

```powershell
python src\make_word.py
```
**`Hefte3_M2026201180.docx`** yaranır. İçində adınız, ID, GitHub linki, domen, əl ilə çəkdiyiniz sxem, cədvəllər, 8 ekranınız və qərarlar olur. Bütün rəqəmlər sizin bazanızdan avtomatik götürülür.

---

## Müdafiəyə hazırlıq (vacib)

Müəllim sorğulardan birini dəyişməyi istəyəcək. Məşq edin:
- `queries\b_top3_items_per_month.sql`-də `QUALIFY rnk <= 3`-ü `QUALIFY dense_rnk <= 3` edin, `python src\run_query.py b_ 30` işlədin və sətir sayının niyə artdığını izah edin.
- `queries\c_branch_growth_lag.sql`-də `LAG`-ı `LEAD` ilə əvəz edin: indi hər ay növbəti ayla müqayisə olunur.
- `queries\a_branch_monthly.sql`-ə şərt əlavə edin, məsələn yalnız `premium` planlı şəxslər üçün `JOIN dim_person p USING (person_key) WHERE p.plan = 'premium'`.

Bunları da izah edə bilin: SCD2 nədir, niyə surroqat açar lazımdır, fakt cədvəli niyə SCD2-dən sonra qurulur, SQL injection niyə parametrli sorğuda işləmir.
