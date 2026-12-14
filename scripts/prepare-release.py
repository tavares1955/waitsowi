"""Apply the small packaging adaptations to the checked-out source once, locally."""
from pathlib import Path
p = Path('src/waitsowi/main.py')
s = p.read_text(encoding='utf-8')
marker = 'import tkinter as tk'
if '--release-self-test' not in s:
    assert marker in s
    s = s.replace(marker, '''if __name__ == "__main__" and sys.argv[1:] == ["--release-self-test"]:
    from modules import REGISTRY, ERRORS, PLUGIN_DIR
    expected = [p for p in PLUGIN_DIR.glob("*.py") if not p.name.startswith("_")]
    if not expected or ERRORS or len(REGISTRY) != len(expected):
        print(f"Plugin discovery failed: {ERRORS}", file=sys.stderr)
        raise SystemExit(1)
    raise SystemExit(0)

''' + marker, 1)
    p.write_text(s, encoding='utf-8')
p = Path('src/waitsowi/gera_appimage.sh')
s = p.read_text(encoding='utf-8')
s = s.replace('uv sync --project "$ROOT"','uv sync --locked --project "$ROOT"')
s = s.replace('uv run --project "$ROOT" --with \'nuitka>=2.8\' --with ordered-set --with zstandard --with h5py','uv run --locked --project "$ROOT"')
s = s.replace('ARCH="$ARCH" APPIMAGE_EXTRACT_AND_RUN=1 "$TOOL" "$APPDIR" "$TEMP_OUTPUT"','SIGN_ARGS=()\nif [[ -n "${GPG_FINGERPRINT:-}" ]]; then\n    SIGN_ARGS=(--sign --sign-key "$GPG_FINGERPRINT")\nfi\nARCH="$ARCH" APPIMAGE_EXTRACT_AND_RUN=1 "$TOOL" "${SIGN_ARGS[@]}" "$APPDIR" "$TEMP_OUTPUT"')
s = s.replace("echo '[4/4] Gerando AppImage...'", 'for f in LICENSE THIRD_PARTY_LICENSES.txt; do\n    [[ ! -f "$ROOT/$f" ]] || cp "$ROOT/$f" "$APPDIR/"\ndone\necho \'[4/4] Gerando AppImage...\'')
p.write_text(s, encoding='utf-8')
