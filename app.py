import eventlet
eventlet.monkey_patch()

import os
from flask import Flask, render_template
from flask_socketio import SocketIO, send
from cryptography.fernet import Fernet

app = Flask(__name__)
app.config['SECRET_KEY'] = 'chatsecretkey'

# Initialise SocketIO avec eventlet
socketio = SocketIO(app, cors_allowed_origins="*")

KEY_FILE = "key.key"

# Génère la clé Fernet si elle n'existe pas
if not os.path.exists(KEY_FILE):
    key = Fernet.generate_key()
    with open(KEY_FILE, "wb") as f:
        f.write(key)
else:
    with open(KEY_FILE, "rb") as f:
        key = f.read()

@app.route("/")
def index():
    # Injecte la clé Fernet dans la page HTML (en base64)
    return render_template("index.html", fernet_key=key.decode())

@socketio.on("message")
def handle_message(encrypted_msg):
    print("🔐 Message reçu (chiffré) :", encrypted_msg)
    # Envoi à tous les clients (broadcast)
    send(encrypted_msg, broadcast=True)

if __name__ == "__main__":
    # Utilise eventlet comme serveur WSGI
    socketio.run(app, host="0.0.0.0", port=5000)
