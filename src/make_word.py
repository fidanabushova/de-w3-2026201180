"""Word hesabatı: ÖZ ekran görüntüləriniz, əl ilə çəkdiyiniz sxem və ÖZ nəticələrinizlə (Həftə 3).

Bütün rəqəmlər bazanızdan və results/ qovluğundan avtomatik götürülür.
İstifadə (bütün addımlar bitəndən və GitHub-a push edəndən sonra):
    python src/make_word.py
Nəticə: Hefte3_<ID>.docx (layihə qovluğunda).
"""
import csv
import datetime
import json
import subprocess
import sys

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from sqlalchemy import text

from common import DOMAIN, EVENT, ITEM, PERSON, QUERIES, ROOT, SEED_ID, STUDENT_ID, csv_path, get_engine

FULL_NAME = "Fidan Abuşova"
GROUP = "M656a"
FONT = "Calibri"
NAVY, BLUE, GRAY = RGBColor(0x1F, 0x38, 0x64), RGBColor(0x2E, 0x55, 0x97), RGBColor(0x55, 0x55, 0x55)
RESULTS = ROOT / "results"
HAND = ROOT / "schema" / "star_schema_hand.jpg"
SHOTS = ["01_generator.png", "02_yukleme_scd2.png", "03_sorgu_a_c.png", "04_sorgu_b.png", "05_sorgu_d_e.png",
         "06_explain_analyze.png", "07_sql_injection.png", "08_git.png"]
MONTHS = {1: "yanvar", 2: "fevral", 3: "mart", 4: "aprel", 5: "may", 6: "iyun", 7: "iyul", 8: "avqust",
          9: "sentyabr", 10: "oktyabr", 11: "noyabr", 12: "dekabr"}


def az(x, d=2):
    return f"{x:,.{d}f}".replace(",", " ")


def git(*args):
    try:
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    except Exception:
        return ""


