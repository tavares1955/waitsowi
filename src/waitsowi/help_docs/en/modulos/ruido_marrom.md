# Brown noise

## Description

Synthetic Gaussian noise source: PSD proportional to 1/f², strongly concentrated at low frequencies. The expected log-log PSD slope is -2 (power, not amplitude). Synthesis uses Gaussian samples and weights FFT-bin amplitudes by k^(-1), removing DC. The finite record is adjusted to near-zero mean and the requested RMS amplitude. Its approximate spectrum is limited to fs/N through Nyquist; it is not an unlimited physical process model.

## Inputs and outputs

Inputs: 0. Outputs: 1, temporal Signal1D, origin 0 s, identity calibration and configurable unit. Click the source to run.

## Configuration

- Sample rate (Hz): 1000.0.
- Duration (s): 10.0; N = integer part of fs × duration (minimum 3, maximum 10,000,000 samples).
- Signal unit: V (match the experimental signal, e.g. mV).
- RMS amplitude: 1.0 in signal units, nonnegative; 0 generates zeros. This is not peak amplitude.
- Random seed: -1 (new realization on every run), or integer 0 through 4294967295 (same record for identical parameters and NumPy environment).

## Example

Use it to study slow fluctuations; spectral synthesis is not an unbounded cumulative random walk. Connect the source to Signal viewer and Welch PSD; compare long records on a log-log PSD plot. To contaminate another temporal Signal1D, connect both to Adder, matching sample count, interval and unit. Run both sources. See [examples](../exemplos.md).
