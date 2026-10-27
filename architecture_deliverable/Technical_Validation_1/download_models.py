"""Download the pretrained models once and record their identity (repo, revision, SHA-256)."""
from huggingface_hub import hf_hub_download, snapshot_download

from common import MODELS, save_result, sha256

records = {}

rfdetr_path = hf_hub_download("dimtri009/rfdetr-pid-detector", "checkpoint_best_total.pth",
                              local_dir=MODELS / "rfdetr-pid-detector")
records["rfdetr_pid_detector"] = {"repo": "dimtri009/rfdetr-pid-detector",
                                  "file": "checkpoint_best_total.pth",
                                  "sha256": sha256(rfdetr_path)}
for extra in ["README.md", "config.json", "class_names.txt", "classes.json"]:
    try:
        hf_hub_download("dimtri009/rfdetr-pid-detector", extra, local_dir=MODELS / "rfdetr-pid-detector")
    except Exception:
        pass

owl_dir = snapshot_download("google/owlv2-base-patch16-ensemble",
                            local_dir=MODELS / "owlv2-base-patch16-ensemble",
                            allow_patterns=["*.json", "*.safetensors", "*.txt"])
records["owlv2"] = {"repo": "google/owlv2-base-patch16-ensemble",
                    "files": sorted(p.name for p in (MODELS / "owlv2-base-patch16-ensemble").glob("*"))}

from huggingface_hub import HfApi
api = HfApi()
for key, repo in [("rfdetr_pid_detector", "dimtri009/rfdetr-pid-detector"),
                  ("owlv2", "google/owlv2-base-patch16-ensemble")]:
    records[key]["revision"] = api.model_info(repo).sha

save_result("models.json", records)
print({k: v.get("revision") for k, v in records.items()})
