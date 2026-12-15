# Cumulative Energy

## Description

Integrates the squared calibrated time signal using trapezoids. E[0] = 0; E[n] = E[n−1] + Δt (x[n−1]² + x[n]²)/2. Output has the same sample count, is nondecreasing and has units (U)²·s. Noise and DC contribute; this is not necessarily energy in joules.

## Inputs and outputs

Inputs: 1. Outputs: 1. Connect the required signals and execute the diagram sources.

## Configuration

No parameters. Input and output are temporal Signal1D.

## Example

Compare Sine wave generator → Cumulative Energy → Signal viewer with Pulse generator → Cumulative Energy → Signal viewer. The first curve grows approximately linearly; the second tends to show plateaus.
