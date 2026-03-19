import { app } from "../../scripts/app.js";
import { api } from "../../scripts/api.js"; // - Added api for event listening

app.registerExtension({
    name: "WedgeNodes.AutoRequeue",
    async setup() {
        // Listen for the specific event sent from the Python side
        api.addEventListener("wedge_trigger_requeue", async () => {
            console.log("[WedgeNodes] Requeue signal received.");

            // Wait 500ms to ensure the server has finished the current task
            setTimeout(async () => {
                try {
                    const status = await api.getQueue();
                    // Only queue if the system is truly idle
                    if (status && status.exec_info.queue_remaining === 0) {
                        console.log("[WedgeNodes] Queuing next combination...");
                        await app.queuePrompt(0);
                    }
                } catch (e) {
                    console.error("[WedgeNodes] Error checking queue:", e);
                }
            }, 500);
        });

        console.log("[WedgeNodes] Event listener registered.");
    }
});