#!/bin/bash
cd "$(dirname "$0")"
source .venv/bin/activate
python data_collection.py
