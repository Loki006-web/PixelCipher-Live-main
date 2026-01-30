console.log(">> SYSTEM INITIALIZED: PixelCipher v2.5 (Two-Channel Auth)");

let currentMode = null; // 'encrypt' ya 'decrypt'
let cameraStream = null;
let capturedBlob = null; // Photo yahan store hogi

// ==========================================
// 1. TAB SWITCHING LOGIC (Lock vs Unlock)
// ==========================================
function openTab(evt, tabName) {
    var i, tabcontent, tablinks;
    tabcontent = document.getElementsByClassName("tab-content");
    for (i = 0; i < tabcontent.length; i++) {
        tabcontent[i].style.display = "none";
        tabcontent[i].classList.remove("active");
    }
    tablinks = document.getElementsByClassName("tab-btn");
    for (i = 0; i < tablinks.length; i++) {
        tablinks[i].className = tablinks[i].className.replace(" active", "");
    }
    document.getElementById(tabName).style.display = "block";
    evt.currentTarget.className += " active";
}

// ==========================================
// 2. FILE INPUT VISUALS (Naam dikhana)
// ==========================================
document.querySelectorAll('input[type="file"]').forEach(input => {
    input.addEventListener('change', function(e) {
        var fileName = e.target.files[0] ? e.target.files[0].name : "No file chosen";
        this.nextElementSibling.textContent = ">> SELECTED: " + fileName;
        this.nextElementSibling.style.color = "#0f0";
        // Agar user ne file select ki, toh purana face scan hata do
        if (this.id.includes("keyImage")) {
            capturedBlob = null;
        }
    });
});

// ==========================================
// 3. CAMERA LOGIC (Webcam & Flash)
// ==========================================

async function openCamera(mode) {
    currentMode = mode;
    const modal = document.getElementById('cameraModal');
    const video = document.getElementById('videoFeed');
    
    modal.classList.remove('hidden');
    
    try {
        cameraStream = await navigator.mediaDevices.getUserMedia({ video: true, audio: false });
        video.srcObject = cameraStream;
    } catch (err) {
        alert("ERROR: Camera access denied! Please allow webcam permissions.");
        closeCamera();
    }
}

function closeCamera() {
    const modal = document.getElementById('cameraModal');
    const video = document.getElementById('videoFeed');
    
    // Stop Stream
    if (cameraStream) {
        cameraStream.getTracks().forEach(track => track.stop());
    }
    video.srcObject = null;
    modal.classList.add('hidden');
    
    // Flash off karo agar on tha
    document.getElementById('cameraModal').classList.remove('flash-mode');
    document.getElementById('flashBtn').innerText = "🔦 FLASH: OFF";
    document.getElementById('flashBtn').classList.remove('active');
}

function toggleFlash() {
    const modal = document.getElementById('cameraModal');
    const btn = document.getElementById('flashBtn');
    
    // Toggle class to turn background white
    modal.classList.toggle('flash-mode');
    
    if (modal.classList.contains('flash-mode')) {
        btn.innerText = "🔦 FLASH: ON";
        btn.classList.add('active');
    } else {
        btn.innerText = "🔦 FLASH: OFF";
        btn.classList.remove('active');
    }
}

function capturePhoto() {
    const video = document.getElementById('videoFeed');
    const canvas = document.getElementById('canvas');
    
    // Set canvas dimensions same as video
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    
    // Draw image
    const context = canvas.getContext('2d');
    context.drawImage(video, 0, 0, canvas.width, canvas.height);
    
    // Convert to Blob (File)
    canvas.toBlob(function(blob) {
        capturedBlob = blob; // Save globally
        
        // UI Update
        if (currentMode === 'encrypt') {
            document.getElementById('keyStatusEnc').textContent = ">> [BIOMETRIC DATA CAPTURED]";
            document.getElementById('keyStatusEnc').style.color = "#0ff"; // Cyan for Face ID
            document.getElementById('keyImageEncrypt').value = ""; // Clear file input
        } else {
            document.getElementById('keyStatusDec').textContent = ">> [BIOMETRIC DATA CAPTURED]";
            document.getElementById('keyStatusDec').style.color = "#0ff";
            document.getElementById('keyImageDecrypt').value = "";
        }
        
        closeCamera();
    }, 'image/png');
}

// ==========================================
// 4. FORM LOGIC (Download Key Feature Added)
// ==========================================

