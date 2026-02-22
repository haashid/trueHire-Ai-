// Manifest V3 Background Service Worker
// Handles long-running connections, WebSockets, and tab capture

let isRunning = false;
let socket = null;
let currentTabId = null;
let audioStream = null;
let latestScore = null;

const WS_URL = "ws://localhost:8000/process_turn";

chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
    if (request.action === "getState") {
        sendResponse({ running: isRunning, latestScore });
    } else if (request.action === "startCapture") {
        currentTabId = request.tabId;
        startSession()
            .then(() => sendResponse({ success: true }))
            .catch((err) => {
                console.error("Session failed to start:", err);
                sendResponse({ success: false, error: err.message });
            });
        return true; // Keep message channel open for async
    } else if (request.action === "stopCapture") {
        stopSession();
        sendResponse({ success: true });
    }
});

async function startSession() {
    if (isRunning) return;
    isRunning = true;

    // 1. Establish WebSocket to Python Backend
    connectWebSocket();

    // 2. Start Tab Capture for Audio/Context (Permissions required)
    // MV3 uses chrome.tabCapture stream creation via offscreen document or direct stream if available
    // To keep pure MV3 without offscreen document complexity for this strict spec:
    // We notify the content script to observe the DOM mutations, or we capture stream if needed.

    // Notice: True real-time audio capture in MV3 requires an offscreen document.
    // We'll proxy through content script connection for text/context passing.

    if (currentTabId) {
        chrome.scripting.executeScript({
            target: { tabId: currentTabId },
            files: ['content.js']
        });
    }
}

function stopSession() {
    isRunning = false;
    latestScore = null;
    if (socket) {
        socket.close();
        socket = null;
    }
    if (audioStream) {
        audioStream.getTracks().forEach(t => t.stop());
        audioStream = null;
    }
}

function connectWebSocket() {
    socket = new WebSocket(WS_URL);

    socket.onopen = () => {
        console.log("[Ext Backend] WebSocket connected.");
    };

    socket.onmessage = (event) => {
        try {
            const data = JSON.parse(event.data);
            console.log("[Ext Backend] Received AI data:", data);

            // Cache latest to serve the popup
            latestScore = data;

            // Broadcast to popup
            chrome.runtime.sendMessage({
                type: "scoreUpdate",
                data: data
            }).catch(e => { /* Ignored if popup closed */ });

            // Forward to content script overlay if desired
            if (currentTabId) {
                chrome.tabs.sendMessage(currentTabId, {
                    type: "backendData",
                    payload: data
                }).catch(e => { /* content script might not be injected yet */ });
            }

        } catch (err) {
            console.error("Ext WebSocket Parse Error:", err);
        }
    };

    socket.onclose = () => {
        console.log("[Ext Backend] WebSocket disconnected.");
        if (isRunning) {
            // Auto-reconnect
            setTimeout(connectWebSocket, 3000);
        }
    };
}

// Listen for interactions passed up from Content Script
chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
    if (msg.type === "SEND_TO_BACKEND" && isRunning && socket && socket.readyState === WebSocket.OPEN) {
        // Forward content script payloads to Python
        socket.send(JSON.stringify(msg.payload));
        sendResponse({ status: "sent" });
    }
});
