#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.14"
# dependencies = [
#     "cyclopts>=4.13.0",
# ]
# ///
"""SSH-dispatched host tools for the containerised coding agent.

Architecture
------------
The agent runs inside Docker. A shim in the container does:

    ssh host-tools dispatcher.py "$@"

The host's ~/.ssh/authorized_keys for the agent's user looks like:

    restrict,command="/usr/local/bin/dispatcher.py",from="172.17.0.0/16" \\
        ssh-ed25519 AAAA... agent@container

sshd ignores whatever command the client requested and runs this script with
$SSH_ORIGINAL_COMMAND set to the client's original argv joined. We tokenise
that, drop the leading script name, and hand the rest to cyclopts. --help,
subcommand discovery, and argument validation all flow through naturally so
the agent can self-discover what's available.

If uv isn't in sshd's default PATH, swap the authorized_keys command= for an
absolute invocation:

    command="/usr/local/bin/uv run --script /usr/local/bin/dispatcher.py"

Audit log location is overridable via $DISPATCHER_AUDIT_LOG.
"""

import os
import shlex
import sys
from datetime import datetime, timezone
from pathlib import Path
from importlib.util import find_spec

from ssh_restricted_dispatcher.app_common import app

# ---- subcommands ---------------------------------------------------------
try:
    import ssh_restricted_dispatcher.commands  # type: ignore
except ImportError:
    import ssh_restricted_dispatcher.commands_example  # noqa: F401

    # warn that we only have the example commands!
    cpy_path = Path(__file__).parent / "commands.py"
    app.help = f"WARNING: ssh restricted host tool config ({cpy_path}) is missing, falling back to examples."

AUDIT_LOG = Path(os.environ.get("DISPATCHER_AUDIT_LOG", Path("~/.local/logs/agent-dispatch.log").expanduser()))


# ---- ssh-aware entrypoint -----------------------------------------------


def _resolve_tokens() -> list[str]:
    """Return the argv list to feed cyclopts.

    Under sshd with a forced `command=`, the client's original command line is
    placed in $SSH_ORIGINAL_COMMAND. We tokenise it and drop the leading
    script name if the client invoked us as `ssh host dispatcher.py ...`,
    so that `--help`, subcommands, and their arguments flow through cleanly.

    Falls back to sys.argv[1:] for local testing.
    """
    orig = os.environ.get("SSH_ORIGINAL_COMMAND")
    if orig is None:
        return sys.argv[1:]
    tokens = shlex.split(orig)
    if tokens and Path(tokens[0]).name == Path(__file__).name:
        tokens = tokens[1:]
    return tokens


def _audit(tokens: list[str]) -> None:
    """Best-effort audit log; never fatal."""
    try:
        AUDIT_LOG.parent.mkdir(parents=True, exist_ok=True)
        with AUDIT_LOG.open("a") as f:
            ts = datetime.now(timezone.utc).isoformat(timespec="seconds")
            who = os.environ.get("SSH_CONNECTION", "local")
            f.write(f"{ts}\t{who}\t{shlex.join(tokens)}\n")
    except OSError:
        pass


def main() -> None:
    """Entry point for console_scripts and uvx."""
    tokens = _resolve_tokens()
    _audit(tokens)
    app(tokens)


if __name__ == "__main__":
    main()