// Helper to prepare FormData (File ya Blob attach karna)
function prepareFormData(formElement, keyInputId) {
    const formData = new FormData(formElement);
    const fileInput = document.getElementById(keyInputId);
    
    // Agar user ne camera use kiya hai, aur file input khali hai
    if (capturedBlob && fileInput.files.length === 0) {
        formData.delete('key_image'); // Purana khali entry hatao
        formData.append('key_image', capturedBlob, 'face_id_key.png');
    }
    return formData;
}

// --- ENCRYPT SUBMIT (LOCK) ---
document.getElementById('encryptForm').addEventListener('submit', async function(e) {
    e.preventDefault();
    const btn = document.getElementById('encryptBtn');
    const resultBox = document.getElementById('encryptResult');
    
    // Check: Agar na file hai na camera data
    const keyInput = document.getElementById('keyImageEncrypt');
    if (!capturedBlob && keyInput.files.length === 0) {
        alert("ERROR: Please Upload Key Image OR Scan Face!");
        return;
    }

    const originalText = btn.innerHTML;
    btn.innerHTML = ">> PROCESSING...";
    btn.disabled = true;
    resultBox.classList.add('hidden');

    // Use Helper function
    const formData = prepareFormData(this, 'keyImageEncrypt');

    try {
        const response = await fetch('/encrypt', { method: 'POST', body: formData });

        if (response.ok) {
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            
            // 1. Download LOCKED Image
            const a = document.createElement('a');
            a.href = url;
            a.download = "LOCKED_DATA.png"; 
            document.body.appendChild(a);
            a.click();
            
            // ======================================================
            // 🔥 NEW: Download FACE KEY (Agar Scan kiya tha)
            // ======================================================
            if (capturedBlob && keyInput.files.length === 0) {
                setTimeout(() => {
                    const keyUrl = window.URL.createObjectURL(capturedBlob);
                    const b = document.createElement('a');
                    b.href = keyUrl;
                    b.download = "MY_FACE_KEY.png"; // Yeh dost ko bhejni hai
                    document.body.appendChild(b);
                    b.click();
                    window.URL.revokeObjectURL(keyUrl);
                }, 1000); // 1 second delay taaki browser block na kare
            }
            // ======================================================

            window.URL.revokeObjectURL(url);
            
            resultBox.textContent = ">> SUCCESS! Locked Image Downloaded. (Check for Key download too)";
            resultBox.className = "result-box";
            resultBox.classList.remove('hidden');
        } else {
            const errorData = await response.json();
            throw new Error(errorData.error || "Unknown Error");
        }
    } catch (err) {
        resultBox.textContent = ">> ERROR: " + err.message;
        resultBox.className = "result-box error";
        resultBox.classList.remove('hidden');
    } finally {
        btn.innerHTML = originalText;
        btn.disabled = false;
    }
});

// --- DECRYPT SUBMIT (UNLOCK) ---
document.getElementById('decryptForm').addEventListener('submit', async function(e) {
    e.preventDefault();
    const btn = document.getElementById('decryptBtn');
    const msgBox = document.getElementById('decryptedMessage');
    const resultArea = document.getElementById('decryptResultArea');
    const errorBox = document.getElementById('decryptError');

    const keyInput = document.getElementById('keyImageDecrypt');
    if (!capturedBlob && keyInput.files.length === 0) {
        alert("ERROR: Please Upload Key Image OR Scan Face!");
        return;
    }

    const originalText = btn.innerHTML;
    btn.innerHTML = ">> DECRYPTING...";
    btn.disabled = true;
    resultArea.classList.add('hidden');
    errorBox.classList.add('hidden');
    msgBox.textContent = "";

    const formData = prepareFormData(this, 'keyImageDecrypt');

    try {
        const response = await fetch('/decrypt', { method: 'POST', body: formData });
        const data = await response.json();

        if (response.ok) {
            resultArea.classList.remove('hidden');
            typeWriter(data.message, msgBox);
        } else {
            throw new Error(data.error || "Decryption Failed");
        }
    } catch (err) {
        errorBox.textContent = ">> ACCESS DENIED: " + err.message;
        errorBox.classList.remove('hidden');
    } finally {
        btn.innerHTML = originalText;
        btn.disabled = false;
    }
});

// === 5. TYPING EFFECT ===
function typeWriter(text, element, speed = 30) {
    let i = 0;
    element.textContent = "";
    function type() {
        if (i < text.length) {
            element.textContent += text.charAt(i);
            i++;
            setTimeout(type, speed);
        }
    }
    type();
}