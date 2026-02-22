// Listeners to trigger background worker actions
document.addEventListener("DOMContentLoaded", () => {
    const startBtn = document.getElementById("btn-start");
    const stopBtn = document.getElementById("btn-stop");
    const indicator = document.getElementById("status-indicator");
    const statusText = document.getElementById("status-text");
    const metricsPanel = document.getElementById("metrics-panel");
    const scoreVal = document.getElementById("score-val");
    const bluffVal = document.getElementById("bluff-val");

    // Check state on load
    chrome.runtime.sendMessage({ action: "getState" }, (res) => {
        if (res && res.running) {
            setRunningState();
            updateMetrics(res.latestScore);
        }
    });

    startBtn.addEventListener("click", () => {
        chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
            chrome.runtime.sendMessage({ action: "startCapture", tabId: tabs[0].id }, (res) => {
                if (res && res.success) {
                    setRunningState();
                } else {
                    statusText.innerText = "Capture Failed";
                    statusText.style.color = "var(--red)";
                }
            });
        });
    });

    stopBtn.addEventListener("click", () => {
        chrome.runtime.sendMessage({ action: "stopCapture" }, () => {
            setStoppedState();
        });
    });

    function setRunningState() {
        startBtn.classList.add("hidden");
        stopBtn.classList.remove("hidden");
        indicator.classList.add("active");
        statusText.innerText = "Interfacing Ext.";
        metricsPanel.classList.remove("hidden");
    }

    function setStoppedState() {
        startBtn.classList.remove("hidden");
        stopBtn.classList.add("hidden");
        indicator.classList.remove("active");
        statusText.innerText = "Disconnected";
        metricsPanel.classList.add("hidden");
    }

    // Listen for ongoing real-time metrics back from Service Worker
    chrome.runtime.onMessage.addListener((msg) => {
        if (msg.type === "scoreUpdate") {
            updateMetrics(msg.data);
        }
    });

    function updateMetrics(data) {
        if (!data) return;
        scoreVal.innerText = `${data.depthScore}/100`;
        bluffVal.innerText = data.bluffRisk;
        bluffVal.className = `pill ${data.bluffRisk}`;
    }
});