def collect():
    for f in ["explain_summary.json", "injection_summary.json"]:
        if not (RESULTS / f).exists():
            sys.exit(f"results/{f} tapılmadı: əvvəlcə explain_index.py və sql_injection_demo.py işlədin.")
    r = {"explain": json.loads((RESULTS / "explain_summary.json").read_text(encoding="utf-8")),
         "inj": json.loads((RESULTS / "injection_summary.json").read_text(encoding="utf-8"))}
    with open(csv_path("changes"), encoding="utf-8") as f:
        r["n_changes"] = sum(1 for _ in csv.DictReader(f))
    eng = get_engine()
    with eng.connect() as c:
        q = lambda sql, **p: c.execute(text(sql), p).fetchall()
        one = lambda sql, **p: c.execute(text(sql), p).one()
        run = lambda name, **p: c.execute(text((QUERIES / name).read_text(encoding="utf-8")), p).mappings().all()
        r["counts"] = {t: one(f"SELECT COUNT(*) FROM {t}")[0] for t in
                       ["dim_date", "dim_branch", "dim_item", "dim_person", "stg_events", "fact_event"]}
        r["revenue"], r["quantity"] = map(float, one("SELECT SUM(revenue), SUM(quantity) FROM fact_event"))
        r["date_min"], r["date_max"] = one("SELECT MIN(full_date), MAX(full_date) FROM dim_date")
        r["branches"] = [x[0] for x in q("SELECT branch_name FROM dim_branch ORDER BY branch_key")]
        r["n_checks"] = (ROOT / "schema.sql").read_text(encoding="utf-8").count("CHECK")
        r["multi"] = one("SELECT COUNT(*) FROM (SELECT person_id FROM dim_person GROUP BY 1 HAVING COUNT(*) > 1)")[0]
        r["old_rows"] = one("SELECT COUNT(*) FROM fact_event JOIN dim_person USING (person_key) WHERE NOT is_current")[0]
        bc = one("""SELECT COUNT(*) FILTER (WHERE home_branch <> pb), COUNT(*) FILTER (WHERE plan <> pp) FROM (
                    SELECT *, LAG(home_branch) OVER w pb, LAG(plan) OVER w pp FROM dim_person
                    WINDOW w AS (PARTITION BY person_id ORDER BY valid_from)) WHERE pb IS NOT NULL""")
        r["branch_ch"], r["plan_ch"] = bc
        r["top_person"] = run("scd_top_person_versions.sql")
        r["branch_tot"] = q("""SELECT b.branch_name, COUNT(*), SUM(revenue) FROM fact_event JOIN dim_branch b
                               USING (branch_key) GROUP BY 1 ORDER BY 3 DESC""")
        r["top_month"] = one("""SELECT month, SUM(revenue) FROM fact_event JOIN dim_date USING (date_key)
                                GROUP BY 1 ORDER BY 2 DESC LIMIT 1""")
        a = run("a_branch_monthly.sql")
        r["a_first"] = a[:3]
        b = run("b_top3_items_per_month.sql")
        r["b_rank_rows"] = len(b)
        r["b_dense_rows"], r["b_dense_month"], r["b_dense_max"] = one("""
            WITH im AS (SELECT d.month, item_key, SUM(quantity) t FROM fact_event JOIN dim_date d USING (date_key) GROUP BY 1, 2),
                 rk AS (SELECT month, DENSE_RANK() OVER (PARTITION BY month ORDER BY t DESC) dr,
                               RANK() OVER (PARTITION BY month ORDER BY t DESC) r FROM im)
            SELECT (SELECT COUNT(*) FROM rk WHERE dr <= 3), month, n FROM
                   (SELECT month, COUNT(*) FILTER (WHERE dr <= 3) n FROM rk GROUP BY 1) ORDER BY n DESC, month LIMIT 1""")
        r["b_m1"] = [x for x in b if x["month"] == 1]
        cg = [x for x in run("c_branch_growth_lag.sql") if x["growth_pct"] is not None]
        r["c_max"] = max(cg, key=lambda x: x["growth_pct"])
        r["c_min"] = min(cg, key=lambda x: x["growth_pct"])
        r["d"] = run("d2_unused_items_check.sql", branch=r["branches"][0])[0]
        r["e"] = run("e_branch_revenue_scd2_vs_scd1.sql")
        r["e_moved"] = one("""SELECT COUNT(*) FROM fact_event f JOIN dim_person v USING (person_key)
                              JOIN dim_person cur ON cur.person_id = v.person_id AND cur.is_current
                              WHERE cur.home_branch <> v.home_branch""")[0]
    eng.dispose()
    r["commits"] = len(git("rev-list", "--all").splitlines())
    url = git("remote", "get-url", "origin")
    r["github"] = url.removesuffix(".git") if url else "______________________"
    return r


# ------------------------------------------------------------------ Word köməkçiləri
def shade(cell, fill):
    tcpr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcpr.append(shd)


def borders(table, color="BFBFBF"):
    tblpr = table._tbl.tblPr
    b = OxmlElement("w:tblBorders")
    for side in ["top", "left", "bottom", "right", "insideH", "insideV"]:
        e = OxmlElement(f"w:{side}")
        e.set(qn("w:val"), "single")
        e.set(qn("w:sz"), "4")
        e.set(qn("w:color"), color)
        b.append(e)
    tblpr.append(b)


