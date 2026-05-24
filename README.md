# ssh-restricted-dispatcher

This solves the problem of giving your containerised agent whitelisted access to host-side functionality.

For each command you wish to expose, write a Python function in `commands.py`. Setup ssh `authorized_keys` on the host with the `restrict,command=ssh-restricted-dispatcher ssh-ed25519 AAA ....` after `uv tool install -e .` in this folder.

In the container, `dispatch_shim.sh` calls `ssh host.docker.internal anything-here "$@"`, but if you have setup the correct keys, it will call `ssh-restricted-dispatcher` which will enable the agent to auto-discover the commands and documentation that you've defined.

## Step-by-step

Clone this repo, and dev-install the tool:

```shell
git clone https://github.com/cpbotha/ssh-restricted-dispatcher.git
cd ssh-restricted-dispatcher
uv tool install -e .
which ssh-restricted-dispatcher
```

Create `./ssh_restricted_dispatcher/commands.py` (next to `commands_example.py`, which you can use for examples).

Test with:

```shell
ssh-restricted-dispatcher --help
```

On this host, add something like the following to your `~/.ssh/authorized_keys`:

```ssh
# 1. check that the command path is the same on your machine
# 2. replace the pubkey with your container's
restrict,command="$HOME/.local/bin/ssh-restricted-dispatcher" ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIHDLMzkJBMVSrti6TsR/DAt0A/ehZT27qtf73TA5aSbq agent@container
```

You can now test from the container with:

```shell
ssh hostuser@host.docker.internal dispatcher --help
```

If that works, modify `dispatch_shim.sh` from this repo, mainly configuring your host username, and then tell your agent about it!

## Misc

### Setup host.docker.internal on Linux

Either invoke docker with `--add-host`:

```shell
docker run --add-host host.docker.internal:host-gateway -p 8080:8080 service:latest
```

... or add `extra_hosts` to your `docker-compose.yaml`:

```yaml
services:
  your_service:
    image: service:latest
    extra_hosts:
      - "host.docker.internal:host-gateway"
    ports:
      - "8080:8080"
```

See [this page](https://commandlinux.com/qa/host-docker-internal/).
