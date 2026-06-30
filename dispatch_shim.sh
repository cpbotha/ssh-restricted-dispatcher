#!/usr/bin/env bash
# dispatch_shim.sh – inside the container, forwards commands to the host dispatcher.
#
# Usage (inside the container):
#   # list sub-commands:
#   dispatch_shim.sh --help
#   # if there's a sendmail subcommand, invoke it
#   dispatch_shim.sh sendmail user@example.com < email.txt
#
# Stdout / stderr / exit code are transparently relayed from the host.
set -euo pipefail

# Force UTF-8 locale so printf '%q' produces backslash-escaped spaces
# rather than ANSI-C $'...' quoting (which breaks with embedded spaces).
export LC_ALL=en_US.UTF-8 2>/dev/null || export LC_ALL=C.UTF-8 2>/dev/null || true

# SSH concatenates all arguments into a single string for the remote shell,
# which then re-tokenises — destroying argument boundaries for anything with
# spaces. We pre-escape each argument with printf '%q' so that the remote
# shell's word-splitting reconstructs the original argv. The dispatcher uses
# shlex.split() which understands bash-style escaping.
remote_cmd="dispatcher"
for arg in "$@"; do
  remote_cmd+=" $(printf '%q' "$arg")"
done

# replace username with you have on your host
exec ssh cpbotha@host.docker.internal "$remote_cmd"
