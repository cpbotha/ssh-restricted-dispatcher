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

# replace username with you have on your host
exec ssh cpbotha@host.docker.internal dispatcher "$@"
