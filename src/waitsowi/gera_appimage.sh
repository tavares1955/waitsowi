#!/usr/bin/env bash
# Compilação e distribuição do Waitsowi (Linux).
set -Eeuo pipefail
trap 'echo "Erro na linha $LINENO (código $?)." >&2' ERR
SRC="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd -- "$SRC/../.." && pwd)"
cd "$ROOT"
BUILD="$ROOT/.build-waitsowi"
DIST="$ROOT/dist"
APPDIR="$BUILD/Waitsowi.AppDir"
JOBS="${JOBS:-4}"
ARCH="$(uname -m)"
MODULE_DIR="${MODULE_DIR:-}"
fail() { echo "Erro: $*" >&2; exit 1; }
[[ -f "$SRC/main.py" && -f "$ROOT/pyproject.toml" && "$SRC" == "$ROOT/src/waitsowi" ]] || fail 'Estrutura esperada: pyproject.toml na raiz e script em src/waitsowi.'
case "$ARCH" in x86_64|aarch64) ;; *) fail "Arquitetura não suportada pelo script: $ARCH";; esac
for cmd in uv gcc patchelf curl; do
    command -v "$cmd" >/dev/null || fail "Comando ausente: $cmd"
done
mkdir -p "$BUILD" "$DIST"
# Detecta os nomes usuais do diretório de módulos; permite override.
if [[ -z "$MODULE_DIR" ]]; then
    for d in plugins modules modulos processing_modules modulos_processamento; do
        if [[ -d "$SRC/$d" ]]; then MODULE_DIR="$d"; break; fi
    done
