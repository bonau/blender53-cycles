#!/usr/bin/env bash
set -euo pipefail

if [[ -n "${RUNPOD_ENDPOINT_ID:-}" ]]; then
    exec python3 -u /opt/blender53/rp_handler.py
fi

mkdir -p /var/run/sshd /root/.ssh
chmod 700 /root/.ssh
if [[ -n "${PUBLIC_KEY:-}" ]]; then
    echo "$PUBLIC_KEY" >> /root/.ssh/authorized_keys
    chmod 600 /root/.ssh/authorized_keys
fi
if [[ ! -f /etc/ssh/ssh_host_ed25519_key ]]; then
    ssh-keygen -A >/dev/null 2>&1 || true
fi
/usr/sbin/sshd || true

if [[ "$#" -gt 0 ]]; then
    exec "$@"
fi
exec sleep infinity
