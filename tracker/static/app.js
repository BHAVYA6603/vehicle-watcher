async function api(url, opts) {
  const res = await fetch(url, opts);
  return res.json();
}

async function refresh() {
  const data = await api("/api/status");
  if (data.latest) {
    document.getElementById("coords").textContent = `${data.latest.latitude.toFixed(5)}, ${data.latest.longitude.toFixed(5)}`;
    document.getElementById("speed").textContent = `Speed: ${data.latest.speed_kmph.toFixed(1)} km/h`;
    document.getElementById("alert-type").textContent = data.latest.alert_type;
    document.getElementById("sms-preview").textContent = data.latest.sms_payload;
  }
  document.getElementById("immob-state").textContent = data.immobilized ? "IMMOBILIZED (LOCKED)" : "ACTIVE (UNLOCKED)";
  const tbody = document.getElementById("log-body");
  tbody.innerHTML = "";
  (data.history || []).forEach((row) => {
    const tr = document.createElement("tr");
    tr.innerHTML = `<td>${row.recorded_at.slice(11, 19)}</td><td>${row.alert_type}</td><td>${row.latitude.toFixed(4)}, ${row.longitude.toFixed(4)}</td><td>${row.speed_kmph.toFixed(1)}</td><td>${row.immobilized ? "YES" : "NO"}</td><td>${row.sms_payload}</td>`;
    tbody.appendChild(tr);
  });
}

async function sendCmd(action) {
  const key = document.getElementById("passkey").value;
  await api("/api/command", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ command: `${action} ${key}` }),
  });
  await refresh();
}

document.getElementById("lock-btn").addEventListener("click", () => sendCmd("LOCK"));
document.getElementById("unlock-btn").addEventListener("click", () => sendCmd("UNLOCK"));
document.getElementById("sim-theft-btn").addEventListener("click", async () => {
  await api("/api/simulate-theft", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({}),
  });
  await refresh();
});

refresh();
