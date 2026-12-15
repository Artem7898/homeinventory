/* QR decoding stays in this browser. Only existing links on this site may open. */
(() => {
    "use strict";

    const uuidPattern = "[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}";
    const labelPath = new RegExp(`^/labels/(item|container)/${uuidPattern}/$`, "i");
    const itemPath = /^\/item\/[1-9]\d*\/$/;
    const containerPath = /^\/containers\/[1-9]\d*\/$/;
    const plainUuid = new RegExp(`^${uuidPattern}$`, "i");

    function safeDestination(raw, kind = "item") {
        const value = String(raw || "").trim();
        if (!value) return null;
        let candidate = value;
        if (plainUuid.test(value)) {
            if (!["item", "container"].includes(kind)) return null;
            candidate = `/labels/${kind}/${value.toLowerCase()}/`;
        }
        try {
            const url = new URL(candidate, window.location.origin);
            if (!["http:", "https:"].includes(url.protocol) ||
                url.origin !== window.location.origin || url.username || url.password) return null;
            const path = url.pathname;
            if (labelPath.test(path)) return path.toLowerCase();
            return (itemPath.test(path) || containerPath.test(path)) ? path : null;
        } catch (_) {
            return null;
        }
    }

    // A small public seam also lets the browser smoke test verify URL validation.
    window.HomeInventoryScanner = Object.freeze({safeDestination});

    const readerElement = document.getElementById("qr-reader");
    const startButton = document.getElementById("scanner-start");
    const stopButton = document.getElementById("scanner-stop");
    const status = document.getElementById("scanner-status");
    const fileInput = document.getElementById("scanner-file");
    const codeForm = document.getElementById("scanner-code");
    if (!readerElement || !startButton || !stopButton || !status) return;

    let scanner;
    let running = false;
    let starting = false;
    let navigating = false;
    let lastRejected = null;

    function announce(message, isError = false) {
        status.textContent = message;
        status.dataset.error = isError ? "true" : "false";
    }

    function controls() {
        startButton.disabled = running || starting || navigating;
        stopButton.disabled = !running || navigating;
        if (fileInput) fileInput.disabled = starting || navigating;
        readerElement.setAttribute("aria-busy", starting ? "true" : "false");
    }

    function getScanner() {
        if (!window.Html5Qrcode) throw new Error("scanner-unavailable");
        if (!scanner) scanner = new window.Html5Qrcode("qr-reader");
        return scanner;
    }

    async function stopCamera() {
        if (scanner && running) {
            try { await scanner.stop(); } catch (_) { /* Stream may have ended already. */ }
        }
        running = false;
        controls();
    }

    async function openCode(decoded, kind) {
        if (navigating) return;
        const path = safeDestination(decoded, kind);
        if (!path) {
            if (lastRejected !== decoded) {
                announce(gettext("This code does not match a label on this site. Check the address or enter the label code manually."), true);
                lastRejected = decoded;
            }
            return;
        }
        navigating = true;
        controls();
        announce(gettext("Code recognized. Opening details…"));
        await stopCamera();
        window.location.assign(path);
    }

    startButton.addEventListener("click", async () => {
        if (running || starting || navigating) return;
        if (!window.isSecureContext) {
            announce(gettext("The camera requires HTTPS. You can choose a QR code image or enter the code manually."), true);
            return;
        }
        starting = true;
        controls();
        announce(gettext("Allow camera access, then point your camera at the label."));
        try {
            await getScanner().start(
                {facingMode: "environment"},
                {fps: 10, qrbox: {width: 220, height: 220}},
                (decoded) => { void openCode(decoded); },
                () => { /* Unreadable video frames are expected while aiming. */ }
            );
            running = true;
            announce(gettext("Camera is on. Point it at a QR code."));
        } catch (_) {
            announce(gettext("Could not start the camera. Check your browser permissions or choose a QR code image."), true);
        } finally {
            starting = false;
            controls();
            if (navigating) await stopCamera();
        }
    });

    stopButton.addEventListener("click", async () => {
        await stopCamera();
        announce(gettext("Camera is off."));
    });

    async function readLabel(file) {
        const reader = getScanner();
        try {
            return await reader.scanFile(file, true);
        } catch (error) {
            // Some valid labels have patterns the decoder misses in one orientation.
            // Retry locally with a bounded, rotated copy. Leave the original file intact.
            if (!window.createImageBitmap) throw error;
            const bitmap = await createImageBitmap(file);
            const canvas = document.createElement("canvas");
            try {
                // A slight tilt changes which rows the decoder samples for the finder patterns.
                const angle = Math.PI / 18;
                const cos = Math.cos(angle), sin = Math.sin(angle);
                const width = bitmap.width * cos + bitmap.height * sin;
                const height = bitmap.height * cos + bitmap.width * sin;
                const scale = Math.min(1, 1600 / Math.max(width, height));
                canvas.width = Math.ceil(width * scale);
                canvas.height = Math.ceil(height * scale);
                const context = canvas.getContext("2d");
                context.fillStyle = "white";
                context.fillRect(0, 0, canvas.width, canvas.height);
                context.translate(canvas.width / 2, canvas.height / 2);
                context.rotate(angle);
                context.scale(scale, scale);
                context.drawImage(bitmap, -bitmap.width / 2, -bitmap.height / 2);
            } finally {
                bitmap.close();
            }
            const blob = await new Promise(resolve => canvas.toBlob(resolve));
            if (!blob) throw error;
            return reader.scanFile(new File([blob], "label.png", {type: "image/png"}), true);
        }
    }

    if (fileInput) fileInput.addEventListener("change", async () => {
        const file = fileInput.files && fileInput.files[0];
        if (!file || navigating) return;
        if (file.size > 10 * 1024 * 1024) {
            announce(gettext("Choose an image no larger than 10 MB."), true);
            fileInput.value = "";
            return;
        }
        await stopCamera();
        announce(gettext("Reading the QR code from the image…"));
        try {
            const decoded = await readLabel(file);
            await openCode(decoded);
        } catch (_) {
            announce(gettext("Could not read the QR code. Try a clearer image or enter the code manually."), true);
        } finally {
            fileInput.value = "";
            controls();
        }
    });

    if (codeForm) codeForm.addEventListener("submit", (event) => {
        const data = new FormData(codeForm);
        const code = String(data.get("code") || "").trim();
        // Short printed codes are resolved by the authorized, workspace-scoped server.
        if (/^[0-9a-f]{8}$/i.test(code)) return;
        event.preventDefault();
        void openCode(code, data.get("kind") || "item");
    });

    window.addEventListener("pagehide", () => { void stopCamera(); });
    controls();
})();
