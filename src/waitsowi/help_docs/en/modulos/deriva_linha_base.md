# Baseline drift

## Description

Simulates slow baseline variation (baseline wander) as a low-frequency sinusoid plus a linear trend: d(t) = A × sin(2πft) + b × t. It is a deterministic additive disturbance, a simplified model of movement, respiration or instrumental drift; it does not model every physiological or physical source of baseline drift.

## Inputs and outputs

Inputs: 0. Outputs: 1, temporal Signal1D with origin 0 s and identity calibration. Identical settings always produce the same signal, without a seed.

## Configuration

- Sample rate (Hz): 1000.0; duration (s): 10.0; N = integer part of fs × duration (1 to 10,000,000).
- Signal unit: V.
- Drift peak amplitude (A): 0.5, nonnegative, in signal units.
- Drift frequency (f): 0.2 Hz, positive and below fs/2. Choose a low frequency relative to the useful signal.
- Linear drift rate (b): 0.0 in signal units per second; can be positive or negative.
- For purely linear drift set A = 0; for purely sinusoidal drift set b = 0.

## Example

Connect to Signal viewer; add to a sinusoid or experimental temporal signal (same sample count, interval and unit). Examine the effect of a high-pass filter and possible loss of low-frequency information.
