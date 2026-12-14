# Waitsowi — Release checklist

Use this checklist for every binary release. Run commands in Bash from the repository root. Keep the same shell session for variables. Python 3.11+ is required by the versioning tools. Never move or reuse a published tag.

## 1. Prepare sources

- [ ] Review changes, tests, README, citation metadata and third-party license obligations.
- [ ] Prepare the desired stable version using `scripts/nova_versao.py` (omit this step if already prepared).

```bash
read -r -p 'New version (X.Y.Z): ' NEXT_VERSION
uv run --locked python scripts/nova_versao.py "$NEXT_VERSION" --dry-run
```

Review the preview. Commit or otherwise preserve pending changes before applying the version; only then run:

```bash
uv run --locked python scripts/nova_versao.py "$NEXT_VERSION"
```

- [ ] Complete changelog with actual changes and validation results; remove TODO placeholders.
- [ ] Run source audit and review all warnings.

```bash
uv sync --locked
uv run --locked python scripts/verifica_versao.py
git diff --check
```

- [ ] Review and commit all intended changes; merge through a pull request if main is protected. Push main.

## 2. Derive release identifiers

```bash
git switch main
git pull --ff-only origin main
VERSION="$(uv run --locked python -c 'from waitsowi.version import __version__; print(__version__)')"
TAG="v${VERSION}"
LINUX_ASSET="Waitsowi-${VERSION}-x86_64.AppImage"
WINDOWS_ASSET="Waitsowi-${VERSION}-windows-x86_64-setup.exe"
COMMIT="$(git rev-parse HEAD)"
printf 'Version: %s\nTag: %s\nCommit: %s\n' "$VERSION" "$TAG" "$COMMIT"
```

Stop if any command fails. Recompute identifiers if HEAD changes.

## 3. Validate experimental builds

```bash
gh workflow run ci.yml --ref main
gh workflow run build.yml --ref main
gh run list --workflow ci.yml --commit "$COMMIT"
gh run list --workflow build.yml --commit "$COMMIT"
```

- [ ] Both Linux and Windows CI jobs passed for this exact commit.
- [ ] Both experimental builds passed for this exact commit.
- [ ] Download artifacts from the successful build run ID (not an unrelated latest run).

```bash
read -r -p 'Successful build run ID: ' BUILD_RUN_ID
gh run download "$BUILD_RUN_ID" -D "$(mktemp -d)"
```

- [ ] Test Linux AppImage on supported clean systems and Windows installer, launch, uninstall and reinstall on clean Windows.
- [ ] Verify GUI, plugin discovery, configuration, connections, execution, HDF5, diagram persistence and translations.
- [ ] Compare scientific outputs against known reference signals; record numerical tolerances and results.
- [ ] Review license notices and redistribution obligations for bundled dependencies; file presence is insufficient.
- [ ] Record remaining platform limitations (macOS not provided; Windows Authenticode not implemented by the current workflow).

## 4. Signing and publication prerequisites

- [ ] Protect main and release tags; restrict environment `release-signing` to authorized tags and require approval.
- [ ] Configure environment variables `GPG_FINGERPRINT`, `APPIMAGETOOL_SHA256` and secrets `GPG_PRIVATE_KEY`, `GPG_PASSPHRASE`. Never commit private keys or passwords.
- [ ] Validate signing tool provenance and hash; audit/pin Actions dependencies to trusted commit hashes before granting secrets.
- [ ] Independently verify the public key fingerprint in `waitsowi-release-key.asc`.
- [ ] Ensure changelog records actual validation. If any edits were needed, commit and push, recompute identifiers and repeat checks for the new commit.

## 5. Final pre-tag audit

```bash
uv run --locked python scripts/verifica_versao.py --release
```

- [ ] Audit returned zero; all warnings reviewed and manual gates above satisfied.
- [ ] HEAD still matches the tested commit and remote main; tag does not exist.

Only after all gates pass:

```bash
git tag -a "${TAG}" -m "Waitsowi ${VERSION}"
git push origin "${TAG}"
```

The release workflow builds and signs assets and creates a draft. It does not publish automatically.

```bash
gh run list --workflow release.yml --commit "$COMMIT"
```

## 6. Verify the signed draft

```bash
RELEASE_DIR="$(mktemp -d)"
gh release download "${TAG}" --dir "$RELEASE_DIR"
```

Expected assets:

- [ ] `${LINUX_ASSET}` and `${LINUX_ASSET}.asc`
- [ ] `${WINDOWS_ASSET}` and `${WINDOWS_ASSET}.asc`
- [ ] `SHA256SUMS` and `SHA256SUMS.asc`
- [ ] `waitsowi-release-key.asc`

Use a public key independently trusted from the repository and compare its fingerprint with the approved fingerprint, not merely the downloaded key. In an isolated GPG home:

```bash
TRUSTED_KEY="$(pwd)/waitsowi-release-key.asc"
(
  set -euo pipefail
  export GNUPGHOME="$(mktemp -d)"
  trap 'rm -rf "$GNUPGHOME"' EXIT
  gpg --show-keys --fingerprint "$TRUSTED_KEY"
  gpg --import "$TRUSTED_KEY"
  cd "$RELEASE_DIR"
  gpg --verify SHA256SUMS.asc SHA256SUMS
  sha256sum -c SHA256SUMS
  gpg --verify "${LINUX_ASSET}.asc" "${LINUX_ASSET}"
  gpg --verify "${WINDOWS_ASSET}.asc" "${WINDOWS_ASSET}"
  chmod +x "${LINUX_ASSET}"
  test "$(APPIMAGE_EXTRACT_AND_RUN=1 "./${LINUX_ASSET}" --version)" = "Waitsowi ${VERSION}"
  APPIMAGE_EXTRACT_AND_RUN=1 "./${LINUX_ASSET}" --release-self-test
)
```

- [ ] Confirm approved fingerprint and verify embedded AppImage signature with a trusted compatible tool.
- [ ] Retest signed artifacts; confirm Windows OpenPGP signature is not Authenticode and disclose SmartScreen limitations.
- [ ] Review draft release notes, supported platforms, source tag and all assets.

## 7. Publish and verify

Only after approval, publish via GitHub Releases or:

```bash
gh release edit "${TAG}" --draft=false --latest
```

- [ ] Confirm downloads are publicly accessible and latest link resolves to intended release.
- [ ] Preserve test and audit records. Fix defects with a new version, never by moving an existing tag.
