#!/bin/zsh
# обёртка: берём node от Homebrew, если он есть (Remotion нужны нативные модули)
N=$(ls /opt/homebrew/opt/node*/bin/node 2>/dev/null | head -1); [[ -z "$N" ]] && N=$(command -v node)
cd ${0:a:h}; PATH="$(dirname $N):$PATH" exec $N node_modules/@remotion/cli/remotion-cli.js "$@"
