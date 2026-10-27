"""Download the pretrained models once and record their identity (repo, revision, SHA-256).

Revisions are pinned to the ones used in TV1, so a later run fetches exactly the same weights."""
from huggingface_hub import hf_hub_download, snapshot_download

from common import MODELS, save_result, sha256

RFDETR_REPO, RFDETR_REV = "dimtri009/rfdetr-pid-detector", "bc41b7c6c2dfe8b05e91842b53a45c4af6e419c6"
OWL_REPO, OWL_REV = "google/owlv2-base-patch16-ensemble", "cfd3195ba4ea9592eec887ded089f4c08eff231d"
RFDETR_SHA256 = "063a43b7fbc4066fa6a7ab0a999c0964839b3a40a02a17e33473c5f6502d4df6"

records = {}

rfdetr_path = hf_hub_download(RFDETR_REPO, "checkpoint_best_total.pth", revision=RFDETR_REV,
                              local_dir=MODELS / "rfdetr-pid-detector")
digest = sha256(rfdetr_path)
if digest != RFDETR_SHA256:
    raise SystemExit(f"RF-DETR checkpoint hash mismatch: {digest}")
records["rfdetr_pid_detector"] = {"repo": RFDETR_REPO, "revision": RFDETR_REV,
                                  "file": "checkpoint_best_total.pth", "sha256": digest}
for extra in ["README.md", "config.json", "class_names.txt", "classes.json"]:
    try:
        hf_hub_download(RFDETR_REPO, extra, revision=RFDETR_REV, local_dir=MODELS / "rfdetr-pid-detector")
    except Exception:
        pass

snapshot_download(OWL_REPO, revision=OWL_REV, local_dir=MODELS / "owlv2-base-patch16-ensemble",
                  allow_patterns=["*.json", "*.safetensors", "*.txt"])
records["owlv2"] = {"repo": OWL_REPO, "revision": OWL_REV,
                    "files": sorted(p.name for p in (MODELS / "owlv2-base-patch16-ensemble").glob("*"))}

save_result("models.json", records)
print({k: v["revision"] for k, v in records.items()})
