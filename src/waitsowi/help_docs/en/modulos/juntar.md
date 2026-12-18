# Join

## Description

Concatenates two one-dimensional signals (Signal1D), placing all samples from input 1 before all samples from input 2. Unlike Adder, it does not add sample values or require equal lengths. Inputs of N1 and N2 samples produce N1 + N2 samples.

## Inputs and outputs

- Input 1 (upper blue port): first segment; defines the output axis origin and spacing.
- Input 2 (lower blue port): second segment; its first sample is placed at origin + N1 × spacing. Its previous origin is ignored.
- Output: a new Signal1D containing the calibrated physical values of both segments without modifying the inputs. Output calibration is identity (slope 1, offset 0); other metadata is inherited from input 1.

Both signals must be nonempty and have matching domains, physical units, axis units and sample spacing (relative tolerance 10⁻⁹). Existing NaN samples are preserved. No interpolation, resampling, unit conversion, smoothing, clock alignment, gap filling or overlap removal is performed. The module simply creates a new uniform axis. Discontinuities at the join may affect spectral analysis, for example. Metadata from the second acquisition is not included; retain the source records for scientific traceability.

## Configuration

No configurable parameters. Find Join in the Preprocessing group or search for Join, Juntar or concatenate. Execute both sources in either order; port order defines the resulting sequence.

## Example

If input 1 supplies [1, 2, 3] and input 2 supplies [4, 5], both with identity calibration and 1 ms spacing, the result is [1, 2, 3, 4, 5]. With an origin of zero, the axis is [0, 1, 2, 3, 4] ms and the nominal duration is 5 ms.

Open exemplos/juntar.json to join a 1 s sine wave and a 0.5 s square wave and display the result. Click each generator once. The output contains 1500 samples at 1000 Hz, with the sine wave followed by the square wave.
