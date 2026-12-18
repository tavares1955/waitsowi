# Impulse noise

## Description

Generates independent positive or negative events with equally probable signs. Each sample has an impulse of fixed magnitude A with probability p; other samples are zero. Models one-sample spikes, not bursts or variable-width pulses. Expected rate is p × fs events per second; theoretical RMS is A × √p (observed RMS varies with event count).

## Inputs and outputs

Inputs: 0. Outputs: 1, temporal Signal1D with origin 0 s and identity calibration.

## Configuration

- Sample rate (Hz): 1000.0; duration (s): 10.0; N = integer part of fs × duration (1 to 10,000,000).
- Signal unit: V; adjust for the physical quantity.
- Impulse amplitude: 5.0, nonnegative, in signal units.
- Impulse probability: 0.01 per sample (0 = no impulses; 1 = every sample is an impulse).
- Random seed: -1 for a new realization or integer 0 through 4294967295 to repeat the record.

## Example

Connect to Signal viewer to see spikes. Add to an experimental signal using Adder (matching length, sampling interval and unit) to study outlier sensitivity or median filters.
