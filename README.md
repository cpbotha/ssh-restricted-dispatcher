# ssh-restricted-dispatcher

This solves the problem of giving your containerised agent whitelisted access to host-side functionality.

For each command you wish to expose, write a Python function in `commands.py`. Setup ssh `authorized_keys` on the host with the `restrict,command="..."` syntax and point it at this uv-installed tool. 
