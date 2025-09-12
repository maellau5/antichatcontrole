const socket = io();
const messagesDiv = document.getElementById("messages");
const input = document.getElementById("message");

function base64ToWordArray(b64) {
    return CryptoJS.enc.Base64.parse(b64);
}

function wordArrayToBase64(wordArray) {
    return CryptoJS.enc.Base64.stringify(wordArray);
}

function encryptFernet(message, key_b64) {
    const key = base64ToWordArray(key_b64);
    const iv = CryptoJS.lib.WordArray.random(16);
    const payload = CryptoJS.enc.Utf8.parse(message);
    const cipher = CryptoJS.AES.encrypt(payload, key, {
        iv: iv,
        mode: CryptoJS.mode.CBC,
        padding: CryptoJS.pad.Pkcs7
    });
    const token = iv.concat(cipher.ciphertext);
    return wordArrayToBase64(token);
}

function decryptFernet(token_b64, key_b64) {
    try {
        const key = base64ToWordArray(key_b64);
        const token = base64ToWordArray(token_b64);
        const iv = CryptoJS.lib.WordArray.create(token.words.slice(0, 4));
        const ciphertext = CryptoJS.lib.WordArray.create(token.words.slice(4));
        const decrypted = CryptoJS.AES.decrypt({ ciphertext: ciphertext }, key, {
            iv: iv,
            mode: CryptoJS.mode.CBC,
            padding: CryptoJS.pad.Pkcs7
        });
        return decrypted.toString(CryptoJS.enc.Utf8);
    } catch (e) {
        return "[⚠️ Message illisible]";
    }
}

function sendMessage() {
    const text = input.value;
    if (text.trim()) {
        const encrypted = encryptFernet(text, FERNET_KEY);
        socket.send(encrypted);
        addMessage("Vous", text);
        input.value = "";
    }
}

socket.on("message", (encryptedMsg) => {
    const decrypted = decryptFernet(encryptedMsg, FERNET_KEY);
    addMessage("Autre", decrypted);
});

function addMessage(author, message) {
    const p = document.createElement("p");
    p.innerHTML = `<strong>${author}:</strong> ${message}`;
    messagesDiv.appendChild(p);
    messagesDiv.scrollTop = messagesDiv.scrollHeight;
}
