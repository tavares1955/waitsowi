# Theoretical background

## Sampling

Δt = 1/fs. Frequencies above fs/2 may cause aliasing; use analog filtering before acquisition.

## Energy and spectrum

Energy integrates x² over time; PSD distributes power over frequency. An amplitude FFT is not PSD.

## Wavelets

Locate components in time and scale; time and frequency resolution trade off.

## Synthetic noise

For colored sources, PSD is proportional to frequency raised to an exponent: white (0), pink (-1), brown (-2), blue (+1), violet (+2). The exponent describes power per frequency unit, not amplitude. Realizations are finite and band-limited with configurable RMS. Impulse noise models sparse spikes and baseline drift models slow trends. See Noise in the [manual](index.md).
