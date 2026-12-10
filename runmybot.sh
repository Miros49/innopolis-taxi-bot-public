#!/bin/sh
ret=$(ps aux | grep -v grep | grep 'python -m main' | wc -l)
if [ "$ret" -eq 0 ]
then {
  echo "Running Innopolis Taxi Bot"
  sleep 1
  SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
  cd "$SCRIPT_DIR" || exit 1
  PYTHONPATH="$SCRIPT_DIR/src" python -m main
  exit 1
}
else
{
  echo "EXIT. This bot is already running!"
  exit 1
}
fi
