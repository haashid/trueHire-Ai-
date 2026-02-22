/* Content Script - Injected into active tab */

console.log("[TrueHire Ext] Content Script Loaded.");

// 1. Intercept Audio if WebRTC is active on the page 
// (Pure MV3 requires proxying an AudioNode stream or Monkeypatching getUserMedia)
// Since the prompt explicitly states "Capture browser tab audio when needed", 
// we will set up a listener for the page's audio stream.

const captureBrowserAudio = async () => {
    try {
        const stream = await navigator.mediaDevices.getDisplayMedia({
            video: false,
            audio: true
        });

        console.log("[TrueHire Ext] Capturing local tab audio");

        const actx = new AudioContext();
        const source = actx.createMediaStreamSource(stream);
        const processor = actx.createScriptProcessor(1024, 1, 1);

        source.connect(processor);
        processor.connect(actx.destination);

        // Pass Float32 PCM to background worker for transit to Python
        processor.onaudioprocess = (e) => {
            const buffer = e.inputBuffer.getChannelData(0);

            // In a real MV3 stream we would postMessage binary Float32Array
            // For simple string transport requirement:
            chrome.runtime.sendMessage({
                type: "SEND_TO_BACKEND",
                payload: {
                    event: "audio_buffer",
                    data: Array.from(buffer) // Note: heavy serialization. ArrayBuffer transfer is preferred for scale.
                }
            });
        };

        return { success: true, actx, processor, stream };

    } catch (e) {
        console.error("[TrueHire Ext] Audio Capture Error:", e);
        return { success: false, error: e };
    }
};

// Listen for direct messages from the Background Worker (e.g., Python Backend responses)
chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
    if (msg.type === "backendData") {
        console.log("[Content Script] Received scoring data from Engine:", msg.payload);
        // Inject an overlay UI directly into the webpage (e.g., Google Meet/NextJS)
        updateOverlay(msg.payload);
    }

    // Commands to start/stop the media stream recording process
    if (msg.action === "startMedia") {
        captureBrowserAudio().then(sendResponse);
        return true; // Keep channel open
    }
});


// 2. Inject a passive UI overlay to show the Python Backend intelligence without 
// altering the native Next.js application codebase.

let overlayDiv = null;

function createOverlay() {
    overlayDiv = document.createElement("div");
    overlayDiv.id = "truehire-ext-overlay";

    // Keep it decoupled from NextJS classes
    overlayDiv.innerHTML = `
        <div id="th-header">✦ TrueHire Intelligence</div>
        <div id="th-body">
            <div>Score: <span id="th-score">-</span>/100</div>
            <div>Bluff Risk: <span id="th-risk">-</span></div>
            <div id="th-followup" style="display:none; margin-top: 10px; font-style: italic;">
                Follow-up: <span id="th-question"></span>
            </div>
        </div>
    `;

    document.body.appendChild(overlayDiv);
}

function updateOverlay(payload) {
    if (!overlayDiv) {
        createOverlay();
    }

    if (payload.depthScore !== undefined) {
        document.getElementById("th-score").innerText = payload.depthScore;
    }

    if (payload.bluffRisk) {
        const riskEl = document.getElementById("th-risk");
        riskEl.innerText = payload.bluffRisk;
        riskEl.style.color = payload.bluffRisk === "HIGH" ? "#ff4444" : "#44ff44";
    }

    if (payload.followUp && payload.followUp.question) {
        document.getElementById("th-followup").style.display = "block";
        document.getElementById("th-question").innerText = payload.followUp.question;
    }
}
