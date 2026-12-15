# Gain

## Description

Multiplies the calibrated signal by a constant: y = k × x. Preserves the axis, unit and metadata; output calibration is identity.

## Inputs and outputs

Inputs: 1. Outputs: 1. Connect the required signals and execute the diagram sources.

## Configuration

Double-click to open configuration. Check parameters and units before running.

Initial values (adjust for the experiment):

- gain: 2.0

## Example

Use a known recording or synthetic signal and check the result in the viewer.

Gain may be negative (reverses polarity), zero (zeros the signal), or positive. For example, raw samples [1, 2, 3], slope 2, offset 3 and gain 2.5 produce calibrated output [12.5, 17.5, 22.5]. The acquisition amplifier gain metadata remains unchanged.
