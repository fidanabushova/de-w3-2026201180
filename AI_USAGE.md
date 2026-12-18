# AI istifadəsi

**Alət:** Claude (Anthropic).

**Harada istifadə olunub:**
- `schema.sql`, `src/` qovluğundakı yükləmə və SCD2 kodu, `queries/` sorğuları, EXPLAIN ANALYZE və SQL injection skriptləri, həmçinin addım-addım təlimat AI ilə hazırlanıb.
- `REPORT.md` və `DECISIONS.md` üçün şablon mətn və Word faylını yaradan skript (`src/make_word.py`) AI ilə hazırlanıb.

- İcra mərhələsində Claude Code (AI agent) mənim kompüterimdə işlədi: venv-i qurdu, datanı mənim ID-imlə yaratdı, bazanı yüklədi, SCD2 və fakt cədvəlini qurdu, sorğuları işlətdi, PowerShell pəncərələrinin ekran görüntülərini çəkdi, commit-ləri etdi və `REPORT.md`, `DECISIONS.md`-ni (o cümlədən biznes prosesi mətnini) bu nəticələrdən doldurdu.

**Özüm etdiklərim:**
- Ulduz sxemini kağızda əl ilə çəkdim.
- Bütün işin mənim kompüterimdə, mənim ID-imlə aparılmasını təmin etdim.
- Nəticələri, hesabatı və kodu yoxladım və müdafiəyə hazırlaşdım.

**Müdafiədə izah etməli olduğum yerlər:** hər sorğu (`queries/*.sql`), pəncərə funksiyaları (`RANK`, `DENSE_RANK`, `LAG`), SCD2 məntiqi (`src/scd2.py`), fakt cədvəlinin niyə SCD2-dən sonra qurulduğu və SQL injection-un parametrli sorğuda niyə işləmədiyi.


## GitHub-a köçürmə
18.12.2026: ChatGPT təqdim edilmiş ZIP paketindəki Git mərhələlərini Fidanın GitHub repository-sinə köçürdü; hesabat və kodda ID rəqəm formasında göstərildi. İlkin ölçmələr, mövcud ekran görüntüləri və nəticələr paketdən götürülüb; ChatGPT bu ölçmələri yenidən icra etməyib. GitHub-da commit-lər köçürmə vaxtı yaradılıb, əvvəlki commit SHA-ları orijinal paketə aiddir.
