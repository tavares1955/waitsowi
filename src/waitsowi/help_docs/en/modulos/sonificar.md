# Sonify

## Description

Plays a time-domain waveform as mono audio on the computer's default sound device. Direct sonification makes rhythms, oscillations, pulses and pattern changes audible without creating a permanent output file.

## Inputs and outputs

- Input: one nonempty temporal Signal1D with a time axis in seconds and finite calibrated samples.
- Output: sound; no data output port. The original signal is unchanged.
- Uses calibrated samples, removes DC, performs Fourier resampling to 44,100 Hz, peak-normalizes and converts to 16-bit mono PCM. A fade of up to 5 ms at each end reduces clicks. Constant signals produce silence.
- Resampling limits frequencies to the output Nyquist band (22,050 Hz). Its periodic-record assumption may cause edge artifacts; audio does not replace quantitative analysis.

## Configuration

- Volume (0–1): default 0.2; 0 is silence. This is a digital peak fraction, not sound pressure. Start with low system volume.
- Playback speed (×): default 1.0; from 0.01 to 1000. A factor v multiplies frequencies by v and divides nominal duration by v. Speeding up very slow signals may make them audible.
- Maximum playback duration: 600 seconds (10 minutes) after applying speed. For longer records use Select interval or increase speed. Components outside the audible range do not automatically become audible.
- Linux requires paplay (Ubuntu/Mint: sudo apt install pulseaudio-utils and a PulseAudio or compatible PipeWire session). Windows uses Windows PowerShell and the default audio system; macOS uses afplay. No new Python libraries are required.
- Audio preparation is synchronous: long records can consume more memory and temporarily make the interface unresponsive before playback. Playback is asynchronous: the editor remains available while audio plays. Stop audio interrupts playback; running Sonify again replaces the previous sound. Only one playback is active at a time.

## Example

Open exemplos/sonificar.json or connect a Sine wave generator (440 Hz, 4,000 samples/s, 2 s) to Sonify in Input and output. Click the generator to hear the tone. Set speed to 2 to hear approximately 880 Hz for 1 s. Use a viewer to compare physical amplitudes: independent peak normalization means absolute amplitudes are not preserved between recordings.
