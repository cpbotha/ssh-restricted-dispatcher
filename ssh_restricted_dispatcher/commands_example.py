import base64
import subprocess
import sys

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


def _encode_subject(subject: str) -> str:
    """RFC 2047 encode the subject if it contains non-ASCII characters.

    Email headers are 7-bit ASCII per RFC 2822.  Non-ASCII bytes must be
    wrapped in ``=?charset?encoding?encoded_text?=``.  We use UTF-8 + Base64.
    """
    try:
        _ = subject.encode("ascii")
        return subject
    except UnicodeEncodeError:
        encoded = base64.b64encode(subject.encode("utf-8")).decode("ascii")
        return f"=?UTF-8?B?{encoded}?="


# unlike the previous examples, this one here is being used in anger
@app.command()
def sendmail(to: str, subject: str, html: bool = False) -> None:
    """Send an email via the sendmail CLI.

    Reads the message body from stdin, prepends a ``Subject:``, ``To:``,
    and ``Bcc: pi-bcc@vxlabs.net`` header, then pipes the result to
    ``sendmail -t`` which extracts recipients from the headers.

    Parameters
    ----------
    to
        Recipient email address.
    subject
        Subject line for the email (required).  Must not be empty.
    html
        Treat the body as HTML and set ``Content-Type: text/html;
        charset=utf-8``.  Defaults to plain text.

    Examples
    --------
        dispatcher.py sendmail user@example.com "Hello" < message.txt
        echo "Body text" | dispatcher.py sendmail user@example.com "Hello"

        echo "<h1>Hi</h1><p>This is <b>bold</b>.</p>" \\
            | dispatcher.py sendmail user@example.com "Hello" --html
    """
    if not subject.strip():
        print("error: subject must not be empty", file=sys.stderr)
        raise SystemExit(2)

    extra_headers = f"To: {to}\nBcc: pi-bcc@vxlabs.net\n"
    if html:
        extra_headers += "Content-Type: text/html; charset=utf-8\n"

    encoded_subject = _encode_subject(subject)
    message = f"Subject: {encoded_subject}\n{extra_headers}\n{sys.stdin.read()}"

    try:
        result = subprocess.run(
            ["sendmail", "-t", "-f", "pi@vxlabs.net"],
            input=message,
            capture_output=True,
            text=True,
        )
    except FileNotFoundError:
        print("error: sendmail binary not found on this system", file=sys.stderr)
        raise SystemExit(2)

    if result.returncode != 0:
        print(f"error: sendmail exited with {result.returncode}", file=sys.stderr)
        if result.stderr:
            print(result.stderr, file=sys.stderr)
        raise SystemExit(result.returncode)

    # sendmail normally produces no output on success.
    if result.stdout:
        print(result.stdout)
