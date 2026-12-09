#!/usr/bin/env python3

import logging
import os
import time

import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

DATA_DIR = os.getenv("DATA_DIR", "data")
OUTPUT_DIR = os.getenv("OUTPUT_DIR", "output")


def read_data(filename, wine_type):
    try:
        df = pd.read_csv(filename, sep=";")
    except FileNotFoundError:
        logger.error("File not found: %s", filename)
        raise
    df["wine_type"] = wine_type
    logger.info("Read %s rows from %s", len(df), filename)
    return df


def extract(data_dir):
    red = read_data(os.path.join(data_dir, "winequality-red.csv"), "red")
    white = read_data(os.path.join(data_dir, "winequality-white.csv"), "white")
    return red, white


def standardize_columns(df):
    df.columns = df.columns.str.lower().str.replace(" ", "_")
    return df


def clean_data(df):
    for col in df.columns:
        if col != "wine_type":
            df[col] = pd.to_numeric(df[col], errors="coerce")

    before = len(df)
    df = df.drop_duplicates()
    logger.info("Removed %s duplicate rows", before - len(df))

    valid = df.dropna()
    valid = valid[(valid["alcohol"] > 0) & (valid["alcohol"] <= 20)]
    valid = valid[valid["quality"].between(0, 10)]
    logger.info("Rejected %s invalid rows", len(df) - len(valid))

    valid["quality"] = valid["quality"].astype(int)
    return valid.reset_index(drop=True)


def summarize(df):
    summary = df.groupby(["wine_type", "quality"]).agg(
        wine_count=("alcohol", "size"),
        avg_alcohol=("alcohol", "mean"),
    ).reset_index()
    summary["avg_alcohol"] = summary["avg_alcohol"].round(2)
    return summary


def transform(red, white):
    df = pd.concat([standardize_columns(red), standardize_columns(white)], ignore_index=True)
    df = clean_data(df)
    return summarize(df)


def load_data(df, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "summary.csv")
    df.to_csv(path, index=False)
    logger.info("Wrote %s rows to %s", len(df), path)
    return path


def main(data_dir=DATA_DIR, out_dir=OUTPUT_DIR):
    start = time.time()
    red, white = extract(data_dir)
    summary = transform(red, white)
    load_data(summary, out_dir)
    logger.info("Pipeline finished in %.2f s", time.time() - start)


if __name__ == "__main__":
    main()
