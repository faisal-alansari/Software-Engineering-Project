"""Model loaders shared by the TV1 scripts (all loaded from the local model directory)."""
import os

os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("PYTORCH_ENABLE_MPS_FALLBACK", "1")

from common import MODELS

# Detector class ID -> name, from the model card (revision bc41b7c).
RFDETR_CLASSES = {
    0: "Not_used", 1: "Gate_Valve", 2: "Ball_Valve", 3: "Globe_valve_NO", 4: "Gate_valve_NO",
    5: "Globe_valve_NO", 6: "Butterfly_valve", 7: "Plug_valve", 8: "Check_valve",
    9: "Diaphragm_valve", 10: "Needle_valve", 11: "Half_Filled_Gate_Valve", 12: "Gate_Valve_NC",
    13: "Globle_valve_NC", 14: "Control_Valve", 15: "Rotary_Valve", 16: "Ball_valve_NC",
    17: "Paddle_blind", 18: "Spectacle_blind_Closed", 19: "Spectacle_blind_Open", 20: "Reducer",
    21: "Flange_or_Nozzle", 22: "Rupture_disk", 23: "Pipe_Insulation_or_Tracing", 24: "Flow_Arrow",
    25: "Sight_glass", 26: "Instrument_Field", 27: "Instrument_Field", 28: "Instrument_Panel",
    29: "Instrument_Aux_Panel", 30: "Box", 31: "Instrument_Panel", 32: "Box",
}

# Phase 3 Section 5.1: detector class -> project type.
PROJECT_TYPE = {
    "Gate_Valve": "manual_valve", "Ball_Valve": "manual_valve", "Globe_valve_NO": "manual_valve",
    "Gate_valve_NO": "manual_valve", "Butterfly_valve": "manual_valve", "Plug_valve": "manual_valve",
    "Diaphragm_valve": "manual_valve", "Needle_valve": "manual_valve",
    "Half_Filled_Gate_Valve": "manual_valve", "Gate_Valve_NC": "manual_valve",
    "Globle_valve_NC": "manual_valve", "Rotary_Valve": "manual_valve", "Ball_valve_NC": "manual_valve",
    "Control_Valve": "actuated_valve", "Check_valve": "check_valve",
    "Paddle_blind": "pipe_fitting", "Spectacle_blind_Closed": "pipe_fitting",
    "Spectacle_blind_Open": "pipe_fitting", "Reducer": "pipe_fitting", "Flange_or_Nozzle": "pipe_fitting",
    "Instrument_Field": "field_instrument", "Instrument_Panel": "panel_instrument",
    "Instrument_Aux_Panel": "panel_instrument", "Box": "terminal_box", "Rupture_disk": "relief_device",
    "Sight_glass": "unsupported",
}


def load_rfdetr(device: str):
    from rfdetr import RFDETRBase
    return RFDETRBase(pretrain_weights=str(MODELS / "rfdetr-pid-detector/checkpoint_best_total.pth"),
                      device=device)


def load_owlv2(device: str):
    from transformers import Owlv2ForObjectDetection, Owlv2Processor
    path = MODELS / "owlv2-base-patch16-ensemble"
    processor = Owlv2Processor.from_pretrained(path)
    model = Owlv2ForObjectDetection.from_pretrained(path).to(device).eval()
    return processor, model


def load_paddleocr():
    from paddleocr import PaddleOCR
    return PaddleOCR(
        text_detection_model_name="PP-OCRv5_server_det",
        text_recognition_model_name="PP-OCRv5_server_rec",
        use_doc_orientation_classify=False,
        use_doc_unwarping=False,
        use_textline_orientation=True,
        device="cpu",
    )


def load_ocr_engine(name: str):
    """paddle_server: PaddleOCR 3.7 (PaddlePaddle); rapid_server / rapid_mobile: RapidOCR (ONNX Runtime).
    All use PP-OCRv5 detection + recognition models."""
    from ocr import PaddleEngine, RapidEngine
    if name == "paddle_server":
        return PaddleEngine(load_paddleocr())
    from rapidocr import ModelType, OCRVersion, RapidOCR
    size = {"rapid_server": ModelType.SERVER, "rapid_mobile": ModelType.MOBILE}[name]
    return RapidEngine(RapidOCR(params={"Det.ocr_version": OCRVersion.PPOCRV5, "Det.model_type": size,
                                        "Rec.ocr_version": OCRVersion.PPOCRV5, "Rec.model_type": size}))
