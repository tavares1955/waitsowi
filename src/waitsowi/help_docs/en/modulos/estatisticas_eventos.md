# Event statistics

## Description

Counts events, computes rate = count/nominal record duration (N·Δt in seconds), and summarizes signed calibrated values at marked instants: mean, median, population standard deviation, minimum, maximum and IQR. Does not estimate event width, onset/offset or individual peak-to-peak amplitude.

## Inputs and outputs

Two inputs: port 1 (upper) original signal; port 2 (lower) 0/1 mask from Event detection, unit 1. Axes must match. No output; displays a table. Without events, amplitudes are unavailable.

## Configuration

No parameters. Tune Event detection to the phenomenon and verify markers before interpreting.

## Example

Connect Sine wave generator to port 1 and also to Event detection; connect the detector output to port 2. Run the generator.

