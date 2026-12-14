#!/usr/bin/env bash
set -euo pipefail
export JOBS=2 MODULE_DIR=plugins
# Reuse the existing build script; keep the locked environment.
bash src/waitsowi/gera_appimage.sh
