# Welch PSD

## Description

Estimates PSD by averaging overlapping segments. Shorter segments tend to reduce resolution and improve stability.

## Inputs and outputs

Inputs: 1. Outputs: 1. Connect the required signals and execute the diagram sources.

## Configuration

Double-click to open configuration. Check parameters and units before running.

Initial values (adjust for the experiment):

- Window type: hann
- Detrending: constant
- FFT points (0 = automatic): 0
- Segment duration (s): 0.5
- Overlap (%): 50.0
- Averaging method: mean

## Example

Use a known recording or synthetic signal and check the result in the viewer.
