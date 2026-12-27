#!/bin/sh
cd "$(dirname "$0")/${1:-master}" && find . -type f ! -name .env ! -path '*/__pycache__/*' | sort | xargs sha256sum | sha256sum
