#!/bin/bash
set -e

export PYTHONPATH="src${PYTHONPATH:+:$PYTHONPATH}"
python3.10 -m configlang "$@"
