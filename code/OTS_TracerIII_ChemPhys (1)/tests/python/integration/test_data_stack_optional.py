"""Integration: optional `[data]` extra (pyarrow, duckdb, polars) when installed."""

from __future__ import annotations

import pytest

pytestmark = pytest.mark.integration

duckdb = pytest.importorskip("duckdb")
pyarrow = pytest.importorskip("pyarrow")
polars = pytest.importorskip("polars")


def test_polars_roundtrip_parquet_tmp_path(tmp_path) -> None:
    df = polars.DataFrame({"a": [1, 2], "b": ["x", "y"]})
    path = tmp_path / "t.parquet"
    df.write_parquet(path)
    back = polars.read_parquet(path)
    assert back.equals(df)


def test_duckdb_query_arrow() -> None:
    conn = duckdb.connect(database=":memory:")
    try:
        rel = conn.sql("SELECT 1 AS v UNION ALL SELECT 2 AS v ORDER BY v")
        tbl = rel.fetch_arrow_table()
        assert pyarrow.types.is_integer(tbl["v"].type)
        assert tbl.num_rows == 2
    finally:
        conn.close()
