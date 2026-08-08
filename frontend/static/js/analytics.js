/**
 * SentinelNIDS - Chart.js Visualizations Controller
 */

document.addEventListener("DOMContentLoaded", () => {
    if (typeof analyticsData === "undefined") return;

    // 1. Protocol Breakdown Chart
    const protoCtx = document.getElementById("dashboardProtoChart");
    if (protoCtx) {
        const protoLabels = Object.keys(analyticsData.protocol_distribution || {});
        const protoValues = Object.values(analyticsData.protocol_distribution || {});

        new Chart(protoCtx, {
            type: 'doughnut',
            data: {
                labels: protoLabels,
                datasets: [{
                    data: protoValues,
                    backgroundColor: ['#38bdf8', '#ef4444', '#f97316', '#10b981', '#a855f7'],
                    borderWidth: 0
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { position: 'bottom', labels: { color: '#94a3b8' } }
                }
            }
        });
    }

    // 2. Trend Chart
    const trendCtx = document.getElementById("dashboardTrendChart");
    if (trendCtx) {
        const sevData = analyticsData.severity_distribution || {};
        new Chart(trendCtx, {
            type: 'bar',
            data: {
                labels: ['High (Sev 1)', 'Medium (Sev 2)', 'Low (Sev 3)'],
                datasets: [{
                    label: 'Threat Count',
                    data: [sevData[1] || 0, sevData[2] || 0, sevData[3] || 0],
                    backgroundColor: ['#ef4444', '#f97316', '#38bdf8'],
                    borderRadius: 6
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false }
                },
                scales: {
                    x: { ticks: { color: '#94a3b8' }, grid: { color: '#334155' } },
                    y: { ticks: { color: '#94a3b8' }, grid: { color: '#334155' } }
                }
            }
        });
    }
});
