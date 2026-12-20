# Signal1D Editor

## Description

Displays and edits Signal1D metadata during diagram execution. Located in Preprocessing. Sample values themselves are not shown in the dialog.

## Inputs and outputs

- Input: one Signal1D (including empty signals).
- Output: Signal1D with the same raw samples, sample count and spacing.
- Read-only: sample count, spacing, sample rate, Nyquist and nominal duration; the last three quantities apply only to a time axis in seconds.
- Editable: metadata version, domain, ADC resolution, acquisition filter cutoffs, axis origin and unit, calibration slope and offset, physical unit, amplifier gain, acquisition date and location, identification, researcher and three free fields.

## Configuration

There are no persistent configuration parameters. Connect a source or processor and execute the source to open the modal dialog. Scroll to access every field.

- Update: validates and closes the dialog; sends a new Signal1D with edited metadata downstream. Invalid fields must be corrected before accepting.
- Cancel, Escape or window close: discard edits, close and pass the unchanged input downstream.
- Dates: YYYY-MM-DD or DD/MM/YYYY. Positive integers; finite numbers except nan for unknown acquisition cutoffs and gain. Cutoffs cannot be negative.
- Domain is a code (tempo, frequencia, deslocamento or a custom code). Changing it or the axis unit does not convert coordinates or sampling rate. A blank axis unit is inferred by Signal1D.
- Changing slope or offset leaves raw samples untouched, but changes calibrated values used by other modules. Metadata version does not change the HDF5 format.

## Example

Open exemplos/editor_signal1d.json and click the sine source. Change identification and confirm. To persist edits connect Save HDF5 to the editor's output and choose a new file. The source file is not rewritten, and edited metadata is not stored in the diagram JSON.