fi
[[ -n "$MODULE_DIR" && -d "$SRC/$MODULE_DIR" ]] || fail 'Diretório de módulos não encontrado. Use MODULE_DIR=nome ./gera_appimage.sh'
[[ "$MODULE_DIR" != /* && "$MODULE_DIR" != *..* ]] || fail 'MODULE_DIR deve ser relativo a src/waitsowi.'

echo '[1/4] Sincronizando dependências...'
uv sync --locked --project "$ROOT"
# Dependências de compilação não alteram o pyproject.toml.
RUN=(uv run --locked --project "$ROOT")
"${RUN[@]}" python -c 'import tkinter, customtkinter, numpy, scipy, matplotlib, h5py, wfdb; print("Dependências OK; Tk", tkinter.TkVersion)'
VERSION="$(cd "$SRC"; "${RUN[@]}" python -c 'from version import __version__; print(__version__)')"
[[ "$VERSION" =~ ^[a-zA-Z0-9._+-]+$ ]] || fail 'Versão inválida.'

# A cópia física dos módulos é necessária para descoberta via glob/listdir.
# A inclusão também como código permite ao Nuitka analisar seus imports.
# Copia apenas arquivos de código e recursos, sem caches Python.
RAW="$BUILD/raw-modules"
rm -rf -- "$RAW"
mkdir -p "$RAW"
cp -a -- "$SRC/$MODULE_DIR/." "$RAW/"
find "$RAW" -type d -name __pycache__ -prune -exec rm -rf {} +
find "$RAW" -type f -name '*.pyc' -delete
OPTS=(--mode=onefile --enable-plugin=tk-inter
      --include-package-data=customtkinter
      --include-package-data=matplotlib
      "--include-plugin-directory=$SRC/$MODULE_DIR"
      "--include-raw-dir=$RAW=$MODULE_DIR"
      --include-module=matplotlib.backends.backend_tkagg
      --include-package=h5py
      --include-package=wfdb
      "--product-name=Waitsowi" "--product-version=$VERSION"
      --assume-yes-for-downloads "--jobs=$JOBS"
      "--output-dir=$BUILD" --output-filename=waitsowi.bin
      "--report=$BUILD/nuitka-report.xml")
for d in assets resources imagens icons locales translations examples; do
    [[ ! -d "$SRC/$d" ]] || OPTS+=("--include-data-dir=$SRC/$d=$d")
done
# A ajuda contextual é obrigatória na distribuição.
for lang in pt en; do
    [[ -f "$SRC/help_docs/$lang/index.md" ]] || fail "Ajuda ausente: $lang/index.md"
done
OPTS+=("--include-data-dir=$SRC/help_docs=help_docs")
for f in "$SRC"/*.png "$SRC"/*.ico "$SRC"/*.svg "$SRC"/*.json "$SRC"/*.mo; do
    [[ ! -f "$f" ]] || OPTS+=("--include-data-files=$f=${f##*/}")
done

echo '[2/4] Compilando com Nuitka...'
rm -f -- "$BUILD/waitsowi.bin"
(cd "$SRC"; "${RUN[@]}" python -m nuitka "${OPTS[@]}" "$SRC/main.py")
[[ -x "$BUILD/waitsowi.bin" ]] || fail 'Executável não gerado.'
"$BUILD/waitsowi.bin" --release-self-test
install -m 755 "$BUILD/waitsowi.bin" "$DIST/waitsowi.bin"

echo '[3/4] Preparando AppDir...'
rm -rf -- "$APPDIR"
mkdir -p "$APPDIR/usr/bin"
install -m 755 "$DIST/waitsowi.bin" "$APPDIR/usr/bin/waitsowi"
cat > "$APPDIR/AppRun" <<'APP'
#!/bin/sh
HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
exec "$HERE/usr/bin/waitsowi" "$@"
APP
chmod +x "$APPDIR/AppRun"
cat > "$APPDIR/waitsowi.desktop" <<DESKTOP
[Desktop Entry]
Type=Application
Name=Waitsowi $VERSION
X-AppImage-Version=$VERSION
Comment=Digital signal processing editor
Exec=waitsowi
Icon=waitsowi
Terminal=false
Categories=Education;Science;
DESKTOP
if [[ -f "$SRC/waitsowi.png" ]]; then
    cp "$SRC/waitsowi.png" "$APPDIR/waitsowi.png"
else
    # Ícone provisório, gerado localmente sem dependências adicionais.
    cat > "$APPDIR/waitsowi.svg" <<'SVG'
<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256"><rect width="256" height="256" rx="40" fill="#14263b"/><path d="M20 128 H55 L80 56 L112 200 L144 56 L176 200 L201 128 H236" fill="none" stroke="#50d9eb" stroke-width="12" stroke-linejoin="round" stroke-linecap="round"/></svg>
SVG
fi

for f in LICENSE THIRD_PARTY_LICENSES.txt; do
    [[ ! -f "$ROOT/$f" ]] || cp "$ROOT/$f" "$APPDIR/"
done
echo '[4/4] Gerando AppImage...'
TOOL="${APPIMAGETOOL:-$BUILD/appimagetool-$ARCH.AppImage}"
if [[ ! -x "$TOOL" ]]; then
    [[ -z "${APPIMAGETOOL:-}" ]] || fail 'APPIMAGETOOL não é executável.'
    curl --fail --location --retry 3 --output "$TOOL.tmp" "https://github.com/AppImage/appimagetool/releases/download/continuous/appimagetool-$ARCH.AppImage"
    chmod +x "$TOOL.tmp"
    mv "$TOOL.tmp" "$TOOL"
fi
OUTPUT="$DIST/Waitsowi-$VERSION-$ARCH.AppImage"
TEMP_OUTPUT="$DIST/.Waitsowi-$VERSION-$ARCH.tmp.AppImage"
rm -f -- "$TEMP_OUTPUT"
SIGN_ARGS=()
if [[ -n "${GPG_FINGERPRINT:-}" ]]; then
    SIGN_ARGS=(--sign --sign-key "$GPG_FINGERPRINT")
fi
ARCH="$ARCH" APPIMAGE_EXTRACT_AND_RUN=1 "$TOOL" "${SIGN_ARGS[@]}" "$APPDIR" "$TEMP_OUTPUT"
chmod +x "$TEMP_OUTPUT"
[[ "$(APPIMAGE_EXTRACT_AND_RUN=1 "$TEMP_OUTPUT" --version)" == "Waitsowi $VERSION" ]] || fail 'Versão do AppImage não confere.'
mv -f -- "$TEMP_OUTPUT" "$OUTPUT"
sha256sum "$DIST/waitsowi.bin" "$OUTPUT" > "$DIST/SHA256SUMS"
printf '\nArquivos gerados:\n'
ls -lh "$DIST/waitsowi.bin" "$OUTPUT"
printf '\nTeste em uma máquina limpa antes de distribuir.\n'
