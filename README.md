# ssh-restricted-dispatcher

This solves the problem of giving your containerised agent whitelisted access to host-side functionality.

For each command you wish to expose, write a Python function in `commands.py`. Setup ssh `authorized_keys` on the host with the `restrict,command=ssh-restricted-dispatcher ssh-ed25519 AAA ....` after `uv tool install -e .` in this folder.

In the container, `dispatcher.sh` calls `ssh host.docker.internal anything-here "$@"`, but if you have setup the correct keys, it will call `ssh-restricted-dispatcher` which will enable the agent to auto-discover the commands and documentation that you've defined. 
