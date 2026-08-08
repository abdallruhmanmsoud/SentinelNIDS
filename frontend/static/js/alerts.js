/**
 * SentinelNIDS - Live Alerts Poller & AJAX Filter Controller
 */

let isPolling = true;

async function fetchAlerts() {
    const ip = document.getElementById("filterIp")?.value || "";
    const port = document.getElementById("filterPort")?.value || "";
    const proto = document.getElementById("filterProto")?.value || "";
    const severity = document.getElementById("filterSeverity")?.value || "";

    const url = `/api/v1/alerts?ip=${encodeURIComponent(ip)}&port=${encodeURIComponent(port)}&proto=${encodeURIComponent(proto)}&severity=${encodeURIComponent(severity)}&limit=100`;

    try {
        const response = await fetch(url);
        const data = await response.json();
        renderAlertsTable(data.alerts || []);
    } catch (err) {
        console.error("Failed to fetch live alerts:", err);
    }
}

function renderAlertsTable(alerts) {
    const tbody = document.getElementById("alertsTbody");
    if (!tbody) return;

    if (alerts.length === 0) {
        tbody.innerHTML = `<tr><td colspan="9" class="text-center text-muted py-4">No matching alerts found in eve.json stream.</td></tr>`;
        return;
    }

    tbody.innerHTML = alerts.map(a => {
        const sevClass = a.severity === 1 ? 'badge-sev-1' : (a.severity === 2 ? 'badge-sev-2' : 'badge-sev-3');
        return `
            <tr>
                <td class="small text-secondary">${a.timestamp}</td>
                <td><span class="badge ${sevClass}">Sev ${a.severity}</span></td>
                <td class="fw-semibold text-white">${a.signature}</td>
                <td><small class="text-secondary">${a.category}</small></td>
                <td><code>${a.src_ip}:${a.src_port}</code></td>
                <td><code>${a.dest_ip}:${a.dest_port}</code></td>
                <td><span class="badge bg-secondary">${a.proto}</span></td>
                <td><span class="badge bg-primary bg-opacity-20 text-primary border border-primary">${a.mitre?.technique_id || 'T1046'}</span></td>
                <td>
                    <a href="/alerts/${a.flow_id}" class="btn btn-sm btn-outline-info">
                        <i class="fa-solid fa-eye"></i> View
                    </a>
                </td>
            </tr>
        `;
    }).join("");
}

document.addEventListener("DOMContentLoaded", () => {
    fetchAlerts();

    // Auto-refresh interval (every 3 seconds)
    setInterval(() => {
        if (isPolling) fetchAlerts();
    }, 3000);

    const form = document.getElementById("alertFilterForm");
    if (form) {
        form.addEventListener("submit", (e) => {
            e.preventDefault();
            fetchAlerts();
        });
    }

    const resetBtn = document.getElementById("btnResetFilter");
    if (resetBtn) {
        resetBtn.addEventListener("click", () => {
            document.getElementById("filterIp").value = "";
            document.getElementById("filterPort").value = "";
            document.getElementById("filterProto").value = "";
            document.getElementById("filterSeverity").value = "";
            fetchAlerts();
        });
    }

    const refreshBtn = document.getElementById("btnRefreshAlerts");
    if (refreshBtn) {
        refreshBtn.addEventListener("click", fetchAlerts);
    }
});
