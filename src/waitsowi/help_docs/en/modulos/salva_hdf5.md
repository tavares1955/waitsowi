# Save HDF5

## Description

Writes the incoming signal to HDF5. Check the path and preserve original data.

## Inputs and outputs

Inputs: 1. Outputs: 0. Connect the required signals and execute the diagram sources.

## Configuration

Double-click to open configuration. Check parameters and units before running.

Initial values (adjust for the experiment):

- file: (empty)

Signal2D: the complex128 matrix is limited to 2 GiB. Writing checks additional memory and reports allocation failures; atomic saving does not replace the destination on failure.

## Example

Use a known recording or synthetic signal and check the result in the corresponding output or window.

Unknown acquisition metadata are saved as NaN. Save to a different path to preserve the original recording.
