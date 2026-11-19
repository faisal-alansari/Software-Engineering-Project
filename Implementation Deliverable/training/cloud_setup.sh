#!/usr/bin/env bash
# Run once on a fresh cloud GPU machine (Linux + NVIDIA), inside the unpacked project folder:
#   bash cloud_setup.sh
# Installs the project, rebuilds data.yaml for this machine's path, checks the GPU,
# and runs the 1-epoch test (runs/smoke_gpu).
set -euo pipefail
command -v uv >/dev/null || curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"
uv sync
uv run python -c "import torch; print('CUDA', torch.cuda.is_available(), torch.cuda.get_device_name(0))"
uv run python -m pid_kks split          # data.yaml holds an absolute path, so rebuild it here
uv run python -m pid_kks train smoke_gpu --epochs 1 --batch 16
