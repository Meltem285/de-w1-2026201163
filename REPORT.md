# Həftə 1 Hesabat — Tələbə ID: 2026201163

**(a) Ən səmərəli format.** CSV: **43.111962 MB**, tam oxuma **0.155654 s**; JSONL: **107.228890 MB**, yazma **11.201674 s**, tam oxuma **7.884346 s**; Snappy Parquet: **8.109579 MB**, yazma **1.224149 s**, tam oxuma **0.145417 s**, amount oxuma **0.013156 s**; Zstd Parquet: **4.994083 MB**, yazma **1.241410 s**, tam oxuma **0.134135 s**, amount oxuma **0.011127 s**. Zstd həm ən kiçikdir, həm də ən sürətli tam və amount oxumasını verir: bu datada ən səmərəli format Zstd-sıxılmış Parquet-dir.

**(b) Vergüllü mağaza dəyəri.** CSV-də `store="Bakı, Nərimanov"` generator və CSV writer tərəfindən `"Bakı, Nərimanov"` kimi tırnaq içində saxlanıb. CSV parser sahəni vergüllə ayırarkən tırnaqları standart olaraq nəzərə aldığı üçün sütunlar sürüşməyib.

**(c) Ədədi çevrilməyən dəyərlər.** 3041 sətirdə `amount` vergüllə decimal yazılmışdı (`12,34`). Vergül nöqtəyə çevrilib `float` tipinə keçirilmiş, düzgün çevrilə bilməyən real dəyər **0** sayılmışdır. Ümumi aqregasiya **33,474,209.64** olmuşdur. Python generator: **17.1923 s**, zirvə yaddaş **78,589 B**; pandas chunksize: **7.7946 s**, **8,563,386 B**; DuckDB: **0.4219 s**, **11,471 B**. Üç metodun kateqoriya × mağaza nəticələri tam eyni olub.
