# Raw data: MetroPT-3

The raw data is **not stored in this repository** (218 MB, above GitHub's file limit).

## Source
- Dataset: MetroPT-3 (UCI Machine Learning Repository, id 791)
- Page: https://archive.ics.uci.edu/dataset/791/metropt%2B3%2B
- License: CC BY 4.0 (check the dataset page before reuse)
- Authors: Davari, Veloso, Ribeiro, Pereira, Gama (INESC TEC)

## Download
1. Open the dataset page and download the archive.
2. Unzip it into this folder (`data/raw/`).
3. Expected file: `MetroPT3(AirCompressor).csv`.

## Integrity check
- Size: 218,300,507 bytes
- Lines: 1,516,949 (1 header + 1,516,948 readings)
- SHA-256: `db30ccb4ea402e3c8bf2c99db06e288d4f2a772f6928f9dbe26a920d69793e24`

Windows: `certutil -hashfile "MetroPT3(AirCompressor).csv" SHA256`
Linux/macOS: `sha256sum "MetroPT3(AirCompressor).csv"`

## Known characteristics (measured)
- Readings every 10 seconds (the dataset page says 1 Hz and 15,169,480 points:
  the published file has ten times fewer rows).
- Period: 2020-02-01 00:00:00 to 2020-09-01 03:59:50, no timezone given.
- No NaN values, but 160 time gaps longer than 1 hour (longest: 48 h).
- Extra index column `Unnamed: 0` to drop.
- The file is unlabeled: failure periods come from the provider's report,
  transcribed in `data/reference/failures.csv`.