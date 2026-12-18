# Event detection

## Description

Detects positive, negative or absolute-magnitude peaks relative to the global median, or rising/falling crossings of an absolute threshold. Peak selection uses height and prominence relative to the maximum of the detection series. Endpoints are not peaks; crossings mark the first sample on the new side without interpolation.

## Inputs and outputs

One calibrated temporal Signal1D input and one temporal Signal1D output with 0 (no event) and 1 (event), dimensionless unit 1, same axis and unit calibration. Each marker represents a time instant, not event duration.

## Configuration

Method: Peaks (default), Rising crossing or Falling crossing. Peak polarity: positive (default), negative or absolute. Relative height 0.2 and relative prominence 0.1, both in (0,1], for peaks only. Minimum separation is 1 ms (rounded up). For crossings use the absolute threshold (default 0 in the physical signal unit); the first crossing is retained within the refractory period.

## Example

Sine wave generator → Event detection → Signal viewer. Choose positive peaks or rising zero crossings to get one marker per cycle. Inspect the original waveform in another viewer. For ECG, adjust and validate with annotated data; this is not a clinical QRS detector.

