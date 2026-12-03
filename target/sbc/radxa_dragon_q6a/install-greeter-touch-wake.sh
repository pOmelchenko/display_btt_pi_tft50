#!/bin/sh
set -eu

if [ "$#" -gt 1 ] || { [ "$#" -eq 1 ] && [ "$1" != "--verify" ]; }; then
    printf '%s\n' "Usage: sudo sh $0 [--verify]" >&2
    exit 2
fi

package_dir=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
script=/usr/local/libexec/q6a-greeter-touch-wake.py
unit=q6a-greeter-touch-wake.service
install -D -m 0644 "$package_dir/greeter-touch-wake.py" "$script"
install -m 0644 "$package_dir/$unit" "/etc/systemd/system/$unit"
systemctl daemon-reload
systemctl enable "$unit"
systemctl restart "$unit"
systemctl is-active "$unit"

if [ "$#" -eq 1 ]; then
    exec /usr/bin/python3 -B "$script" --verify
fi
