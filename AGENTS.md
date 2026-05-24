# AGENTS.md — ssh-restricted-dispatcher

## Purpose

Host-side CLI that a containerised agent reaches via SSH. Only whitelisted
subcommands are available; the agent discovers them via `--help`.

## Architecture

```
[Container]                  [Host]
dispatch_shim.sh ──ssh──▶ dispatcher.py (forced command in authorized_keys)
     │                         │
     │                    cyclopts App
     │                         │
     └── transparent stdin/ ───┘
         stdout/stderr/exit
```

- **`dispatch_shim.sh`** — runs inside the container. Forwards all args via
  `ssh cpbotha@host.docker.internal dispatcher "$@"`. Passes stdin/stdout/stderr
  transparently via `exec ssh`.

- **`dispatcher.py`** — PEP 723 script (`uv run --script`). On the host it's
  registered as a forced command in `~/.ssh/authorized_keys`:

  ```
  restrict,command="/usr/local/bin/dispatcher.py",from="172.17.0.0/16" ssh-ed25519 ...
  ```

  sshd ignores whatever command the client asks for, runs this script, and
  puts the client's argv into `$SSH_ORIGINAL_COMMAND`. `_resolve_tokens()`
  tokenises that and **drops the first token unconditionally** (it's always
  just noise from the client). Falls back to `sys.argv[1:]` for local testing.

- **`commands.py`** — host-side subcommands. Each is a plain function
  decorated with `@app.command()` from `app_common.app`.
  - Currently: `sendmail` (reads body from stdin, pipes to `sendmail` CLI).

- **`app_common.py`** — shared Cyclopts `App` instance (`name="dispatcher"`).

## Key patterns

- Import `app` from `app_common`, decorate with `@app.command()`.
- Docstring becomes Cyclopts help text. Parameters with type annotations
  become CLI arguments automatically.
- Write commands in `commands.py` (production). `commands_example.py` is a
  fallback loaded only when `commands.py` is missing.

## Cyclopts quirks

- `app.name` is a **tuple**, not a string. Use `app.name[0]`.

## Running locally

```
uv run python ssh_restricted_dispatcher/dispatcher.py <command> [args]
```

## Adding a new command

1. Add a function in `commands.py` decorated with `@app.command()`.
2. Use type-annotated parameters; they become CLI args.
3. `SystemExit(n)` for error exit codes; `print(..., file=sys.stderr)` for
   error messages.
4. Commands are available in the container immediately (no rebuild needed —
   the shim just sshes to the host).
