#!/bin/bash
set -euo pipefail
umask 077
cd "$(dirname "$0")"
blood --version | grep -F 'blood 0.0.26 ' >/dev/null
T=$(mktemp -d)
trap 'rm -rf "$T"' EXIT
export T B="$T/source" BLOOD_DB="$T/db" CLANG_MODULE_CACHE_PATH="$T/clang"
if ! command -v wasm-ld >/dev/null && [[ -z "${BLOOD_WASM_LD:-}" ]]; then
    BLOOD_WASM_LD="$(rustc --print sysroot)/lib/rustlib/$(rustc -vV | awk '/^host:/ {print $2}')/bin/gcc-ld/wasm-ld"
    test -x "$BLOOD_WASM_LD"
    export BLOOD_WASM_LD
fi
mkdir -p "$B/app"
curl -fsSL --max-time 90 https://codeload.github.com/anomalyco/blood/tar.gz/5e39bf1df33b6f948a10ad29dc8060682bf0233d | tar -xz --strip-components=1 -C "$B" blood-5e39bf1df33b6f948a10ad29dc8060682bf0233d/{pkg,LICENSE}
cp package.blood ledger.blood "$B/app/"
cp workspace.blood "$B/"
(
    cd "$B"
    blood test app/
    blood check app/
    blood lint app/
    blood build ledger_web.frame --emit cdylib --target wasm32-unknown-unknown --opt s -o "$T/ui.wasm"
)
cp app.js "$T/"
cp "$B"/pkg/ui/web/js/{render,abi}.js "$T/"
(cd "$T" && bun build app.js --target browser --format iife --outfile web.js)
python3 -B package.py "$T"
