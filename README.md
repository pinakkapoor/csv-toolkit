# csv-toolkit

got tired of writing the same pandas cleanup code every time i got a new csv dump at work. this does the boring stuff from the command line — type inference, null checking, dedup, splitting large files.

## usage

```bash
# check what's in a csv
python csv_toolkit.py info data.csv

# clean up whitespace, standardize nulls, remove empty rows
python csv_toolkit.py clean data.csv -o cleaned.csv

# deduplicate on specific columns
python csv_toolkit.py dedup data.csv --columns email,name

# split a big file into chunks
python csv_toolkit.py split huge_file.csv --rows 5000
```

## the info command

probably the most useful thing here. shows column types (auto-detected), null rates, unique counts, and a sample value for each column. saves a lot of `df.info()` / `df.describe()` back and forth in jupyter.

no external dependencies — just stdlib.
