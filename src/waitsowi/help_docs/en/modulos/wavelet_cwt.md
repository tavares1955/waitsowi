# Wavelet CWT

## Description

Computes a continuous wavelet transform at scales associated with frequencies, producing Signal2D.

## Inputs and outputs

Inputs: 1. Outputs: 1. Connect the required signals and execute the diagram sources.

## Configuration

Double-click to open configuration. Check parameters and units before running.

Initial values (adjust for the experiment):

- Minimum frequency (Hz): 10.0
- Maximum frequency (Hz; 0 = automatic): 0.0
- Number of scales: 128
- Bandwidth B: 1.5
- Center frequency C: 1.0

The complex128 coefficient matrix is limited to 2 GiB (16 bytes × samples × scales). Before computation, the module estimates required additional RAM, including temporary arrays and a safety margin. If available memory is insufficient, it reports the estimates and recommends fewer scales or a shorter record. The query is approximate; if unavailable, the hard cap and allocation-failure handling remain active. The operating system may still terminate processes in extreme cases. Computation remains synchronous.

## Example

Use a known recording or synthetic signal and check the result in the viewer.
