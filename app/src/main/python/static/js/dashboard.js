
const fmtBytes = (b) => {
    if (b == null) return "--";
    const u = ["o", "ko", "Mo", "Go", "To"];
    let i = 0, v = b;
    while (v >= 1000 && i < u.length - 1) { v /= 1000; i++; }
    return `${v.toFixed(v < 10 ? 2 : 1)} ${u[i]}`;
};
const fmtRate = (bps) => `${fmtBytes(bps)}/s`;

async function fetchJSON(url) {
    const r = await fetch(url);
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
    return r.json();
}

async function renderStats() {
    const d = await fetchJSON("/api/stats");
    const total = d.today.mobile + d.today.wifi;
    document.getElementById("today-total").textContent  = fmtBytes(total);
    document.getElementById("today-mobile").textContent = fmtBytes(d.today.mobile);
    document.getElementById("today-wifi").textContent   = fmtBytes(d.today.wifi);
    document.getElementById("rate-down").textContent    = fmtRate(d.instant_down_bps);
    document.getElementById("rate-up").textContent      = fmtRate(d.instant_up_bps);

    drawChart(d.history);
}

async function renderPrediction() {
    const p = await fetchJSON("/api/predict");
    document.getElementById("projected").textContent = fmtBytes(p.projected_monthly_bytes);
    document.getElementById("budget").textContent    = fmtBytes(p.suggested_budget_bytes);
    document.getElementById("narrative").textContent = p.narrative;
}

let chartInstance = null;
function drawChart(history) {
    const labels = history.map(r => r.date.slice(5));
    const mobile = history.map(r => r.mobile_bytes / 1e6);
    const wifi   = history.map(r => r.wifi_bytes   / 1e6);

    const ctx = document.getElementById("chart").getContext("2d");
    if (chartInstance) chartInstance.destroy();

    chartInstance = new Chart(ctx, {
        type: "line",
        data: {
            labels,
            datasets: [
                {
                    label: "Mobile (Mo)",
                    data: mobile,
                    borderColor: "#2f9bff",
                    backgroundColor: "#2f9bff33",
                    tension: 0.3,
                    fill: true,
                },
                {
                    label: "Wi-Fi (Mo)",
                    data: wifi,
                    borderColor: "#16d3a4",
                    backgroundColor: "#16d3a433",
                    tension: 0.3,
                    fill: true,
                },
            ],
        },
        options: {
            responsive: true,
            plugins: {
                legend: { labels: { color: "#e8eef5" } },
            },
            scales: {
                x: { ticks: { color: "#8fa1b3" }, grid: { color: "#ffffff10" } },
                y: { ticks: { color: "#8fa1b3" }, grid: { color: "#ffffff10" } },
            },
        },
    });
}

(async function init() {
    try {
        await renderStats();
        await renderPrediction();
    } catch (e) {
        console.error("Erreur chargement:", e);
    }
})();