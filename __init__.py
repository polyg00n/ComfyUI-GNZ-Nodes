from .random_word_mixer import RandomWordMixer
from .wedge_nodes import (
    WedgeParameter, 
    WedgeOrchestrator, 
    WedgeSaveImage, 
    WedgeReset, 
    WedgeCounter
)
from .text_utils import (
    TextConcatenate,
    TextTemplate,
    TextRandomChoice,
    TextCleaner
)

NODE_CLASS_MAPPINGS = {
    # Random Word Mixer
    "RandomWordMixer": RandomWordMixer,
    
    # Wedge Nodes
    "WedgeParameter": WedgeParameter,
    "WedgeOrchestrator": WedgeOrchestrator,
    "WedgeSaveImage": WedgeSaveImage,
    "WedgeReset": WedgeReset,
    "WedgeCounter": WedgeCounter,
    
    # Text Utilities
    "TextConcatenate": TextConcatenate,
    "TextTemplate": TextTemplate,
    "TextRandomChoice": TextRandomChoice,
    "TextCleaner": TextCleaner,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "RandomWordMixer": "Random Word Mixer (Seeded)",
    
    "WedgeParameter": "Wedge Parameter",
    "WedgeOrchestrator": "Wedge Orchestrator",
    "WedgeSaveImage": "Wedge Save Image",
    "WedgeReset": "Wedge Reset",
    "WedgeCounter": "Wedge Calculate Queue",
    
    "TextConcatenate": "Text Concatenate",
    "TextTemplate": "Text Template",
    "TextRandomChoice": "Text Random Choice",
    "TextCleaner": "Text Cleaner",
}
