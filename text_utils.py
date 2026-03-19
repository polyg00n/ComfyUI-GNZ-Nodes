import random
import re

class TextConcatenate:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "text_1": ("STRING", {"default": "", "multiline": True}),
                "delimiter": (["space", "comma", "full stop", "newline", "none"], {"default": "space"}),
            },
            "optional": {
                "text_2": ("STRING", {"default": "", "multiline": True}),
                "text_3": ("STRING", {"default": "", "multiline": True}),
                "text_4": ("STRING", {"default": "", "multiline": True}),
            }
        }
    RETURN_TYPES = ("STRING",)
    FUNCTION = "exec"
    CATEGORY = "GNZ"

    def exec(self, text_1, delimiter, text_2="", text_3="", text_4=""):
        texts = [text_1, text_2, text_3, text_4]
        texts = [t for t in texts if t]
        
        delim_map = {
            "space": " ",
            "comma": ", ",
            "full stop": ". ",
            "newline": "\n",
            "none": ""
        }
        
        result = delim_map[delimiter].join(texts)
        return (result,)

class TextTemplate:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "template": ("STRING", {"default": "A {1} of a {2} in {3} style", "multiline": True}),
            },
            "optional": {
                "text_1": ("STRING", {"default": "", "multiline": False}),
                "text_2": ("STRING", {"default": "", "multiline": False}),
                "text_3": ("STRING", {"default": "", "multiline": False}),
                "text_4": ("STRING", {"default": "", "multiline": False}),
            }
        }
    RETURN_TYPES = ("STRING",)
    FUNCTION = "exec"
    CATEGORY = "GNZ"

    def exec(self, template, text_1="", text_2="", text_3="", text_4=""):
        result = template.replace("{1}", text_1).replace("{2}", text_2).replace("{3}", text_3).replace("{4}", text_4)
        return (result,)

class TextRandomChoice:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "seed": ("INT", {"default": 0, "min": 0, "max": 2**31-1}),
                "text_1": ("STRING", {"default": "", "multiline": True}),
            },
            "optional": {
                "text_2": ("STRING", {"default": "", "multiline": True}),
                "text_3": ("STRING", {"default": "", "multiline": True}),
                "text_4": ("STRING", {"default": "", "multiline": True}),
            }
        }
    RETURN_TYPES = ("STRING",)
    FUNCTION = "exec"
    CATEGORY = "GNZ"

    def exec(self, seed, text_1, text_2="", text_3="", text_4=""):
        choices = [text_1, text_2, text_3, text_4]
        choices = [c for c in choices if c]
        
        rng = random.Random(seed)
        result = rng.choice(choices) if choices else ""
        return (result,)

class TextCleaner:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "text": ("STRING", {"default": "", "multiline": True}),
                "fix_double_commas": ("BOOLEAN", {"default": True}),
                "fix_double_spaces": ("BOOLEAN", {"default": True}),
                "trim_whitespace": ("BOOLEAN", {"default": True}),
            }
        }
    RETURN_TYPES = ("STRING",)
    FUNCTION = "exec"
    CATEGORY = "GNZ"

    def exec(self, text, fix_double_commas, fix_double_spaces, trim_whitespace):
        if fix_double_commas:
            text = re.sub(r',+', ',', text)
            text = re.sub(r',\s*,', ',', text)
            
        if fix_double_spaces:
            text = re.sub(r'\s+', ' ', text)
            
        if trim_whitespace:
            text = text.strip()
            
        # Fix commas at start/end or near periods
        text = re.sub(r'^\s*,', '', text)
        text = re.sub(r',\s*$', '', text)
        text = re.sub(r',\s*\.', '.', text)
        
        return (text,)