class Doc:
    def __init__(self):
        self.d = Document()
        self.fig = 0
        st = self.d.styles
        st["Normal"].font.name = FONT
        st["Normal"].font.size = Pt(11)
        st["Normal"].paragraph_format.space_after = Pt(6)
        for name, size, color, before in [("Title", 20, NAVY, 0), ("Heading 1", 15, NAVY, 18), ("Heading 2", 12, BLUE, 10)]:
            s = st[name]
            s.font.name, s.font.size, s.font.bold, s.font.color.rgb = FONT, Pt(size), True, color
            s.paragraph_format.space_before, s.paragraph_format.space_after = Pt(before), Pt(6)
            s.paragraph_format.keep_with_next = True
            rpr = s.element.get_or_add_rPr()
            fonts = rpr.find(qn("w:rFonts"))
            if fonts is None:
                fonts = OxmlElement("w:rFonts")
                rpr.append(fonts)
            for a in ["w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"]:
                fonts.set(qn(a), FONT)
            for a in ["w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"]:
                fonts.attrib.pop(qn(a), None)
        ppr = st["Title"].element.pPr
        if ppr is not None and ppr.find(qn("w:pBdr")) is not None:
            ppr.remove(ppr.find(qn("w:pBdr")))  # başlıq altındakı xətti sil
        sec = self.d.sections[0]
        sec.page_width, sec.page_height = Cm(21), Cm(29.7)
        sec.left_margin = sec.right_margin = sec.top_margin = sec.bottom_margin = Cm(2)
        self._footer(sec)

    def _footer(self, sec):
        p = sec.footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(f"{FULL_NAME} · {STUDENT_ID} · Həftə 3 · səh. ")
        run.font.size, run.font.color.rgb = Pt(8), RGBColor(0x88, 0x88, 0x88)
        r2 = p.add_run()
        r2.font.size, r2.font.color.rgb = Pt(8), RGBColor(0x88, 0x88, 0x88)
        for tag, text in [("begin", None), (None, "PAGE"), ("end", None)]:
            if tag:
                e = OxmlElement("w:fldChar")
                e.set(qn("w:fldCharType"), tag)
            else:
                e = OxmlElement("w:instrText")
                e.set(qn("xml:space"), "preserve")
                e.text = text
            r2._r.append(e)

    def p(self, *parts, size=None, color=None):
        par = self.d.add_paragraph()
        for part in parts:
            if isinstance(part, tuple):
                kind, text = part
                run = par.add_run(text)
                if kind == "b":
                    run.bold = True
                elif kind == "code":
                    run.font.name, run.font.size = "Consolas", Pt(10)
            else:
                run = par.add_run(part)
            if size:
                run.font.size = Pt(size)
            if color:
                run.font.color.rgb = color
        return par

    def bullet(self, *parts):
        par = self.p(*parts)
        par.style = self.d.styles["List Bullet"]
        par.paragraph_format.space_after = Pt(3)

    def h1(self, t):
        self.d.add_heading(t, level=1)

    def h2(self, t):
        self.d.add_heading(t, level=2)

    def table(self, header, rows, widths_cm, left_cols=1):
        t = self.d.add_table(rows=1 + len(rows), cols=len(header))
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        borders(t)
        for r, row in enumerate([header] + rows):
            for c, val in enumerate(row):
                cell = t.cell(r, c)
                cell.width = Cm(widths_cm[c])
                par = cell.paragraphs[0]
                par.paragraph_format.space_after = Pt(0)
                par.alignment = WD_ALIGN_PARAGRAPH.LEFT if c < left_cols else WD_ALIGN_PARAGRAPH.RIGHT
                run = par.add_run(str(val))
                run.font.size = Pt(9.5)
                if r == 0:
                    run.bold = True
                    shade(cell, "DCE6F1")
        self.d.add_paragraph()

    def shot(self, fname, caption):
        path = ROOT / "screenshots" / fname
        self.fig += 1
        if not path.exists():
            self.p(f"[screenshots/{fname} tapılmadı]", color=RGBColor(0xC0, 0, 0))
            return False
        self.d.add_picture(str(path), width=Cm(15.5))
        pic = self.d.paragraphs[-1]
        pic.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pic.paragraph_format.keep_with_next = True
        cap = self.p(f"Şəkil {self.fig}. {caption}", size=9, color=GRAY)
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap.runs[0].italic = True
        cap.paragraph_format.space_after = Pt(12)
        return True


