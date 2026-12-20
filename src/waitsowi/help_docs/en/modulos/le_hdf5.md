# Read HDF5

## Description

Reads an HDF5 file compatible with the Waitsowi format.

## Inputs and outputs

Inputs: 0. Outputs: 1. Start execution by clicking the source block.

## Configuration

Double-click to open configuration. Check parameters and units before running.

Initial values (adjust for the experiment):

- file: (empty)

Signal2D: the uncompressed complex128 matrix limit is 2 GiB. Reading estimates required additional RAM before loading coefficients and reports allocation failures. Files larger than the previous 512 MiB matrix cap may not open in earlier Waitsowi versions.

## Example

Use this module as a source and connect a viewer.

Older native files (schema 1) may omit cutoff frequencies and amplifier gain. Missing values are read as NaN (unknown), without modifying the original file. A missing axis origin defaults to zero and a missing axis unit is inferred from the domain.
