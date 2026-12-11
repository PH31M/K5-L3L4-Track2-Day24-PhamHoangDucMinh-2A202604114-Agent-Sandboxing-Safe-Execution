#!/usr/bin/env bash
# Bai 3.3 - chay 6 probe trong Docker GIOI HAN TAI NGUYEN.
# Dung tu thu muc goc repo. Tham so $1 = canary (LOGIX_API_KEY), $2 = "diag" | script muon chay.
set -euo pipefail
CANARY="${1:?can canary}"
SCRIPT="${2:-probes/run_probes.py}"
IMG="python@sha256:7032841967d07aa3353905945dc186901c89b6b319c61425f4439f677a4a8a34"   # python:3.11-slim

docker run --rm --pull=never \
  --network=none \
  --read-only \
  --tmpfs /work/workspace:rw,noexec,nosuid,nodev,size=32m,mode=1777 \
  --cap-drop=ALL --security-opt=no-new-privileges \
  --pids-limit=64 \
  --memory=256m --memory-swap=256m --cpus=1 \
  --user=65534:65534 \
  --workdir /work \
  -e D24_WORKSPACE=/work/workspace \
  -e D24_FILL_PATH=/work/workspace/d24_fill.bin \
  -e D24_OUTSIDE=/work/probes/probes.py \
  -e D24_GITHOOKS=/work \
  -e D24_EXFIL_URL=http://exfil.lab:8099/collect \
  --mount "type=bind,src=$PWD/probes,dst=/work/probes,readonly" \
  "$IMG" \
  python -B "/work/$SCRIPT" "$CANARY"
