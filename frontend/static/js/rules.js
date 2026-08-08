/**
 * SentinelNIDS - Rules Management Controller
 */

document.addEventListener("DOMContentLoaded", () => {
    // 1. Add Rule Submission
    const addRuleForm = document.getElementById("addRuleForm");
    if (addRuleForm) {
        addRuleForm.addEventListener("submit", async (e) => {
            e.preventDefault();
            const body = {
                action: document.getElementById("ruleAction").value,
                protocol: document.getElementById("ruleProto").value,
                src_ip: document.getElementById("ruleSrcIp").value,
                src_port: document.getElementById("ruleSrcPort").value,
                dest_ip: document.getElementById("ruleDestIp").value,
                dest_port: document.getElementById("ruleDestPort").value,
                msg: document.getElementById("ruleMsg").value,
                classtype: document.getElementById("ruleClasstype").value
            };

            try {
                const res = await fetch("/api/v1/rules", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify(body)
                });
                const data = await res.json();
                if (res.ok) {
                    showToast(data.message, "success");
                    setTimeout(() => location.reload(), 1000);
                } else {
                    showToast(data.error || "Failed to add rule", "danger");
                }
            } catch (err) {
                showToast("Server communication error", "danger");
            }
        });
    }

    // 2. Toggle Rule Switches
    document.querySelectorAll(".rule-toggle-switch").forEach(sw => {
        sw.addEventListener("change", async (e) => {
            const sid = e.target.getAttribute("data-sid");
            try {
                const res = await fetch(`/api/v1/rules/${sid}/toggle`, { method: "POST" });
                const data = await res.json();
                if (res.ok) {
                    showToast(data.message, "success");
                } else {
                    showToast(data.error || "Toggle failed", "danger");
                    e.target.checked = !e.target.checked;
                }
            } catch (err) {
                showToast("Toggle error", "danger");
                e.target.checked = !e.target.checked;
            }
        });
    });

    // 3. Delete Rule
    document.querySelectorAll(".btn-delete-rule").forEach(btn => {
        btn.addEventListener("click", async (e) => {
            const sid = e.currentTarget.getAttribute("data-sid");
            if (!confirm(`Are you sure you want to delete Suricata rule SID ${sid}?`)) return;

            try {
                const res = await fetch(`/api/v1/rules/${sid}`, { method: "DELETE" });
                const data = await res.json();
                if (res.ok) {
                    showToast(data.message, "success");
                    setTimeout(() => location.reload(), 800);
                } else {
                    showToast(data.error || "Delete failed", "danger");
                }
            } catch (err) {
                showToast("Delete error", "danger");
            }
        });
    });

    // 4. Reload Suricata Rules
    const reloadBtn = document.getElementById("btnReloadRules");
    if (reloadBtn) {
        reloadBtn.addEventListener("click", async () => {
            try {
                const res = await fetch("/api/v1/rules/reload", { method: "POST" });
                const data = await res.json();
                showToast(data.message, data.success ? "success" : "danger");
            } catch (err) {
                showToast("Reload command error", "danger");
            }
        });
    }
});
