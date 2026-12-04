#!/usr/bin/env bash
set -e

if [ "$1" = "asm" ]; then
    shift
    PYTHONPATH=src python3 -m assembler "$@"
elif [ "$1" = "vm" ]; then
    shift
    PYTHONPATH=src python3 -m interpreter "$@"
else
    PYTHONPATH=src python3 -m assembler "$@"
fi
