#!/usr/bin/env bash
# uso: GHIDRA=/pasta/do/ghidra JAVA_HOME=/pasta/do/jdk RLVM_INI=/pasta/com/g_*.ini ./run.sh LIB "ARGUMENTOS"
set -eu
D=$(cd "$(dirname "$0")" && pwd); P=$(mktemp -d); trap 'rm -rf "$P"' EXIT
export RLVM_INI="${RLVM_INI:-}"
timeout 540 "$GHIDRA/support/analyzeHeadless" "$P" p -import "$1" -loader ElfLoader -loader-imagebase 10000000 -noanalysis -scriptPath "$D" -postScript EmuMenu.java $2
