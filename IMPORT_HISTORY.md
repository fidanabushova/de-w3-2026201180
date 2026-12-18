# İlkin paketdən köçürülmüş Git mərhələləri

Aşağıdakı SHA-lar ZIP paketindəki orijinal commit-lərə aiddir. GitHub-a import zamanı həmin mərhələlər yeni commit-lər kimi köçürülüb; tarix və SHA-lar fərqlidir.

| Orijinal SHA | Mərhələ |
|---|---|
| `1735c54d51e38407a9664b71675f8e24aa8d728b` | Mühit: venv (duckdb, sqlalchemy, duckdb-engine), generator, .gitignore |
| `7055980f80ddf6bd6b5bc94f273909e3b3dbb8b8` | DDL: ulduz sxemi (PK/FK, NOT NULL, CHECK) və Mermaid sxem |
| `0546fa59b2e8acdc4244450383d9eed29c58e05b` | Yükləmə: SQLAlchemy ilə parametrli INSERT, dim_date range ilə |
| `361bc5d52667c942d271034522e6f3c58e22c517` | Fakt cədvəli: point-in-time join (SCD2-dən sonra) |
| `a7e2f2e2ef3582a8941b6e8394a730d6b7b90ca2` | SCD tip 2: changes -> dim_person versiyaları və ən çox dəyişən şəxs sorğusu |
| `c1c2b5ac5544d6a44b138153d35fa2244b4eee48` | Sorğu a: filial üzrə aylıq hadisə sayı və gəlir (CTE) |
| `07dd6373853ab7e892aa909b90b6e49bdf85c809` | Sorğu b: hər ayın top-3 elementi — RANK və DENSE_RANK, QUALIFY |
| `19653d9110efd9a5628f939f6255db0c4450bc43` | Sorğu c: filial üzrə aylıq artım faizi (LAG) |
| `98357484679add35ae87e197ca74781a86cd2011` | Sorğu d: istifadə olunmamış elementlər (anti-join) |
| `6fb2561d1aee8488553bfa2c5b0b65a1a33cc49d` | Sorğu e: ev filialı üzrə gəlir — SCD2 və SCD1 |
| `f3877151c35063aaae88c9067c7d0671eab21b01` | Sorğu f: ən yavaş sorğu üçün indeksdən əvvəl/sonra EXPLAIN ANALYZE |
| `e7ded73f91e5516001e034624fbcae8e3ee771de` | SQL injection: lokal test bazasında sətir birləşdirmə və parametrli sorğu |
| `10d73a6455debbe1c19a64239c29962b3846331a` | Hesabat: REPORT, DECISIONS, AI_USAGE |
| `14304e906d28bdf3fbe928cee014918aef8760ca` | Ekran görüntüləri: generator, yükləmə/SCD2, sorğular, EXPLAIN, SQL injection |
| `79771e7e54920f10aa79bcd8d494e2c2cba8fbd1` | Ekran görüntüsü: git log |
