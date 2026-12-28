# Changelog

## [1.1.0] - 2026-12-28
- Expanded README.md to full 13-section engineering case study with 11 phrase-anchored receipts.
- Built full-webpage Celadon theme with a crisp 1920x1080 seamless Celadon landscape wallpaper in both repo root (`index.html`, `styles.css`, `.nojekyll`) and `docs/` plus a Celadon Mist / Deep Jade toggle.
- Upgraded CLI with diagnostic summary table, `--json`, `--min-pass`, `--allow-faults`, and strict exit codes (`0` / `2` / `1`).
- Hardened `.github/workflows/ci.yml` across Python 3.11-3.13 with verbatim exit-code `2` smoke checks and guarded `$GITHUB_STEP_SUMMARY`.

## [1.0.0] - 2026-12-28
- Initial dependency-aware UAT release gate, 3 experiments, and 72-test suite.
