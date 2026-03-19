import os
import json
import re
from itertools import product
from PIL import Image
import numpy as np
import folder_paths

# --- Helpers ---
def _resolve_output_path(folder: str) -> str:
    folder = folder.strip()
    if not os.path.isabs(folder):
        folder = os.path.join(folder_paths.get_output_directory(), folder)
    os.makedirs(folder, exist_ok=True)
    return folder

def _safe_label(label: str) -> str:
    return re.sub(r'[^a-zA-Z0-9_\-]', '', label.replace(' ', '_'))

def _format_value(v) -> str:
    if isinstance(v, int): return str(v)
    return f"{v:g}"

# --- Parameter Node ---
class WedgeParameter:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "label": ("STRING", {"default": "cfg"}),
                "mode": (["range", "explicit_list"],),
                "start": ("FLOAT", {"default": 1.0, "step": 0.01}),
                "end": ("FLOAT", {"default": 10.0, "step": 0.01}),
                "increment": ("FLOAT", {"default": 1.0, "min": 0.001}),
                "explicit_list": ("STRING", {"default": "1.0, 5.0, 10.0"}),
            }
        }
    RETURN_TYPES = ("WEDGE_PARAM", "FLOAT", "INT")
    RETURN_NAMES = ("wedge_param", "current_value", "value_count")
    FUNCTION = "build"
    CATEGORY = "GNZ"

    def build(self, label, mode, start, end, increment, explicit_list):
        if mode == "range":
            values = []
            v = start
            while v <= end + 1e-9:
                values.append(round(v, 6))
                v += increment
        else:
            values = [float(p.strip()) for p in explicit_list.split(",") if p.strip()]
        return ({"label": label, "values": values, "dtype": "float"}, float(values[0]), len(values))

# --- Calculate Queue Node ---
class WedgeCounter:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "optional": {f"wedge_param_{i}": ("WEDGE_PARAM",) for i in range(1, 7)}
        }
    
    RETURN_TYPES = ("INT", "STRING")
    RETURN_NAMES = ("total_count", "display_text")
    FUNCTION = "count"
    CATEGORY = "GNZ"

    def count(self, **kwargs):
        params = [kwargs.get(f"wedge_param_{i}") for i in range(1, 7) if kwargs.get(f"wedge_param_{i}")]
        if not params: return (0, "Connect parameters.")
        
        counts = [len(p["values"]) for p in params]
        total = 1
        for c in counts: total *= c
            
        display = f"QUEUE THIS MANY: {total}\n" + " x ".join(map(str, counts))
        return (total, display)

# --- Orchestrator (with Self-Destruct) ---
class WedgeOrchestrator:
    STATE_FILE = os.path.join(os.path.dirname(__file__), ".wedge_state.json")

    @classmethod
    def IS_CHANGED(cls, **kwargs):
        import time
        return time.time()

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "output_folder": ("STRING", {"default": "wedge_output"}),
                "filename_prefix": ("STRING", {"default": "wedge"}),
                "filename_template": ("STRING", {"default": "{prefix}_{params}"}),
                "reset_on_change": ("BOOLEAN", {"default": True}),
                "self_destruct": ("BOOLEAN", {"default": True}),
            },
            "optional": {
                "manual_index": ("INT", {"default": -1, "min": -1, "max": 1000000, "step": 1}),
                **{f"wedge_param_{i}": ("WEDGE_PARAM",) for i in range(1, 7)}
            }
        }

    RETURN_TYPES = ("FLOAT","FLOAT","FLOAT","FLOAT","FLOAT","FLOAT","STRING","STRING","STRING","INT","INT","BOOLEAN")
    RETURN_NAMES = ("value_1","value_2","value_3","value_4","value_5","value_6","filename","status_msg","progress","current_index","total_combinations","is_complete")
    FUNCTION = "orchestrate"
    CATEGORY = "GNZ"
    OUTPUT_NODE = True

    def orchestrate(self, **kwargs):
        params = [kwargs.get(f"wedge_param_{i}") for i in range(1, 7) if kwargs.get(f"wedge_param_{i}")]
        if not params: raise ValueError("Connect at least one Wedge Parameter.")

        labels = [p["label"] for p in params]
        value_lists = [p["values"] for p in params]
        combinations = list(product(*value_lists))
        total = len(combinations)
        signature = json.dumps({"labels": labels, "values": value_lists})

        state = {"index": 0, "param_signature": signature}
        if os.path.exists(self.STATE_FILE):
            try:
                with open(self.STATE_FILE, "r") as f: state = json.load(f)
            except: pass

        if kwargs.get("reset_on_change") and state.get("param_signature") != signature:
            state = {"index": 0, "param_signature": signature}

        # Determine Index (Manual override or state file)
        manual_idx = kwargs.get("manual_index", -1)
        if manual_idx >= 0:
            index = manual_idx
        else:
            index = state["index"]
        
        # SELF DESTRUCT LOGIC
        if index >= total:
            if kwargs.get("self_destruct"):
                # This stops the current execution and prevents further batch items from running
                print(f"[Wedge] Sweep complete. Self-destructing batch.")
                raise InterruptedError("Wedge Sweep Finished: Stopping Queue.")
            index = total - 1 # Fallback to last combo if self-destruct is off

        current_combo = combinations[index]
        param_str = "_".join(f"{_safe_label(l)}{_format_value(v)}" for l, v in zip(labels, current_combo))
        filename = kwargs.get("filename_template").replace("{prefix}", kwargs.get("filename_prefix")).replace("{params}", param_str)
        
        # Update State
        state["index"] = index + 1
        with open(self.STATE_FILE, "w") as f: json.dump(state, f)

        padded = list(current_combo) + [0.0] * (6 - len(current_combo))
        is_finished = (index + 1) >= total
        return (*padded, filename, f"Running {index+1}/{total}", f"{index+1}/{total}", index, total, is_finished)

# --- Save Image ---
class WedgeSaveImage:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "images": ("IMAGE",),
                "output_folder": ("STRING", {"default": "wedge_output"}),
                "filename": ("STRING", {"forceInput": True}),
                "file_format": (["png", "jpg", "webp"],),
                "overwrite": ("BOOLEAN", {"default": False}),
            }
        }
    RETURN_TYPES = ("STRING",)
    FUNCTION = "save"
    CATEGORY = "GNZ"
    OUTPUT_NODE = True

    def save(self, images, output_folder, filename, file_format, overwrite=False):
        path = _resolve_output_path(output_folder)
        for i, img in enumerate(images):
            curr_fn = filename
            if len(images) > 1:
                curr_fn += f"_{i:02d}"
            
            full_path = os.path.join(path, f"{curr_fn}.{file_format}")
            
            if not overwrite:
                counter = 1
                while os.path.exists(full_path):
                    full_path = os.path.join(path, f"{curr_fn}_{counter:04d}.{file_format}")
                    counter += 1
            
            pil_img = Image.fromarray((img.cpu().numpy() * 255).astype(np.uint8))
            pil_img.save(full_path)
            
        return (filename,)

# --- Reset ---
class WedgeReset:
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"reset": ("BOOLEAN", {"default": True})}}
    RETURN_TYPES = ("STRING",)
    FUNCTION = "do_reset"
    CATEGORY = "GNZ"
    OUTPUT_NODE = True
    def do_reset(self, reset):
        if reset and os.path.exists(WedgeOrchestrator.STATE_FILE):
            os.remove(WedgeOrchestrator.STATE_FILE)
            return ("State Reset.",)
        return ("No action.",)