"""Stage 4: train YOLO on the training tiles; the val set is used to score each epoch.

All settings are in config.TRAIN_SETTINGS. Results go to runs/<name>/.
"""

import time

import torch
from ultralytics import YOLO

from pid_kks import config


def train(name: str, epochs: int | None = None, batch: int | None = None) -> None:
    settings = dict(config.TRAIN_SETTINGS)
    if epochs is not None:
        settings["epochs"] = epochs
    if batch is not None:
        settings["batch"] = batch
    # NVIDIA GPU in the cloud (device 0), otherwise the Mac GPU
    settings["device"] = 0 if torch.cuda.is_available() else "mps"
    config.MODELS_DIR.mkdir(exist_ok=True)
    model = YOLO(config.MODELS_DIR / settings.pop("model"))  # downloaded on first use

    start = time.time()
    model.train(data=config.DATA_YAML, project=config.RUNS_DIR, name=name, exist_ok=True, **settings)
    minutes = (time.time() - start) / 60
    print(f"\ntraining finished in {minutes:.1f} min (max {settings['epochs']} epochs) -> {config.RUNS_DIR / name}")
