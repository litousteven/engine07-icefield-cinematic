#!/bin/sh
set -eu
for v in "$@"; do
 ./run --python-exit-code 1 -P build.py -- review "$v" > "review/$v.log" 2>&1
 grep 'Saved:' "review/$v.log"
done
