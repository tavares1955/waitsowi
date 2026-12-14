# Waitsowi — Release Checklist

Use this checklist for 0.2.0 and every subsequent binary release. Keep a completed copy with the release records. A documentation-only commit does not require a new version or tag.

| Release record | Value |
| --- | --- |
| Version | 0.2.0 (initial release; update for subsequent releases) |
| Tag | v0.2.0 |
| Commit SHA | |
| Workflow run URL | |
| Release URL | |
| Maintainer / reviewer | |
| Test date / operating systems | |

## 1. Prepare the source and version

- [ ] Review changes and scientific regression tests.
- [ ] Confirm `src/waitsowi/version.py`, `pyproject.toml`, `CITATION.cff`, `CHANGELOG.md` and README version examples agree.
- [ ] Run `uv lock` if dependencies or project metadata changed; review and commit `uv.lock`.
- [ ] Run `uv sync --locked` and the commands below from the repository root.
- [ ] Confirm `LICENSE` and `THIRD_PARTY_LICENSES.txt` exist; complete the third-party notice audit for both platforms. An inventory alone is not sufficient.
- [ ] Review example data, plugin resources and redistribution rights.
- [ ] Ensure no private keys, tokens, passphrases or local build artifacts are staged.

```bash
uv sync --locked
uv run --locked python src/waitsowi/main.py --version
uv run --locked python src/waitsowi/main.py --release-self-test
git diff --check
git fetch origin
git status
```

## 2. Verify build and signing configuration

- [ ] Review `.github/workflows/release.yml`, `scripts/`, `packaging/` and the AppImage script.
- [ ] Review and pin trusted build tools and Actions; record exact runner, Python, Nuitka, appimagetool and Inno Setup versions.
- [ ] Confirm `release-signing` environment protection and permitted release tags; review workflow changes before approving access to secrets.
- [ ] Confirm `GPG_PRIVATE_KEY` and `GPG_PASSPHRASE` are environment secrets (never display their contents).
- [ ] Confirm `GPG_FINGERPRINT` and `APPIMAGETOOL_SHA256` are environment variables.
- [ ] Verify the public key independently against the expected fingerprint: `C43ABE85AFF8ECE89772D0D4D37816B31B57411C` (review any authorized key rotation).
- [ ] Verify key validity, expiry and revocation status; preserve secure backups.
- [ ] Confirm appimagetool provenance and hash; a changed hash requires review, not blind replacement.
- [ ] No SignPath credentials are required. Windows uses detached OpenPGP signatures, not Authenticode.

## 3. Test before tagging

- [ ] Push the reviewed development branch and open a pull request.
- [ ] Run the unsigned workflow (`sign: false`) if available in Actions; for a newly introduced workflow, manual dispatch may require it to exist on the default branch first. Do not expose signing secrets to unreviewed code.
- [ ] Confirm Linux and Windows builds and self-tests succeed; inspect test artifacts and compilation logs.
- [ ] Audit actual package contents and complete the third-party notices before signing.
- [ ] Merge reviewed changes into `main`; confirm the exact release commit and version.
- [ ] Check the intended tag does not already exist locally or remotely. Never move a published release tag.

```bash
git switch main
git pull --ff-only origin main
git status
git rev-parse HEAD
git ls-remote --tags origin
```

Only when ready, for the initial release (replace the version for later releases):

```bash
git tag -a v0.2.0 -m "Waitsowi 0.2.0"
git push origin v0.2.0
```

## 4. GitHub Actions and signed draft

- [ ] `linux` and `windows` jobs succeeded from the same tagged commit.
- [ ] Both artifacts report the intended version and pass `--release-self-test`.
- [ ] Review unsigned artifacts and authorize `release-signing` only for the intended trusted tag.
- [ ] `sign-release` succeeded; independently verify the embedded AppImage signature using a trusted AppImage signature validator. The detached GPG verification alone does not prove the embedded signature is valid.
- [ ] Verify detached OpenPGP signatures for both executables and `SHA256SUMS` using the independently verified public key.
- [ ] Confirm SHA-256 hashes were calculated after packaging/signing; verify all files.
- [ ] `draft` succeeded; the release remains unpublished while acceptance tests are pending.

Expected assets (replace 0.2.0 in future releases):

- [ ] `Waitsowi-0.2.0-x86_64.AppImage`
- [ ] `Waitsowi-0.2.0-x86_64.AppImage.asc`
- [ ] `Waitsowi-0.2.0-windows-x86_64-setup.exe`
- [ ] `Waitsowi-0.2.0-windows-x86_64-setup.exe.asc`
- [ ] `waitsowi-release-key.asc`
- [ ] `SHA256SUMS` and `SHA256SUMS.asc`
- [ ] GitHub source archives for the correct tag.
- [ ] Required third-party notices and corresponding source/offer where applicable, included in packages or accompanying distribution as required.

Verify in a clean directory after independently checking the key fingerprint:

```bash
gpg --show-keys --fingerprint waitsowi-release-key.asc
gpg --import waitsowi-release-key.asc
gpg --verify SHA256SUMS.asc SHA256SUMS
gpg --verify Waitsowi-0.2.0-x86_64.AppImage.asc Waitsowi-0.2.0-x86_64.AppImage
gpg --verify Waitsowi-0.2.0-windows-x86_64-setup.exe.asc Waitsowi-0.2.0-windows-x86_64-setup.exe
sha256sum -c SHA256SUMS
```

Check the signer fingerprint, not merely the phrase 'Good signature'.

## 5. Acceptance tests on clean systems

Test the exact signed artifacts, without a preinstalled Python environment. Record OS version and results. Use N/A only with an explanation.

| Test | Linux x86-64 | Windows x86-64 |
| --- | --- | --- |
| Start application; correct version | [ ] | [ ] |
| AppImage FUSE / extract-and-run | [ ] | N/A |
| Installer, Start menu, uninstall | N/A | [ ] |
| Upgrade without losing user data | [ ] | [ ] |
| Searchable module library and all built-in plugins | [ ] | [ ] |
| English / Brazilian Portuguese UI | [ ] | [ ] |
| Connections, configuration, execution | [ ] | [ ] |
| Sine and pulse generators, sum, interval selection | [ ] | [ ] |
| Zero mean, moving power, windowing | [ ] | [ ] |
| FFT, periodogram, Welch PSD | [ ] | [ ] |
| Wavelet transform, scalogram | [ ] | [ ] |
| Correlation / autocorrelation | [ ] | [ ] |
| Pulse interval statistics | [ ] | [ ] |
| HDF5 Signal1D and Signal2D round trip | [ ] | [ ] |
| JSON workflow save/load | [ ] | [ ] |
| Cross-platform HDF5/JSON interoperability | [ ] | [ ] |
| Numerical results match reference tolerances | [ ] | [ ] |
| License notices accessible to end users | [ ] | [ ] |

- [ ] Record unsupported systems, limitations and numerical tolerances.
- [ ] Windows README clearly states no Authenticode signature; do not ask users to disable security protections.

## 6. Publish and verify

- [ ] All mandatory checks passed, license obligations fulfilled and maintainer approval recorded.
- [ ] Review release notes and links; publish the draft manually.
- [ ] Download public artifacts again and verify signatures and hashes.
- [ ] Confirm the intended stable release is marked Latest and README links work.
- [ ] Archive build logs, dependency inventory, notices, test results, commit SHA and approval record.
- [ ] If a published executable is defective, document the problem and issue a new version; do not silently replace published binaries.

Final approval: ____________________  Date: ____________________
