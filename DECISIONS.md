# Qərar jurnalı

## 1. ədədi çevrilməyən amount dəyərləri
- **Qərar:** CSV-də vergülle decimal yazılan dəyərləri nöqtəyə çevirib `float` ilə emal etdik və dönüşə bilməyən sətri sayıb çıxardıq.
- **Rədd edilən alternativ:** Səhvləri tamamilə atmaq və saymağı; CSV-ni generator mənasında parser ilə yanlış `NaN` və ya stolb sütununa ayırmaq.
- **Səbəb:** Bu data generatoru məbləği 0.3% ehtimalla vergüllə yazır. Say və ümumi məbləğlərə təsiri əvvəlcə müəyyən etmək lazımdır.

## 2. CSV-də vergüllü mağaza adı
- **Qərar:** CSV oxumaqda `csv.DictReader` və Pandas default CSV parserindən istifade etdik; CSV writer `"Bakı, Nərimanov"` dəyərini tırnaqla yazdığına görə sütun sürüşməsi olmur.
- **Rədd edilən alternativ:** Vergüllə `split(",")` istifadə etmək.
- **Səbəb:** CSV standartı üzrə vergüllü sahə quote olunmalıdır; generator CSV writer avtomatik quote edib.

## 3. Aqreqasiya üsulu
- **Qərar:** Ədədi nəticəni generator Python, pandas chunk və DuckDB ilə ayrı-ayrılıqda hesablayıb eyni saxlama açarları və məbləğlər ilə yoxladıq.
- **Rədd edilən alternativ:** Yalnız bir üsula güvənmək və digər üsulların nəticəsini yoxlamamaq.
- **Səbəb:** Üç metodun eyni olması generator nəticələrini təkrar yoxlayır və yanlış CSV parserini aşkar edir.
