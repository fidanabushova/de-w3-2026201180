"""Fakt cədvəli: stg_events + ölçülər, şəxsin versiyası hadisə tarixinə görə (SCD2)."""
from sqlalchemy import text

from common import get_engine

BUILD = text("""
    INSERT INTO fact_event
    SELECT s.event_id, CAST(strftime(s.event_date, '%Y%m%d') AS INTEGER), v.person_key,
           f.item_key, b.branch_key, s.quantity, f.price, s.quantity * f.price
    FROM stg_events s
    JOIN dim_item f   ON f.item_id = s.item_id
    JOIN dim_branch b ON b.branch_name = s.branch
    JOIN dim_person v ON v.person_id = s.person_id
                     AND s.event_date >= v.valid_from AND s.event_date < v.valid_to
""")


def main():
    with get_engine().begin() as conn:
        conn.execute(text("DELETE FROM fact_event"))
        conn.execute(BUILD)
        n, rev = conn.execute(text("SELECT COUNT(*), SUM(revenue) FROM fact_event")).one()
        old = conn.execute(text("""SELECT COUNT(*) FROM fact_event f
                                   JOIN dim_person v USING (person_key) WHERE NOT v.is_current""")).scalar()
        bad = conn.execute(text("""SELECT COUNT(*) FROM fact_event f
                                   JOIN dim_date d USING (date_key) JOIN dim_person v USING (person_key)
                                   WHERE NOT (d.full_date >= v.valid_from AND d.full_date < v.valid_to)""")).scalar()
    print(f"fact_event       : {n} sətir, gəlir {rev:,.2f}")
    print(f"köhnə (qeyri-cari) versiyaya bağlanan hadisə: {old}")
    print(f"yoxlama: versiya aralığına düşməyən fakt = {bad}")


if __name__ == "__main__":
    main()
