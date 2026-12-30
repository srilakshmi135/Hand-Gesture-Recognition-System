
document.addEventListener("DOMContentLoaded", function () {
    const startButton = document.getElementById("startButton");
    const systemMessage = document.getElementById("systemMessage");

    let isRunning = false;
    let pollTimer = null;

    async function checkBackend() {
        try {
            const response = await fetch("http://127.0.0.1:5000/api/status");
            const data = await response.json();

            systemMessage.textContent = data.message;
            systemMessage.style.color = "#13a99e";
        } catch (error) {
            systemMessage.textContent =
                "Backend is not available. Please start Flask.";
            systemMessage.style.color = "#dc3545";
        }
    }

    async function updateRecognitionStatus() {
        try {
            const response = await fetch(
                "http://127.0.0.1:5000/api/recognition/status"
            );

            const data = await response.json();

            if (data.running) {
                systemMessage.textContent =
                    "Detected: " + data.gesture +
                    (data.speech ? " | Voice: " + data.speech : "");
            } else if (data.gesture === "Webcam not found") {
                systemMessage.textContent = "Webcam not found!";
                systemMessage.style.color = "#dc3545";
                isRunning = false;
                startButton.textContent = "Start Recognition";
                clearInterval(pollTimer);
            }
        } catch (error) {
            systemMessage.textContent = "Unable to get recognition status.";
        }
    }

    startButton.addEventListener("click", async function () {
        if (!isRunning) {
            try {
                const response = await fetch(
                    "http://127.0.0.1:5000/api/recognition/start",
                    { method: "POST" }
                );

                const data = await response.json();

                if (!response.ok) {
                    throw new Error(data.message);
                }

                isRunning = true;
                startButton.textContent = "Stop Recognition";

                systemMessage.textContent = data.message;
                systemMessage.style.color = "#13a99e";

                pollTimer = setInterval(updateRecognitionStatus, 1000);

            } catch (error) {
                systemMessage.textContent = error.message;
                systemMessage.style.color = "#dc3545";
            }
        } else {
            try {
                await fetch(
                    "http://127.0.0.1:5000/api/recognition/stop",
                    { method: "POST" }
                );

                isRunning = false;
                startButton.textContent = "Start Recognition";
                systemMessage.textContent = "Recognition stopped.";

                clearInterval(pollTimer);
            } catch (error) {
                systemMessage.textContent = "Unable to stop recognition.";
            }
        }
    });

    checkBackend();

    console.log("GestureVoice recognition connected.");
});
