"""Ortaq parametrlər: yollar, domen və SQLAlchemy engine.

YALNIZ BU SƏTRİ YOXLAYIN: STUDENT_ID sizin tələbə ID-niz olmalıdır.
"""
import re
from pathlib import Path

from sqlalchemy import create_engine, text

STUDENT_ID = "M2026201180"

# gen_w3.py ID-ni int() ilə oxuyur, "M" hərfi qəbul olunmur -> yalnız rəqəmlər (DECISIONS.md, Q0)
SEED_ID = int(re.sub(r"\D", "", STUDENT_ID))

# gen_w3.py ilə eyni siyahı: domen ID-yə görə seçilir
DOMAINS = [("kitabxana", "oxucu", "kitab", "götürmə"), ("kinoteatr", "tamaşaçı", "film", "bilet"),
           ("fitnes", "üzv", "məşq", "ziyarət"), ("onlayn_kurs", "tələbə", "kurs", "qeydiyyat")]
DOMAIN, PERSON, ITEM, EVENT = DOMAINS[SEED_ID % 4]

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
QUERIES = ROOT / "queries"
DB_PATH = DATA / f"{DOMAIN}.duckdb"


def csv_path(name: str) -> Path:
    return DATA / f"{DOMAIN}_{name}_{SEED_ID}.csv"


def get_engine(path: Path = DB_PATH):
    return create_engine(f"duckdb:///{path.as_posix()}")


def first_branch() -> str:
    """Bazadakı birinci filial (sorğu parametrləri və SQL injection nümunəsi üçün)."""
    engine = get_engine()
    with engine.connect() as conn:
        name = conn.execute(text("SELECT branch_name FROM dim_branch ORDER BY branch_key LIMIT 1")).scalar()
    engine.dispose()  # bazanı bağla: sql_injection_demo.py faylın surətini çıxarır
    return name


def run_sql_file(conn, path: Path):
    """; ilə ayrılmış SQL faylını icra edir (DDL üçün)."""
    sql = path.read_text(encoding="utf-8")
    body = "\n".join(line for line in sql.splitlines() if not line.strip().startswith("--"))
    for stmt in body.split(";"):
        if stmt.strip():
            conn.execute(text(stmt))
