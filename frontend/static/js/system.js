/**
 * SentinelNIDS - Real-time System Metrics Poller
 */

async function updateSystemMetrics() {
    try {
        const res = await fetch("/api/v1/system/metrics");
        const data = await res.json();

        // Update CPU
        const cpu = data.cpu.usage_percent;
        document.getElementById("cpuVal").innerText = cpu;
        document.getElementById("cpuBar").style.width = cpu + "%";

        // Update RAM
        const mem = data.memory.usage_percent;
        document.getElementById("memVal").innerText = mem;
        document.getElementById("memBar").style.width = mem + "%";

        // Update Disk
        const disk = data.disk.usage_percent;
        document.getElementById("diskVal").innerText = disk;
        document.getElementById("diskBar").style.width = disk + "%";

    } catch (err) {
        console.error("Failed to fetch system metrics:", err);
    }
}

document.addEventListener("DOMContentLoaded", () => {
    // Poll metrics every 4 seconds
    setInterval(updateSystemMetrics, 4000);

    const btn = document.getElementById("btnRefreshSystem");
    if (btn) {
        btn.addEventListener("click", updateSystemMetrics);
    }
});