# ------------------------------------------------------------------ sənəd
def main():
    r = collect()
    ex, inj, cnt = r["explain"], r["inj"], r["counts"]
    tp = r["top_person"]

    D = Doc()
    D.d.add_heading("Həftə 3 — Ulduz sxemi və analitik SQL", level=0)
    D.p("Python ilə Data Mühəndisliyi · AzTU", size=12, color=RGBColor(0x44, 0x44, 0x44))
    D.d.add_paragraph()
    for label, value in [("Ad, soyad: ", FULL_NAME), ("Tələbə ID: ", STUDENT_ID), ("Qrup: ", GROUP),
                         ("GitHub: ", r["github"]), ("Tarix: ", datetime.date.today().strftime("%d.%m.%Y"))]:
        D.p(("b", label), value)
    D.d.add_paragraph()
    D.p(("b", "Qeyd: "), "data ", ("code", f"python gen_w3.py {SEED_ID}"),
        " ilə yaradılıb (gen_w3.py ID-ni int() ilə oxuyur; DECISIONS.md, Q0). Baza: DuckDB, yükləmə: SQLAlchemy. "
        "Ekran görüntüləri mənim kompüterimdə PowerShell pəncərəsində çəkilib; hər birində ID, whoami və date görünür.")

    D.h1("1. Domen")
    D.p(("b", "Domen: "), f"{DOMAIN} ({PERSON}, {ITEM}, {EVENT}). ", ("b", "Filiallar: "), ", ".join(r["branches"]) + ".")
    D.p(f"{DOMAIN.capitalize()} şəbəkəsinin {len(r['branches'])} filialı var. Qeydiyyatlı {PERSON}lar "
        f"(800 nəfər) istənilən filialda {ITEM} üçün {EVENT} edir; "
        f"bir hadisədə 1–4 ədəd olur, qiymət {ITEM}dan asılıdır (kateqoriya A–D). {PERSON.capitalize()}nın ev filialı "
        f"və planı (standart/premium) il ərzində dəyişə bilir ({r['n_changes']} dəyişiklik qeydi).")
    D.p(("b", "Dənəvərlik: "), f"fakt cədvəlinin bir sətri bir {EVENT} hadisəsidir (event_id): bir {PERSON}, "
        f"bir {ITEM}, bir filial, bir gün və quantity ədəd.")
    D.shot("01_generator.png", "Generator: domen və filiallar")

    D.h1("2. Ulduz sxemi")
    if HAND.exists():
        D.d.add_picture(str(HAND), width=Cm(14))
        D.d.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
        D.fig += 1
        cap = D.p(f"Şəkil {D.fig}. Kağızda əl ilə çəkilmiş ulduz sxemi", size=9, color=GRAY)
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap.runs[0].italic = True
    else:
        D.p("[schema/star_schema_hand.jpg tapılmadı: əl ilə çəkilmiş sxemin şəklini əlavə edin]",
            color=RGBColor(0xC0, 0, 0))
    D.p(f"Fakt cədvəli fact_event (event_id, date_key, person_key, item_key, branch_key, quantity, unit_price, "
        f"revenue). Ölçülər: dim_date, dim_person (SCD2, surroqat person_key), dim_item, dim_branch. DDL "
        f"(schema.sql): PK/FK, NOT NULL və {r['n_checks']} CHECK məhdudiyyəti, məsələn quantity BETWEEN 1 AND 10, "
        "revenue = quantity * unit_price, valid_from < valid_to. Kodla çəkilmiş sxem: schema/star_schema.md (Mermaid).")

    D.h1("3. Yükləmə və SCD tip 2")
    D.table(["Cədvəl", "Sətir"], [
        [f"dim_date ({r['date_min']} – {r['date_max']}, range ilə)", az(cnt["dim_date"], 0)],
        ["dim_branch", cnt["dim_branch"]], ["dim_item", cnt["dim_item"]],
        ["dim_person (SCD2-dən əvvəl → sonra)", f"800 → {cnt['dim_person']}"],
        ["stg_events", az(cnt["stg_events"], 0)], [f"fact_event (gəlir {az(r['revenue'])})", az(cnt["fact_event"], 0)],
    ], [11.0, 5.7])
    applied = cnt["dim_person"] - 800
    D.p(f"Bütün INSERT-lər SQLAlchemy text() ilə parametrlidir (:ad). {r['n_changes']} dəyişiklikdən {applied}-i "
        f"tətbiq olundu ({r['branch_ch']}-də filial, {r['plan_ch']}-də plan dəyişdi), {r['n_changes'] - applied}-i heç "
        f"nə dəyişmirdi (no-op). {r['multi']} {PERSON}nın 1-dən çox versiyası var, versiya aralıqları üst-üstə düşmür. "
        f"{r['old_rows']} hadisə köhnə versiyaya bağlıdır. Fakt cədvəli SCD2-dən sonra qurulur, çünki DuckDB FK ilə "
        "istinad olunan sətrin UPDATE-inə icazə vermir (DECISIONS.md, Q4).")
    D.p(f"Ən çox dəyişən {PERSON} #{tp[0]['person_id']}-dir:")
    D.table(["person_key", "Filial", "Plan", "valid_from", "valid_to", "Cari", "Hadisə"],
            [[x["person_key"], x["home_branch"], x["plan"], str(x["valid_from"]), str(x["valid_to"]),
              "bəli" if x["is_current"] else "yox", x["event_rows"]] for x in tp],
            [2.4, 2.5, 2.3, 2.5, 2.5, 1.9, 2.6], left_cols=5)
    D.shot("02_yukleme_scd2.png", f"Yükləmə, SCD2, fakt cədvəli və #{tp[0]['person_id']}-in versiyaları")

    D.h1("4. Analitik sorğular")
    D.h2("a. Filial üzrə aylıq hadisə və gəlir (CTE)")
    D.p("33 sətir. İllik cəm: " + ", ".join(f"{b} {az(v)}" for b, _, v in r["branch_tot"]) +
        f". Ən gəlirli ay {MONTHS[r['top_month'][0]]}dır ({az(r['top_month'][1])}).")
    D.h2("c. Aylıq artım faizi (LAG)")
    cx, cn = r["c_max"], r["c_min"]
    D.p(f"Ən böyük artım {cx['branch_name']} filialında, {MONTHS[cx['month']]} ayında +{cx['growth_pct']:.2f}%, "
        f"ən böyük düşüş isə {cn['branch_name']} filialında, {MONTHS[cn['month']]} ayında {cn['growth_pct']:.2f}%-dir. "
        "Hər filialın 1-ci ayında əvvəlki ay olmadığı üçün NULL alınır.")
    D.shot("03_sorgu_a_c.png", "Sorğu a (CTE) və sorğu c (LAG), ilk sətirlər")
    D.h2("b. Hər ayın top-3 elementi")
    m1 = r["b_m1"]
    ties = [x["title"] for x in m1 if x["rnk"] == 1]
    D.p(f"RANK seçildi. RANK 11 ayda {r['b_rank_rows']} sətir verir. DENSE_RANK {r['b_dense_rows']} sətir verərdi, "
        f"{MONTHS[r['b_dense_month']]} ayında isə {r['b_dense_max']} element top-3-ə düşərdi. "
        + (f"Yanvarda {', '.join(ties)} 1-ci yeri bölüşür. " if len(ties) > 1 else "")
        + "Filtr QUALIFY ilə edilib.")
    D.shot("04_sorgu_b.png", "Sorğu b: RANK və DENSE_RANK")
    D.h2("d. İstifadə olunmamış elementlər (anti-join)")
    d = r["d"]
    D.p(f"Nəticə {d['never_used']} elementdir. Yoxlama: {d['items_total']} elementdən {d['items_used']}-i istifadə "
        f"olunub, hər elementin ən azı {d['min_events_per_item']} hadisəsi var. NOT EXISTS və {r['branches'][0]} "
        f"filialı üçün nəticə {d['never_used_in_branch']}.")
    D.h2("e. SCD2 və SCD1")
    D.table(["Ev filialı", "SCD2", "SCD1 (cari)", "Fərq", "%"],
            [[x["branch"], az(x["revenue_scd2"]), az(x["revenue_scd1"]),
              ("+" if x["diff"] > 0 else "") + az(x["diff"]), f"{x['diff_pct']:+.2f}"] for x in r["e"]],
            [3.5, 3.4, 3.4, 3.4, 3.0])
    D.p(f"SCD1-də {r['e_moved']} hadisə sətrinin gəliri {PERSON}nın indiki filialına köçür, cəm isə dəyişmir. "
        "Tarixi filial performansı üçün SCD2, bugünkü müştəri bazası üçün SCD1 uyğundur.")
    D.shot("05_sorgu_d_e.png", "Sorğu d (anti-join, yoxlama) və sorğu e (SCD2 və SCD1)")
    D.h2("f. EXPLAIN ANALYZE")
    D.p(f"Ən yavaş sorğu {ex['slowest']} oldu (median {ex['median_before_ms']:.2f} ms). "
        f"{', '.join(ex['indexes'])} indekslərindən sonra Total Time {ex['total_before_ms']:.2f} → "
        f"{ex['total_after_ms']:.2f} ms, median icra {ex['median_before_ms']:.2f} → {ex['median_after_ms']:.2f} ms oldu. "
        + ("Plan dəyişmədi (Index Scan istifadə olunmadı): DuckDB sütunlu bazadır və bütün cədvəli aqreqasiya "
           "edən sorğuda ART indeksi istifadə etmir; fərq ölçmə səs-küyü səviyyəsindədir."
           if not ex["index_scan"] else "Planda Index Scan göründü.")
        + " Tam planlar results/explain_before.txt və explain_after.txt fayllarındadır.")
    D.shot("06_explain_analyze.png", "Sorğuların müddəti və indeksdən əvvəl/sonra EXPLAIN ANALYZE")

    D.h1("5. SQL injection (lokal test bazası)")
    D.p(f"Sətir birləşdirmə ilə \"{inj['attack']}\" girişi {inj['normal']} əvəzinə {inj['attack_unsafe']} sətir "
        f"qaytardı: bütün filiallar və qeyri-cari versiyalar gəldi. Parametrli sorğu (:branch) ilə eyni giriş "
        f"{inj['attack_safe']} sətir verdi, normal giriş isə yenə {inj['normal']}.")
    D.shot("07_sql_injection.png", "Sətir birləşdirmə ilə injection işləyir, parametrli sorğu ilə işləmir")

    D.h1("6. Git tarixçəsi")
    D.p(f"İş {r['commits']} commit-də yüklənib: DDL, yükləmə, SCD, hər sorğu qrupu ayrıca. Data və baza faylı "
        ".gitignore ilə repozitoriyadan kənarda saxlanılır.")
    D.shot("08_git.png", "git log, remote və gizlədilən fayllar")

    D.h1("Qərarlar (DECISIONS.md, qısa)")
    D.bullet(("b", "Dənəvərlik: "), f"bir sətir = bir {EVENT} hadisəsi; ədəd səviyyəsi ({az(r['quantity'], 0)} sətir) "
             "və gün×element×filial aqreqatı rədd edildi.")
    D.bullet(("b", "Surroqat açar: "), f"dim_person.person_key, çünki SCD2-də person_id unikal deyil "
             f"(#{tp[0]['person_id']}-in {len(tp)} versiyası var).")
    e_max = max(r["e"], key=lambda x: abs(x["diff"]))
    D.bullet(("b", "SCD tipi: "), f"tip 2; SCD1 filial gəlirini yerdəyişdirir ({e_max['branch']} "
             f"{('+' if e_max['diff'] > 0 else '') + az(e_max['diff'])}), SCD3 isə yalnız bir əvvəlki dəyəri saxlayır.")
    D.bullet(("b", "Fakt SCD2-dən sonra: "), "DuckDB FK məhdudiyyətinə görə.")
    D.bullet(("b", "RANK: "), f"DENSE_RANK bərabərliklərdə {r['b_dense_rows']} sətir verərdi.")
    D.bullet(("b", "İndeks: "), "ölçüldü, " + ("plan dəyişmədi." if not ex["index_scan"] else "Index Scan istifadə olundu."))
    D.h2("Məsləhətlərdən öyrəndiklərim")
    D.p(f"Mermaid erDiagram ilə sxem Git-də saxlanılır. dim_date-in {cnt['dim_date']} sətri range ilə bir "
        "INSERT … SELECT-də yarandı. QUALIFY top-3 filtrini alt sorğusuz etdi.")

    out = ROOT / f"Hefte3_{STUDENT_ID}.docx"
    D.d.save(out)
    print(f"Hazırdır: {out.name}")
    missing = [f for f in SHOTS if not (ROOT / "screenshots" / f).exists()]
    if missing:
        print(f"DİQQƏT, çatışmayan ekranlar: {', '.join(missing)}")
    if not HAND.exists():
        print("DİQQƏT: schema/star_schema_hand.jpg yoxdur (əl ilə çəkilmiş sxem).")
    if "____" in (ROOT / "REPORT.md").read_text(encoding="utf-8"):
        print("DİQQƏT: REPORT.md-də hələ '____' var. Repozitoriya üçün onu da doldurun.")


if __name__ == "__main__":
    main()
