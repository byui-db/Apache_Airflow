import pandas as pd
import polars as pl

from dags.utils import build_batch_merge_sql, save_dataframe


def test_save_dataframe_pandas_and_polars_match(tmp_path):
    data = {"a": [1, 2], "b": ["x", "y"]}
    pandas_csv = tmp_path / "pandas.csv"
    polars_csv = tmp_path / "polars.csv"

    save_dataframe(pd.DataFrame(data), str(pandas_csv))
    save_dataframe(pl.DataFrame(data), str(polars_csv))

    assert pandas_csv.read_text() == polars_csv.read_text() == "a,b\n1,x\n2,y\n"


def test_build_batch_merge_sql_is_one_statement():
    sql = build_batch_merge_sql("W", "W_STAGING", ["DATE", "CITY", "MAX_TEMP"], ["DATE", "CITY"])
    assert sql == (
        "MERGE INTO W t USING W_STAGING s ON t.DATE = s.DATE AND t.CITY = s.CITY"
        " WHEN MATCHED THEN UPDATE SET t.MAX_TEMP = s.MAX_TEMP"
        " WHEN NOT MATCHED THEN INSERT (DATE, CITY, MAX_TEMP) VALUES (s.DATE, s.CITY, s.MAX_TEMP)"
    )


def test_build_batch_merge_sql_keys_only_has_no_update():
    sql = build_batch_merge_sql("T", "T_STAGING", ["ID"], ["ID"])
    assert "WHEN MATCHED" not in sql and sql.endswith("INSERT (ID) VALUES (s.ID)")
