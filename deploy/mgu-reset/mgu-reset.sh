#!/bin/sh
# macOS / Linux: ./mgu-reset.sh clean -i ~/.ssh/id_rsa
exec python3 "$(dirname "$0")/mgu_reset.py" "$@"
