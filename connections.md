Viewed wedge_nodes.py:1-185

To reset the wedge counter in the **GNZ Wedge Nodes**, you have three main options depending on how you want to handle it:

### 1. Simple: Change a Parameter
By default, the [WedgeOrchestrator](cci:2://file:///e:/projects/comfy/custom_nodes/ComfyUI-GNZ-Nodes/wedge_nodes.py:78:0-144:113) node has a parameter called **`reset_on_change`** (set to `True`). 
- If you change any part of the "Wedge" (e.g., change the increment, add a value to the list, or rename a label), the node detects a signature change and automatically resets the counter to **0**.
- You can "force" this by just slightly changing a label and changing it back.

### 2. Manual: Use the "Wedge Reset" Node
You can find a specific node in the **GNZ** category called **`Wedge Reset`**.
- Add this node to your workflow.
- Set the [reset](cci:1://file:///e:/projects/comfy/custom_nodes/ComfyUI-GNZ-Nodes/wedge_nodes.py:180:4-184:30) toggle to `True`.
- **Queue a single prompt.** This node will delete the hidden state file (`.wedge_state.json`), which forces the Orchestrator to start from the beginning on the next queue.
- *Tip: You can remove this node or set it to `False` once the reset is done.*

### 3. Hard Reset: Delete the State File
If the nodes are stuck or you want to be 100% sure:
1. Navigate to your custom nodes folder: `e:\projects\comfy\custom_nodes\ComfyUI-GNZ-Nodes\`
2. Look for a hidden file named **`.wedge_state.json`**.
3. **Delete this file.**
4. The next time you queue a prompt in ComfyUI, a new state file will be created starting at index `0`.

### Summary of Node Settings
- **`reset_on_change`**: Set to `True` (default) to restart whenever you tweak your wedge range.
- **`self_destruct`**: Set to `True` (default) to ensure the queue stops automatically once the full sweep is finished. If you want to start over after a self-destruct, use one of the reset methods above.





Here is a breakdown of the intended usage for those specific node outputs:

### 1. Wedge Reset: `string` output
This is purely for **confirmation**.
- **Intended usage**: Connect this to a "Show Text" or "Display" node.
- **Why?**: Since ComfyUI nodes only execute if they are "pulled" by an output node, having a string output allows you to see if the reset logic actually ran. It will display `"State Reset."` if it found and deleted the state file, or `"No action."` otherwise.

---

### 2. Wedge Parameter: `current_value` vs. `value_count`
These give you a "preview" of the parameter before starting a sweep:
- **`current_value` (FLOAT)**: This output returns the **first value** in the list (e.g., if you set a range from 1 to 10, it outputs `1.0`). 
    - **Usage**: Use this to "dry-run" your workflow without starting the full wedge sweep. You can connect it to a Checkpoint or Sampler to test the look before you commit to a 50-image run.
- **`value_count` (INT)**: This is simply the **total number of steps** this specific parameter will take.
    - **Usage**: Handy if you want to do mental math on how long a run will take or if you want to pipe the number into other calculation nodes.

---

### 3. Wedge Orchestrator: `is_complete` (BOOLEAN)
This becomes `True` only when the **final image** of the entire sweep is being processed.
- **Intended usage**: To trigger "cleanup" or "notification" nodes.
- **Example**: You can pipe this into a custom node that sends a Discord notification or an email when it receives a `True` value. It allows you to walk away from the machine and only get notified when the *entire* sweep (e.g., all 100 combinations) is finished. 

It is also helpful for **looping logic** if you use advanced custom nodes (like `Efficiency Nodes` or `Logic` nodes) that can choose to stop or continue based on a boolean.