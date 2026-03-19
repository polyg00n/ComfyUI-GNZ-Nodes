"""
Random Word Mixer Node for ComfyUI
----------------------------------

This node demonstrates how to:
• Create a custom ComfyUI node
• Load resources relative to the node location
• Add user inputs
• Produce outputs usable by other nodes
• Synchronize procedural generation with the Stable Diffusion seed

The goal:
Generate a prompt made of random words that is REPRODUCIBLE.

Same seed -> same prompt -> same image
"""

# Standard Python libraries
import random
from pathlib import Path


class RandomWordMixer:
    """
    ComfyUI Node:
    Generates a prompt by selecting random words from a text file.

    The randomness is controlled by a SEED input so it matches
    the Stable Diffusion sampler seed.
    """

    # -----------------------------------------------------------
    # INPUT DEFINITIONS
    # -----------------------------------------------------------
    @classmethod
    def INPUT_TYPES(cls):
        """
        This tells ComfyUI what input sockets appear on the node.
        Each entry becomes a UI control + an input pin.
        """
        
        # Get a list of all .txt files in the current directory
        node_directory = Path(__file__).parent
        file_list = [f.name for f in node_directory.glob("*.txt")]
        
        # Default to allwords.txt if it exists, otherwise use the first file
        default_file = "allwords.txt" if "allwords.txt" in file_list else (file_list[0] if file_list else "None")

        return {
            "required": {

                # Dropdown for available word list files
                "file_name": (file_list,),

                # How many words to choose
                "word_count": ("INT", {
                    "default": 5,
                    "min": 1,
                    "max": 100,
                    "step": 1
                }),

                # The CRITICAL FEATURE
                # This should be connected to the KSampler seed
                "seed": ("INT", {
                    "default": 0,
                    "min": 0,
                    "max": 2**31-1
                }),
            }
        }

    # -----------------------------------------------------------
    # OUTPUT DEFINITIONS
    # -----------------------------------------------------------

    # The type of data this node outputs.
    # CLIP Text Encode expects a STRING for the text input.
    RETURN_TYPES = ("STRING",)

    # Name of the output socket in the UI
    RETURN_NAMES = ("prompt",)

    # Function ComfyUI will execute
    FUNCTION = "generate_prompt"

    # Category shown in right-click menu
    CATEGORY = "GNZ"

    # -----------------------------------------------------------
    # MAIN EXECUTION FUNCTION
    # -----------------------------------------------------------

    def generate_prompt(self, file_name, word_count, seed):
        """
        This function runs every time the graph executes.

        Parameters come directly from the node inputs.
        """

        # -------------------------------------------------------
        # STEP 1 — Locate the text file
        # -------------------------------------------------------

        # __file__ = path to THIS python file
        # We use it so the node can always find its own resources
        node_directory = Path(__file__).parent

        # Build the full file path
        word_file_path = node_directory / file_name

        if not word_file_path.exists():
            print(f"[RandomWordMixer] File not found: {word_file_path}")
            return ("file not found",)

        # -------------------------------------------------------
        # STEP 2 — Load words
        # -------------------------------------------------------

        with open(word_file_path, "r", encoding="utf-8") as f:
            words = [line.strip() for line in f if line.strip()]

        if len(words) == 0:
            return ("empty word list",)

        # -------------------------------------------------------
        # STEP 3 — Create deterministic randomness
        # -------------------------------------------------------
        # THIS IS THE IMPORTANT PART
        #
        # We do NOT use random.sample directly.
        # We create a LOCAL random generator tied to the seed.
        #
        # This means:
        # seed 1234 ALWAYS picks the same words
        #

        rng = random.Random(seed)

        # If the list is smaller than requested, just use all words
        count = min(word_count, len(words))

        selected_words = rng.sample(words, count)

        # -------------------------------------------------------
        # STEP 4 — Build the prompt
        # -------------------------------------------------------

        prompt = " ".join(selected_words)

        print(f"[RandomWordMixer] Seed: {seed}  ->  {prompt}")

        # ComfyUI requires outputs as a tuple
        return (prompt,)


# -----------------------------------------------------------
# NODE REGISTRATION
# -----------------------------------------------------------
# This is how ComfyUI discovers the node.

NODE_CLASS_MAPPINGS = {
    "RandomWordMixer": RandomWordMixer
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "RandomWordMixer": "Random Word Mixer (Seeded)"
}
