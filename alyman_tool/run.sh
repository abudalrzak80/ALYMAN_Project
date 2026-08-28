#!/usr/bin/env bash
# ALYMAN Service Tool launcher for Linux/macOS
cd "$(dirname "$0")"
python3 -m pip install -r requirements.txt
python3 main.py
