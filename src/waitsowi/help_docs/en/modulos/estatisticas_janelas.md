# Windowed statistics

## Description

Computes one statistic per complete time window. The output is uniform: each point represents a window center; the output interval is the actual step. Incomplete trailing windows are discarded.

## Inputs and outputs

One temporal Signal1D input and one calibrated temporal Signal1D output. Variance has squared units; CV is %, skewness and kurtosis dimensionless. Other measures preserve the original unit. Undefined values are NaN and may be rejected by modules requiring finite data.

## Configuration

Window duration (default 0.1 s) and step (0.05 s) are rounded to the nearest sample; both must yield at least one sample. Smaller steps overlap; larger steps leave gaps. Choose mean, median, variance, standard deviation, RMS, peak-to-peak, minimum, maximum, IQR, CV, skewness or kurtosis from the menu. Definitions match Temporal statistics.

## Example

Read HDF5 → Windowed statistics (RMS) → Signal viewer. Also connect Save HDF5 to store the derived series.

