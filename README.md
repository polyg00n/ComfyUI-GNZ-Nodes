# ComfyUI GNZ Nodes

[![GitHub Repository](https://img.shields.io/badge/GitHub-polyg00n--ComfyUI--GNZ--Nodes-blue?logo=github)](https://github.com/polyg00n/ComfyUI-GNZ-Nodes)

A collection of high-performance utility nodes for ComfyUI, specializing in parameter sweeps (wedging) and dynamic prompt generation.

---

## 🎲 Random Word Mixer (Seeded)
Generates dynamic prompts by selecting random words from predefined text files (e.g., `nouns.txt`, `verbs.txt`).

- **Inputs**: 
  - `word_count`: Number of words to pick.
  - `seed`: Controls randomness for reproducibility.
  - `file_name`: Dropdown selection of available `.txt` files in the node directory.
- **Output**: `prompt` (STRING).
- **Usage**: Perfect for adding flavor to prompts or discovering new artistic directions via chaos.

---

## 🔷 Wedge Nodes
A suite of nodes designed for **Parameter Sweeps** (Wedge Testing). These nodes allow you to automatically iterate through multiple values for any parameter (CFG, Denoise, Seed, etc.) and save the results in an organized way.

### Wedge Parameter
Defines the range or list of values for a single variable in the sweep.
- **Modes**: 
  - `range`: Generate values from `start` to `end` with a specific `increment`.
  - `explicit_list`: Enter a comma-separated list of values (e.g., `0.1, 0.4, 0.8`).
- **Outputs**:
  - `WEDGE_PARAM`: Connect this to the Orchestrator.
  - `current_value`: Returns the *first* value in the list (useful for dry-runs).
  - `value_count`: Total number of steps in this parameter's sweep.

### Wedge Orchestrator
The "brain" of the operation. It calculates every possible combination (Cartesian product) of the connected parameters.
- **Features**:
  - **Self Destruct**: Automatically stops the ComfyUI queue once the full sweep is finished (prevents infinite loops).
  - **Reset on Change**: Restarts the counter at `0` if you modify your parameter ranges.
  - **Manual Index Override**: Connect an `INT` to jump to a specific combination or force a reset.
- **Outputs**:
  - `value_1` to `value_6`: The current values for each parameter. Right-click these and "Convert to Input" on your target nodes.
  - `is_complete`: (BOOLEAN) Flips to `True` on the very last image of the sweep.

### Wedge Save Image
Automated saving for wedge results.
- **Filename Template**: Supports `{prefix}` and `{params}` placeholders. 
  - Example: `my_test_{params}` will save as `my_test_cfg7.0_denoise0.5.png`.
- **Overwrite Protection**: By default, it will **never overwrite** existing files. If a name collision is detected, it appends an incrementing counter (e.g. `_0001`).
- **Batch Handling**: If you send multiple images in a batch, it automatically appends a batch index suffix (e.g. `_00`, `_01`).
- **Overwrite Toggle**: Set to `True` if you explicitly want to replace existing files.

### Wedge Reset
A utility node to clear the internal state file (`.wedge_state.json`) manually.
- **Usage**: Connect the string output to a "Show Text" node to confirm the reset.

### Wedge Calculate Queue
Displays the total number of images that will be generated based on your current connections. 
- **Usage**: Check this *before* hitting Queue to ensure you aren't accidentally starting a 5,000-image run!

---

## 🔠 Text Manipulation Nodes
Clean and dynamic text construction.

### Text Concatenate
Joins up to 4 text snippets with a selectable delimiter (`space`, `comma`, `newline`, etc.).

### Text Template
Advanced string replacement. Use placeholders like `{1}`, `{2}`, `{3}`, and `{4}` in your template, and the node will fill them with the corresponding inputs.
- Example: `A {1} of a {2} in {3} style`

### Text Random Choice
Picks one of 4 text inputs at random based on a seed. Great for randomly selecting between different artistic styles or lighting setups.

### Text Cleaner
Post-processes your dynamic prompts to fix common formatting errors:
- Removes double commas (`,,`) and double spaces.
- Trims whitespace.
- Fixes commas near periods or at the start/end of strings.

---

## 🛠 Advanced: Managing Wedge State
The Wedge nodes save their progress in a hidden file: `ComfyUI-GNZ-Nodes/.wedge_state.json`.

**To manually reset or jump ahead:**
1. **Using Node Input**: Use the `manual_index` input on the **Orchestrator**. 
   - Set it to `0` and run once to reset. 
   - Set it back to `-1` to resume normal counting.
2. **Using the Reset Node**: Use the **Wedge Reset** node and queue one prompt.
3. **Manual Deletion**: Delete the `.wedge_state.json` file in the custom node directory.

---

## Installation
1. Navigate to your ComfyUI `custom_nodes` folder.
2. Clone or copy the `ComfyUI-GNZ-Nodes` directory there.
3. Restart ComfyUI.

## Credits
Created by **GNZ**. Built for high-efficiency workflow enthusiasts.






Here is how the counter reset works now with the new features:

🎯 1. The "Precision Jump" (Manual Override)
This is the most flexible way:

Step: Connect an INT node to the new manual_index input on the Orchestrator.
Step: Set it to 0 and run the queue once.
Step: Set it back to -1 (or disconnect it) for the next run.
Result: The counter resets to 0 for that run and then continues normally from 1 on the next queue. You can also use this to skip to a specific image index (e.g. 45).



🖱️ 2. The "Hard Reset" (Wedge Reset Node)
This uses the existing dedicated node:

Step: Add the Wedge Reset node and toggle it to True.
Step: Queue a prompt once.
Result: It deletes the hidden .wedge_state.json file entirely, forcing the next run to start from zero.



🔄 3. The "Automatic Reset"
This happens gracefully:

Step: Just change your wedge range (e.g. change stop from 10 to 20) or a label.
Result: The node detects that the "wedge signature" has changed and automatically starts you back at the beginning.
Crucial Note: After restarting the server to see the new manual_index connection, your previous progress in the .wedge_state.json file should still be preserved unless you've already used one of the reset methods above!