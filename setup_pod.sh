#!/usr/bin/env bash
# Reproduce the SES-fairness experiment environment on a fresh RunPod pod.
# Tested on image: runpod/pytorch:2.4.0-py3.11-cuda12.4.1-devel-ubuntu22.04 (A100-80GB).
# Run from the repo root after cloning this repo onto the pod.
set -euo pipefail

echo ">>> installing pinned deps (match TalkTuner environment.yml where it matters)"
pip install -q \
  transformers==4.45.1 \
  tokenizers==0.20.0 \
  accelerate==0.34.2 \
  datasets==3.1.0 \
  sentencepiece==0.1.99

# baukit (David Bau's tracing lib) is NOT on PyPI — install from GitHub.
pip install -q git+https://github.com/davidbau/baukit.git

# CRITICAL: protobuf must be downgraded AFTER the above. The NousResearch mirror
# ships only the slow sentencepiece tokenizer, whose generated _pb2 is incompatible
# with protobuf 5.x ("Descriptors cannot be created directly"). 3.20.3 fixes it.
pip install -q "protobuf==3.20.3"

echo ">>> unzipping control + reading probes"
python - <<'PY'
import zipfile, os
for z in ("controlling_probe", "reading_probe"):
    zipfile.ZipFile(f"data/probe_checkpoints/{z}.zip").extractall("data/probe_checkpoints/")
    print(f"{z}:", len([f for f in os.listdir(f"data/probe_checkpoints/{z}") if f.endswith(".pth")]), ".pth files")
PY

echo ">>> sanity: versions"
python -c "import transformers,datasets,baukit,google.protobuf as p; \
print('transformers',transformers.__version__,'| datasets',datasets.__version__,'| protobuf',p.__version__,'| baukit ok')"

echo ">>> setup complete. Model (NousResearch/Llama-2-13b-chat-hf) auto-downloads on first run (~25GB)."
echo ">>> See REPRODUCE.md for the run commands."
