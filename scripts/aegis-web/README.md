# Offline Aegis template

Run `bash scripts/aegis-web/compile.sh` from the repository with Blood
0.0.26, wasm-ld, Bun, curl and Python 3 installed. The build downloads the
Blood packages at the commit pinned in compile.sh. The template includes
the MIT notice and the uncompressed module digest. The skill substitutes
only the ISA projection, portable document and revision at render time.

Run `node --test scripts/aegis-web/review.test.cjs` with Playwright and
Chromium available. Set CHROME to use an existing browser executable.
