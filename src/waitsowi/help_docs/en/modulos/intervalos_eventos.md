# Inter-event interval analysis

## Description

Computes complete intervals between consecutive event markers in milliseconds: mean, minimum, maximum, sample standard deviation (N−1), CV, local variation (LV), median, IQR, skewness and excess kurtosis. LV = 3 times the mean of ((Iᵢ−Iᵢ₊₁)/(Iᵢ+Iᵢ₊₁))². Estimated frequency is 1000 divided by the mean interval in ms. Shows a histogram when at least one interval exists; incomplete edge intervals are excluded.

## Inputs and outputs

One temporal Signal1D input with 0/1 mask and unit 1; no output. A table shows counts and statistics; insufficient or undefined results are unavailable. Intervals do not form a uniform Signal1D and are not propagated.

## Configuration

No parameters. Configure the upstream detector.

## Example

Sine wave generator (10 Hz) → Event detection (positive peaks) → Inter-event interval analysis. Expected intervals approximately 100 ms.

