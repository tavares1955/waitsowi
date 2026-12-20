# Processing examples

## Pulse energy

Pulse generator → Cumulative Energy → Signal viewer. Compare with a sine wave of equal duration and amplitude. Use Zero mean before energy only if DC removal is intended.

## Frequency

Sine wave generator → FFT → Signal viewer. Compare with Welch PSD using another viewer.

## Time-frequency

Read HDF5 → Wavelet CWT → Scalogram viewer. Check frequency range and resolution.

## Import ECG from PhysioNet

Read WFDB → Signal viewer. Select the .hea header, keep the sample files in the same directory and select a channel. To convert the signal, use Read WFDB → Save HDF5. See the [module help](modulos/le_wfdb.md) to select a range.

## Time-domain event analysis

Open exemplos/analise_temporal.json. Run the 10 Hz sine source to compare the waveform, markers, windowed RMS, global statistics, event amplitudes and intervals of about 100 ms. For WFDB signals, replace the source and carefully tune the detector; this is not a clinically validated QRS algorithm.

## Joining two signals

Open exemplos/juntar.json. Execute both sources: sine wave (port 1) and square wave (port 2). Join produces 1500 samples at 1000 Hz, with a nominal duration of 1.5 s. See the [module help](modulos/juntar.md) for compatibility requirements.

## Synthetic noise and spectral density

Open exemplos/ruido.json. Run the sinusoid and Pink noise (RMS 0.3 V, seed 42). Adder sends the contaminated signal to a Signal viewer and to Welch PSD followed by another viewer. Try different noise types while keeping 1000 Hz, 10 s and V. To compare noise colors alone, connect each source directly to Welch PSD and increase record duration. Use the same seed to repeat the experiment; -1 generates a new realization.

## Signal sonification

Open exemplos/sonificar.json and execute the 440 Hz source. Set speed to 2 to hear 880 Hz; use Stop audio to interrupt playback. See the [module help](modulos/sonificar.md).

## Signal1D Editor

Open exemplos/editor_signal1d.json, click the generator and edit identification or physical unit. Update sends the signal to the viewer; cancel keeps original metadata.
