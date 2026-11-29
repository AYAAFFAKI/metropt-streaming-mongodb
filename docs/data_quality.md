# Data quality notes: MetroPT-3

This document records what was **measured on the file** and where the
published dataset description **disagrees with the file**. It exists so that
every later design decision (cleaning, replay, alert thresholds, evaluation)
rests on observed facts rather than on the description alone.

Conventions used below:

- **Measured**: computed directly on the downloaded file.
- **Description**: stated in the dataset documentation (UCI, dataset 791).
- **Inference**: my interpretation of a discrepancy. Not confirmed by the
  dataset authors, and not to be treated as fact.

## 1. File under analysis

| Property | Value (measured) |
|---|---|
| File name | `MetroPT3(AirCompressor).csv` |
| Size | 218,300,507 bytes |
| Lines | 1,516,949 (1 header + 1,516,948 readings) |
| SHA-256 | `db30ccb4ea402e3c8bf2c99db06e288d4f2a772f6928f9dbe26a920d69793e24` |
| Columns | `timestamp` + 15 sensor columns + `Unnamed: 0` |
| First timestamp | 2020-02-01 00:00:00 |
| Last timestamp | 2020-09-01 03:59:50 |
| Sampling interval | nominal 10 s: 88.2% of steps are exactly 10 s, the rest are 8 to 13 s (jitter), plus the gaps in 3.2 |
| Timezone | none in the file (naive timestamps) |
| Ordering | sorted by timestamp |
| Duplicate timestamps | none |
| NaN values | none |
| Machines | one (no machine identifier in the file) |

## 2. Checks that passed

- Timestamps are strictly ordered and contain no duplicates.
- No NaN values in any column.
- The median step between consecutive readings is 10 seconds. Steps of 9, 11, 12 and 13 s also occur (see section 3.7), so the interval is nominal, not exact.

## 3. Inconsistencies between the description and the file

Seven inconsistencies were found (six against the description, one found by checking the file). Each one lists what the description says,
what the file shows, and how the project handles it.

### 3.1 Sampling rate and number of points

- **Description:** 1 Hz sampling, 15,169,480 data points.
- **Measured:** one reading every 10 seconds, 1,516,948 readings.
- **Observation:** the file has exactly one tenth of the documented number of
  points.
- **Evidence in the file:** the `Unnamed: 0` column runs 0, 10, 20, ...,
  15,169,470 with a constant step of 10 (1,516,947 of 1,516,947 steps).
  This matches a 1-in-10 subsample of a 1 Hz recording of about
  15,169,480 points. The subsampling is not written anywhere in the
  documentation, so it remains an inference, but a well-supported one.
- **Handling:** all timing in this project is based on the 10 s interval
  observed in the file. Claims about 1 Hz behaviour are not made.

### 3.2 "Missing values: N/A" versus time gaps

- **Description:** missing values are listed as N/A (none).
- **Measured:** no NaN cells, but **160 gaps longer than one hour** in the
  timestamp sequence. The largest gap is **48 hours**.
- **Handling:** the cleaning step keeps gaps as gaps (no interpolation, no
  filling). Time-window queries and the replay producer must tolerate missing
  periods. Gap boundaries are listed in the quality report produced by
  `src/quality` (planned).

### 3.3 Failure numbering

- **Description:** the failure table labels the first two rows `#1` and `#1`,
  then `#3` and `#4`. There is no `#2`.
- **Handling:** this project assigns its own identifiers 1 to 4 in
  chronological order (see `data/reference/failures.csv`). The mapping to the
  source labels is: ids 1 and 2 correspond to the two rows labelled `#1`,
  id 3 to `#3`, id 4 to `#4`.

### 3.4 Maintenance note that precedes its failure by a month

- **Description:** the note for the failure of 2020-05-29 23:30 to
  2020-05-30 06:00 reads literally `Maintenance on 30Apr at 12:00`.
- **Observation:** taken literally, this maintenance date is a month *before*
  the failure it is attached to. The other notes (failures 3 and 4) give a
  maintenance date shortly *after* the failure end.
- **Inference (unconfirmed):** `30Apr` is likely a typo for 30 May.
- **Handling:** the original text is preserved verbatim in
  `maintenance_note_raw` and the doubt is recorded in the `note` column of
  `failures.csv`. No corrected date is used in any computation.

### 3.5 Date range

- **Description:** the data covers February to August.
- **Measured:** the file ends on 2020-09-01 03:59:50.
- **Handling:** the measured range (2020-02-01 00:00:00 to
  2020-09-01 03:59:50) is the one used throughout the project.

### 3.6 Extra column and missing timezone

- **Measured:** the file contains an `Unnamed: 0` column that carries no
  sensor information. It holds the original row index of the 1 Hz recording
  (multiples of 10, see 3.1). Timestamps have no timezone information.
- **Handling:** `Unnamed: 0` is dropped during cleaning. Timestamps are
  treated as naive local times of unknown zone and are stored as such; no
  timezone is assumed. A `machine_id` field is added at cleaning time because
  the file has none, and this is documented as an addition, not as source
  data.

### 3.7 Timestamp jitter (found during verification, not in the description)

- **Measured:** consecutive timestamps are not exactly 10 s apart while the
  `Unnamed: 0` index always advances by exactly 10 samples. Step counts:
  10 s: 1,337,521; 9 s: 128,277; 12 s: 38,321; 13 s: 7,988; 11 s: 4,471;
  the rest are 2 steps of 8 s, 36 steps of 14 to 30 s, and longer steps
  up to the gaps of 3.2.
- **Handling:** time windows are computed from `timestamp`, never by counting
  rows. The replay producer uses the nominal 10 s step, and this
  approximation is documented. Detection delays are therefore quoted with a
  resolution of about one reading (10 s), not finer.

## 4. Documented failures

Four failures are listed in the description, all labelled *Air leak* with
*High stress* severity. Times are as given by the description.

| id | Start | End | Maintenance note (verbatim) |
|---|---|---|---|
| 1 | 2020-04-18 00:00 | 2020-04-18 23:59 | none |
| 2 | 2020-05-29 23:30 | 2020-05-30 06:00 | Maintenance on 30Apr at 12:00 |
| 3 | 2020-06-05 10:00 | 2020-06-07 14:30 | Maintenance on 8Jun at 16:00 |
| 4 | 2020-07-15 14:30 | 2020-07-15 19:00 | Maintenance on 16Jul at 00:00 |

## 5. Consequences for the project

- **Only four failure events** exist. Any metric computed per failure
  (detection delay, missed failures) is a small count and is reported as such,
  not as a percentage or a rate.
- **Detection, not prediction.** A preliminary hourly z-score check against
  normal hours showed a clear deviation *during* all four failures, but no
  consistent deviation in the 24 hours *before* them. The project therefore
  claims to **detect** failures, not to predict them.
- **Real time is simulated.** The data is a historical recording, so
  "real-time" means an accelerated replay of the file through the pipeline.
- **No performance numbers without measurement.** Throughput and latency
  figures will be reported only after being measured on the project's own
  hardware, with the hardware specification stated.

## 6. Open points

- Whether `30Apr` is a typo for 30 May (3.4).
- Dataset licence: the CC BY 4.0 licence was read from the UCI page through
  a search result and still has to be verified directly on the source page.