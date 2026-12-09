import pandas as pd
import pytest

from wine_etl.pipeline import (
    clean_data,
    extract,
    load_data,
    main,
    read_data,
    standardize_columns,
    summarize,
)


def test_read_data_reads_semicolon_file_and_adds_wine_type(tmp_path):
    file = tmp_path / "wine.csv"
    file.write_text("alcohol;quality\n9.4;5\n")
    df = read_data(file, "red")
    assert list(df.columns) == ["alcohol", "quality", "wine_type"]
    assert df.iloc[0].to_dict() == {"alcohol": 9.4, "quality": 5, "wine_type": "red"}


def test_read_data_missing_file_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        read_data(tmp_path / "nope.csv", "red")


def test_extract_reads_sample_files():
    red, white = extract("data")
    assert len(red) == 11
    assert len(white) == 9


def test_standardize_columns():
    df = pd.DataFrame(columns=["Fixed Acidity", "pH"])
    assert list(standardize_columns(df).columns) == ["fixed_acidity", "ph"]


def test_clean_data_removes_duplicates():
    df = pd.DataFrame({
        "alcohol": [10.0, 10.0, 11.0],
        "quality": [5, 5, 6],
        "wine_type": ["red", "red", "red"],
    })
    assert len(clean_data(df)) == 2


def test_clean_data_rejects_missing_and_invalid_values():
    # missing, negative, text, and quality over 10 are all rejected
    df = pd.DataFrame({
        "alcohol": [None, -1.0, "abc", 10.0, 10.0],
        "quality": [5, 5, 5, 11, 7],
        "wine_type": ["red"] * 5,
    })
    result = clean_data(df)
    assert len(result) == 1
    assert result.iloc[0]["quality"] == 7


def test_summarize_counts_and_averages():
    df = pd.DataFrame({
        "alcohol": [10.0, 11.0, 12.0],
        "quality": [5, 5, 6],
        "wine_type": ["red", "red", "white"],
    })
    result = summarize(df)
    assert len(result) == 2
    assert result.iloc[0].to_dict() == {
        "wine_type": "red", "quality": 5, "wine_count": 2, "avg_alcohol": 10.5,
    }


def test_load_data_saves_expected_columns_and_values(tmp_path):
    df = pd.DataFrame({"wine_type": ["red"], "quality": [5], "avg_alcohol": [10.5]})
    path = load_data(df, tmp_path / "out")
    saved = pd.read_csv(path)
    assert list(saved.columns) == ["wine_type", "quality", "avg_alcohol"]
    assert saved.iloc[0].to_dict() == {"wine_type": "red", "quality": 5, "avg_alcohol": 10.5}


def test_full_pipeline_matches_expected_output(tmp_path):
    main("data", tmp_path)
    actual = pd.read_csv(tmp_path / "summary.csv")
    expected = pd.read_csv("expected/summary.csv")
    pd.testing.assert_frame_equal(actual, expected)
