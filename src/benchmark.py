import csv
import json
import time
import tracemalloc
from collections import defaultdict
from pathlib import Path

import duckdb
import pandas as pd
import pyarrow as pa
import pyarrow.csv as pacsv
import pyarrow.parquet as pq


SID = "2026201163"
ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = ROOT / f"sales_{SID}.csv"
JSONL_PATH = ROOT / f"sales_{SID}.jsonl"
SNAPPY_PATH = ROOT / f"sales_{SID}_snappy.parquet"
ZSTD_PATH = ROOT / f"sales_{SID}_zstd.parquet"


def timed(call, repeats=3):
    durations = []
    result = None
    for _ in range(repeats):
        start = time.perf_counter()
        result = call()
        durations.append(time.perf_counter() - start)
    return result, sum(durations) / len(durations)


def csv_line_generator():
    with CSV_PATH.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            yield row


def manual_aggregate():
    tracemalloc.start()
    totals = defaultdict(float)
    invalid_count = 0
    comma_decimal_count = 0
    row_count = 0

    for row in csv_line_generator():
        row_count += 1
        raw_amount = row["amount"].strip()
        if "," in raw_amount:
            comma_decimal_count += 1
        try:
            amount = float(raw_amount.replace(",", "."))
        except (TypeError, ValueError):
            invalid_count += 1
            continue

        key = (row["category"], row["store"])
        totals[key] += amount

    _, peak_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return totals, invalid_count, comma_decimal_count, row_count, peak_bytes


def pandas_aggregate():
    tracemalloc.start()
    totals = defaultdict(float)
    for chunk in pd.read_csv(CSV_PATH, chunksize=100_000):
        amount = pd.to_numeric(chunk["amount"].astype(str).str.replace(",", ".", regex=False), errors="coerce")
        valid = amount.notna()
        chunk = chunk.loc[valid].assign(amount=amount.loc[valid])
        grouped = chunk.groupby(["category", "store"], as_index=False)["amount"].sum()
        for row in grouped.itertuples(index=False):
            totals[(row.category, row.store)] += float(row.amount)
    _, peak_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return totals, peak_bytes


def duckdb_aggregate():
    tracemalloc.start()
    relation = duckdb.sql(
        f"""
        SELECT category, store,
               sum(CAST(replace(CAST(amount AS VARCHAR), ',', '.') AS DOUBLE)) AS amount
        FROM read_csv_auto('{str(CSV_PATH).replace(chr(92), "/")}',
                           header=true, all_varchar=true)
        WHERE try_cast(replace(CAST(amount AS VARCHAR), ',', '.') AS DOUBLE) IS NOT NULL
        GROUP BY category, store
        """
    )
    totals = {}
    for category, store, amount in relation.fetchall():
        totals[(category, store)] = float(amount)
    _, peak_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return totals, peak_bytes


def jsonl_write():
    with JSONL_PATH.open("w", encoding="utf-8") as output:
        for row in csv_line_generator():
            output.write(json.dumps(row, ensure_ascii=False) + "\n")


def parquet_write(path, compression):
    table = pacsv.read_csv(
        CSV_PATH,
        convert_options=pacsv.ConvertOptions(
            column_types={
                "id": pa.int64(),
                "category": pa.string(),
                "store": pa.string(),
                "amount": pa.string(),
                "sold_at": pa.string(),
            }
        ),
    )
    amount = pa.array(
        [float(str(value).replace(",", ".")) if value is not None else None for value in table["amount"].to_pylist()],
        type=pa.float64(),
    )
    table = table.set_column(table.schema.get_field_index("amount"), "amount", amount)
    pq.write_table(table, path, compression=compression)


def full_read_csv():
    pd.read_csv(CSV_PATH)


def full_read_jsonl():
    pd.read_json(JSONL_PATH, lines=True)


def full_read_parquet(path):
    pd.read_parquet(path)


def amount_read_csv():
    pd.read_csv(CSV_PATH, usecols=["amount"])


def amount_read_jsonl():
    pd.read_json(JSONL_PATH, lines=True).loc[:, ["amount"]]


def amount_read_parquet(path):
    pq.read_table(path, columns=["amount"])


def main():
    manual, invalid_count, comma_decimal_count, csv_row_count, manual_peak = manual_aggregate()
    pandas_result, pandas_peak = pandas_aggregate()
    duckdb_result, duckdb_peak = duckdb_aggregate()

    if dict(manual) != dict(pandas_result):
        print("PANDAS differs by:", {key: (manual[key], pandas_result[key]) for key in manual.keys() if abs(manual[key] - pandas_result[key]) > 0.01})
    if dict(manual) != dict(duckdb_result):
        print("DUCKDB differs by:", {key: (manual[key], duckdb_result[key]) for key in manual.keys() if abs(manual[key] - duckdb_result[key]) > 0.01})

    _, jsonl_write_time = timed(jsonl_write)
    _, snappy_write_time = timed(lambda: parquet_write(SNAPPY_PATH, "snappy"))
    _, zstd_write_time = timed(lambda: parquet_write(ZSTD_PATH, "zstd"))

    _, csv_full_time = timed(full_read_csv)
    _, jsonl_full_time = timed(full_read_jsonl)
    _, snappy_full_time = timed(lambda: full_read_parquet(SNAPPY_PATH))
    _, zstd_full_time = timed(lambda: full_read_parquet(ZSTD_PATH))

    _, csv_amount_time = timed(amount_read_csv)
    _, jsonl_amount_time = timed(amount_read_jsonl)
    _, snappy_amount_time = timed(lambda: amount_read_parquet(SNAPPY_PATH))
    _, zstd_amount_time = timed(lambda: amount_read_parquet(ZSTD_PATH))

    _, manual_time = timed(manual_aggregate)
    _, pandas_time = timed(pandas_aggregate)
    _, duckdb_time = timed(duckdb_aggregate)

    report = {
        "sid": SID,
        "csv_rows": csv_row_count,
        "csv_bytes": CSV_PATH.stat().st_size,
        "invalid_amount_count": invalid_count,
        "comma_decimal_count": comma_decimal_count,
        "manual_peak_bytes": manual_peak,
        "pandas_peak_bytes": pandas_peak,
        "duckdb_peak_bytes": duckdb_peak,
        "manual_time": manual_time,
        "pandas_time": pandas_time,
        "duckdb_time": duckdb_time,
        "manual_aggregate": {f"{key[0]}|{key[1]}": round(value, 2) for key, value in sorted(manual.items())},
        "jsonl_bytes": JSONL_PATH.stat().st_size,
        "snappy_bytes": SNAPPY_PATH.stat().st_size,
        "zstd_bytes": ZSTD_PATH.stat().st_size,
        "jsonl_write_time": jsonl_write_time,
        "snappy_write_time": snappy_write_time,
        "zstd_write_time": zstd_write_time,
        "csv_full_time": csv_full_time,
        "jsonl_full_time": jsonl_full_time,
        "snappy_full_time": snappy_full_time,
        "zstd_full_time": zstd_full_time,
        "csv_amount_time": csv_amount_time,
        "jsonl_amount_time": jsonl_amount_time,
        "snappy_amount_time": snappy_amount_time,
        "zstd_amount_time": zstd_amount_time,
    }
    (ROOT / "benchmark_results.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
