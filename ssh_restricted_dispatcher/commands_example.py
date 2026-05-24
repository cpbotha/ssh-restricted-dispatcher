from ssh_restricted_dispatcher.app_common import app


@app.command()
def list_services(status: str | None = None) -> None:
    """List services the agent is permitted to inspect.

    Parameters
    ----------
    status
        Filter by status: 'running' or 'stopped'.

    Examples
    --------
        dispatcher.py list-services
        dispatcher.py list-services --status running
    """
    services = [
        ("api", "running"),
        ("worker", "running"),
        ("cache", "stopped"),
        ("metrics", "running"),
    ]
    if status:
        services = [(n, s) for n, s in services if s == status]
    for name, st in services:
        print(f"{name}\t{st}")


_LOG_WHITELIST = {"api", "worker", "cache", "metrics"}


@app.command()
def tail_log(name: str, lines: int = 100) -> None:
    """Return the last N lines of a named log.

    Parameters
    ----------
    name
        Log name (see list-services).
    lines
        Number of trailing lines to return.

    Examples
    --------
        dispatcher.py tail-log api
        dispatcher.py tail-log worker --lines 500
    """
    if name not in _LOG_WHITELIST:
        print(f"error: log '{name}' is not whitelisted", file=sys.stderr)
        raise SystemExit(2)

    # Real implementation would read /var/log/<name>.log or run journalctl.
    print(f"# log={name} lines={lines}")
    print("# (stub) wire to your log source")


@app.command(name="format-json")
def format_json(indent: int = 2) -> None:
    """Pretty-print JSON read from stdin.

    Parameters
    ----------
    indent
        Indent width.
    """
    import json

    data = json.load(sys.stdin)
    print(json.dumps(data, indent=indent))
