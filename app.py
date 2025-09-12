import eventlet
eventlet.monkey_patch()

import os
from flask import Flask, render_template
from flask_socketio import SocketIO, send
from cryptography.fernet import Fernet

app = Flask(__name__)
app.config['SECRET_KEY'] = 'supersecretkey'
socketio = SocketIO(app, cors_allowed_origins="*")

KEY_FILE = "key.key"

# Générer la clé si elle n'existe pas
if not os.path.exists(KEY_FILE):
    key = Fernet.generate_key()
    with open(KEY_FILE, "wb") as f:
        f.write(key)
else:
    with open(KEY_FILE, "rb") as f:
        key = f.read()

# Fournir la clé au client via Jinja2
@app.route("/")
def index():
    return render_template("index.html", fernet_key=key.decode())

# Gestion des messages
@socketio.on("message")
def handle_message(msg):
    print("Message reçu (chiffré) :", msg)
    send(msg, broadcast=True)

if __name__ == "__main__":
    socketio.run(app, host="0.0.0.0", port=5000, debug=True)

