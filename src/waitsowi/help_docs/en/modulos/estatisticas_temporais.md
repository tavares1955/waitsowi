# Temporal statistics

## Description

Computes descriptive measures of the entire calibrated time signal: mean, median, population variance and standard deviation (divisor N), RMS, peak-to-peak, minimum, maximum, IQR (Q3−Q1), CV = 100·SD/|mean|, bias-corrected skewness and excess kurtosis. Undefined results are unavailable. CV is not meaningful for zero or near-zero means; returns unavailable when |mean| ≤ 10 ε max|x| (float64 machine epsilon).

## Inputs and outputs

One temporal Signal1D input; no output. Displays a results table and units.

## Configuration

No parameters. Samples must be finite. Does not remove the mean automatically.

## Example

Sine wave generator → Temporal statistics. For a unit-amplitude sine with complete cycles, RMS ≈ 0.707 and variance ≈ 0.5.

