# Read WFDB

## Description
Import a time series from a local WFDB record, such as datasets published by PhysioNet, using the official wfdb (Waveform Database) library. Select the .hea header and keep the referenced sample files (usually .dat) in the record directory or its subdirectories.

## Inputs and outputs
- Inputs: none (source module).
- Output: one time-domain Signal1D containing physical values in the channel unit (e.g. mV), without applying calibration twice.
- One block per channel; use two blocks with the same file to compare two leads.

## Configuration
- WFDB header (.hea): select the header using Browse or enter the record path without the .hea extension.
- channel: zero-based index; 0 is the first channel described in the header, 1 the second.
- First frame (0-based): first included frame; default 0.
- End frame (exclusive; 0 = end): first excluded frame; 0 reads to the end. Use shorter ranges for large records.

Ordinary records have one sample per channel per frame. If there are multiple samples per frame, all are preserved; the effective sample rate is the frame rate times that channel's samples per frame. The time axis begins at the range's position relative to the record start. WFDB converts digital values using ADC gain and baseline (p = (d − baseline)/gain). If gain or units are omitted, WFDB conventions apply (200 ADC units per physical unit and mV); these defaults do not establish experimental calibration. Unknown acquisition filter cutoffs and amplifier gain are NaN. An absent acquisition date uses the sentinel 0001-01-01, not the import date.

This version handles local single-segment records, including multiplexed signals and binary formats supported by WFDB. Annotation files (.atr, .qrs, etc.), multi-segment records and online downloads are not supported. Ranges containing missing or non-finite samples are rejected without silent imputation or removal.

## Example
For a 360 Hz ECG, select 100.hea and keep 100.dat in the same folder. Set channel 0, first frame 0, end frame 3600. Connect Read WFDB to Signal viewer, then click the Read WFDB block body to display ten seconds (3600 samples). To convert the channel to the native format, also connect Save HDF5 and configure a separate .h5 destination.

See [PhysioNet](https://physionet.org/) for datasets and [WFDB documentation](https://wfdb.readthedocs.io/en/v4.1.2/wfdb.html) for the format and API.
