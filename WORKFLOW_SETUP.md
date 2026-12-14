# Waitsowi — versioning and workflow migration

Apply this overlay to the existing `distribuicao-multiplataforma` branch (tested build at 5e3a124). It does not replace the application or build scripts. Back up the current workflow and review diffs. The old release tag v0.2.0 is not modified.

## Workflows

- `ci.yml`: source checks on relevant pushes and pull requests to main or the development branch, plus manual dispatch. No Nuitka compilation, signing or publication. Checks Python syntax, version metadata, plugin self-test and any existing unittest tests. It does not implement scientific regression tests.
- `build.yml`: manual experimental builds, or reusable call by the release workflow. Uses the existing Linux/Windows packaging scripts, preinstalled Inno Setup and existing installer self-test. Artifacts are unsigned. No signing environment or write permission.
- `release.yml`: pushes of v* tags or explicit manual execution on a tag. Validates stable tag syntax, ancestry on main and presence of license documents. Calls build.yml at the same commit; then signs and creates a draft. A manual dispatch on a branch fails validation. No automatic public release.

## Apply and test

From the repository root, on the development branch, check `git status`, then extract the archive. Review `git diff` and stage the three YAML files, script and this guide. Commit and push the infrastructure before running the version updater, which requires a clean working tree. CI should run; full builds should not. New manually dispatched workflows must exist on the default branch before they can be dispatched. After review, merge to main and push, then run `gh workflow run build.yml --ref main` to verify the reusable build separately.

## Prepare a new version

Run on a clean branch with Python 3.11+ and uv available (project default 3.12):

```
uv run --locked python scripts/nova_versao.py --check
uv run --locked python scripts/nova_versao.py 0.2.1 --dry-run
uv run --locked python scripts/nova_versao.py 0.2.1
uv run --locked python scripts/nova_versao.py --check
```

The script checks local and remote tags (requires network access), rejects non-increasing stable versions, updates metadata/docs and regenerates uv.lock. It rolls back touched files if locking or validation fails. Optional `--date YYYY-MM-DD` records the release date; omit it if unknown. It does not create commits/tags. Review all changes and finalize changelog, README and license notices before tagging. Do not assume all future document layouts match the current ones: the script deliberately stops on unexpected version fields.

## Official release

Confirm CI and manual build success; finish license audit; test artifacts. Restrict `release-signing` environment to authorized version tags and require maintainer approval. Protect tags and main. Confirm GPG_FINGERPRINT, APPIMAGETOOL_SHA256, GPG_PRIVATE_KEY, GPG_PASSPHRASE. Commit version changes and merge to main if still on development branch. Verify version and lock, push main, then create and push a new tag (never move v0.2.0).

```
git tag -a v0.2.1 -m 'Waitsowi 0.2.1'
git push origin v0.2.1
```

Inspect draft assets, independently verify OpenPGP signatures and SHA256SUMS, verify embedded AppImage signature, retest signed AppImage, disclose Windows lack of Authenticode and manual GUI validation. Publish draft only after approval. Windows remains experimental until manual validation. Update the release checklist accordingly.

## Limitations

Python version updater tested on a temporary Git repository with representative metadata, real offline uv lock and local bare remote; actual scientific dependencies were not installed. YAML parsed and Bash blocks syntax checked. Windows PowerShell and GitHub runner execution, reusable workflow artifact handoff and actual OpenPGP signing remain to be tested. Signing retains the prior appimagetool continuous URL/hash policy; verify compatibility and provenance before permitting secrets. Presence of a license file does not demonstrate compliance. Actions versions inherited from the previous workflow should be pinned to audited commit hashes before granting signing credentials. No remote changes made.
