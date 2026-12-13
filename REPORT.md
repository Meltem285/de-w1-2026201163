# Həftə 1 Hesabat — ID 2026201163

## (a) Ən səmərəli format

CSV faylının başlanğıc ölçüsü **43.111962 MB**, 1,009,797 data sətri. JSON Lines ölçüsü **107.228890 MB**, Snappy Parquet **8.109579 MB**, Zstd Parquet isə **4.994083 MB** oldu. Üç ölçmənin ortasında Zstd ən sürətli tam oxuma zamanı (**0.134135 s**) və Snappy-yə yaxın yazma (**1.241410 s**, Snappy 1.224149 s) göstərdi. Zstd eyni zamanda ən kiçik fayl idi, ona görə bu datada **ən səmərəli format Zstd-sıxılmış Parquet** seçildi.

| Format | Fayl ölçüsü (MB) | Yazma (s) | Tam oxuma (s) | Yalnız amount (s) |
|---|---:|---:|---:|---:|
| CSV | 43.111962 | — | 0.155654 | 0.190689 |
| JSON Lines | 107.228890 | 11.201674 | 7.884346 | 7.547360 |
| Parquet, Snappy | 8.109579 | 1.224149 | 0.145417 | 0.013156 |
| Parquet, Zstd | 4.994083 | 1.241410 | 0.134135 | 0.011127 |

## (b) Vergüllü mağaza dəyəri

`store="Bakı, Nərimanov"` CSV writer tərəfindən **`"Bakı, Nərimanov"`** kimi saxlanıb. CSV parser vergülün cəmi quote daxilində olduğuna görə sahə ayırıcısı saymadı; beləliklə sütunlar sürüşmədi. Tapşırıqda sətir-sətir generatorlu, Pandas chunk və DuckDB oxumağında da bu sahə düzgün ayrıldı.

## (c) Ədədi çevrilməyən dəyərlər

Xam data içində 3041 sətirdə `amount` vergül decimal ayırıcı ilə yazılmışdı (`12,34` formatı). Heç bir həqiqi çevrilməz dəyər tapılmadı: `float()`-dan əvvəl vergül nöqtəyə çevrilib və bütün 1,009,797 sətir emal olundu. Bu normalizasiya aqreqasiya nəticəsində ümumi gəliri **33,474,209.64** etdi; düzgün çevrilmədən imtina olunsaydı bu məbləğ itirilə bilərdi.

Üç aqreqasiya nəticəsi tam eynidir: generator/Python **17.1923 s** və 78,589 B tracemalloc zirvəsi, pandas chunksize **7.7946 s** və 8,563,386 B, DuckDB **0.4219 s** və 11,471 B göstərdi.
