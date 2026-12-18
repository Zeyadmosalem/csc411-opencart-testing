#!/usr/bin/env bash
# Run PHPStan on the in-scope OpenCart modules.
# Usage: ci/run-phpstan.sh [level]   (default: OpenCart's own level 6)
# Expects OpenCart 4.1.0.4 checked out in ./sut with `composer install` done,
# and phpstan.phar in ./tools (see .github/workflows/ci.yml).
set -euo pipefail
cd "$(dirname "$0")/.."
LEVEL_ARGS=()
if [[ $# -ge 1 ]]; then LEVEL_ARGS=(--level "$1"); fi
mapfile -t FILES < ci/phpstan-files.txt
# Run from the SUT root so PHPStan finds OpenCart's Composer autoloader
# (which also loads OpenCart's own Tools\PHPStan extension).
ROOT="$(pwd)"
cd sut
php "$ROOT/tools/phpstan.phar" analyse -c "$ROOT/ci/phpstan.neon" "${LEVEL_ARGS[@]}" \
    --no-progress --memory-limit=1G "${FILES[@]}"
