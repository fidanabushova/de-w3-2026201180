# Ulduz sxemi (Mermaid)

Kağızda əl ilə çəkilmiş versiya: `schema/star_schema_hand.jpg`.

```mermaid
erDiagram
    dim_date ||--o{ fact_event : date_key
    dim_person ||--o{ fact_event : person_key
    dim_item ||--o{ fact_event : item_key
    dim_branch ||--o{ fact_event : branch_key

    fact_event {
        INTEGER event_id PK "degenerate"
        INTEGER date_key FK
        INTEGER person_key FK "SCD2 versiyası"
        INTEGER item_key FK
        INTEGER branch_key FK "hadisənin filialı"
        TINYINT quantity "CHECK 1..10"
        DECIMAL unit_price
        DECIMAL revenue "= quantity * unit_price"
    }
    dim_date {
        INTEGER date_key PK "YYYYMMDD"
        DATE full_date
        SMALLINT year
        TINYINT quarter
        TINYINT month
        VARCHAR month_name
        TINYINT iso_weekday
        BOOLEAN is_weekend
    }
    dim_person {
        INTEGER person_key PK "surroqat"
        INTEGER person_id "təbii açar"
        VARCHAR name
        VARCHAR home_branch
        VARCHAR plan
        DATE valid_from
        DATE valid_to
        BOOLEAN is_current
    }
    dim_item {
        INTEGER item_key PK
        INTEGER item_id
        VARCHAR title
        VARCHAR category
        DECIMAL price
    }
    dim_branch {
        INTEGER branch_key PK
        VARCHAR branch_name
    }
```
