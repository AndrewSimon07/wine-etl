# wine-etl

A containerized ETL pipeline for the UCI Wine Quality data. It reads the red and white wine CSV files, cleans and combines them, and saves the average alcohol content and the number of wines for each wine type and quality score.

## Architecture

![Architecture diagram](assets/architecture.png)

## Data source

The data comes from the [Wine Quality dataset](https://archive.ics.uci.edu/dataset/186/wine+quality) of the UCI Machine Learning Repository.

> P. Cortez, A. Cerdeira, F. Almeida, T. Matos and J. Reis. Modeling wine preferences by data mining from physicochemical properties. Decision Support Systems, 47(4):547-553, 2009.

The files in `data/` are small excerpts of the original red and white wine files (semicolon-separated). They also contain rows added on purpose to test the pipeline: a duplicate row in each file, a blank alcohol value in the red file, and a negative alcohol value in the white file.

## What the pipeline does

1. **Extract:** read `winequality-red.csv` and `winequality-white.csv` (separator `;`) and add a `wine_type` column.
2. **Transform:**
   - make the column names lowercase with underscores (`fixed acidity` becomes `fixed_acidity`)
   - combine the red and white wines into one table
   - convert all measurements to numbers
   - remove duplicate rows
   - reject rows with a missing value, an alcohol value that is not above 0 and at most 20, or a quality score outside 0 to 10
   - count the wines and average the alcohol by `wine_type` and `quality`
3. **Load:** save the result as `output/summary.csv`.

The log reports the rows read, duplicates removed, rows rejected, rows written and the elapsed time.

## Requirements

Docker. Python and the dependencies are installed inside the image, so nothing else is needed on your computer.

## Build, run, and test

Run these commands from the root of the repository.

Build the image:

```
docker build -t wine-etl .
```

Run the pipeline on the sample data in `data/`. The `data` folder is mounted read-only and the `output` folder is mounted so the result stays on your computer after the container exits:

```
docker run --rm -v "$(pwd)/data:/app/data:ro" -v "$(pwd)/output:/app/output" wine-etl
```

Run the tests inside the container (the command fails with a non-zero exit status if a test fails):

```
docker run --rm wine-etl pytest -v
```

## Configuration

The pipeline reads two optional environment variables. The Docker image already sets them, so nothing has to be configured to run the commands above. `.env.example` lists them.

| Variable | Default in the image | Meaning |
|---|---|---|
| `DATA_DIR` | `/app/data` | folder with the two input CSV files |
| `OUTPUT_DIR` | `/app/output` | folder where `summary.csv` is written |

## Output

The result is `output/summary.csv` in your copy of the repository. For the sample data it contains:

```
wine_type,quality,wine_count,avg_alcohol
red,5,6,9.72
red,6,1,9.8
red,7,2,9.75
white,5,1,12.0
white,6,6,9.82
```

This is the same as `expected/summary.csv`, which the full pipeline test compares against.

Example log of a run on the sample data:

```
INFO: Read 11 rows from /app/data/winequality-red.csv
INFO: Read 9 rows from /app/data/winequality-white.csv
INFO: Removed 2 duplicate rows
INFO: Rejected 2 invalid rows
INFO: Wrote 5 rows to /app/output/summary.csv
INFO: Pipeline finished in 0.04 s
```

## Tests

`tests/test_pipeline.py` has 9 tests with small fixed inputs. They check:

- extraction: the expected rows and columns, and an error for a missing file
- transformation: column names, duplicate removal and the summary values
- invalid or missing data: missing, negative, text and out-of-range values are rejected
- loading: the saved file has the expected columns and values
- the complete pipeline: the sample data produces `expected/summary.csv`

## Project structure

```
src/wine_etl/pipeline.py   the extract, transform, and load functions
tests/test_pipeline.py     automated tests
data/                      sample input files
expected/summary.csv       expected output for the sample data
output/                    pipeline output (mounted from the host)
assets/                    architecture diagram
Dockerfile                 image definition
pyproject.toml, uv.lock    dependencies
```

## License

See the [LICENSE](LICENSE) file.
