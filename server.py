#!/usr/bin/env python3
"""
Vector Messenger - Central Server
----------------------------------
Deploy this to Render.com (free tier).
Both PCs connect to this server to send/receive messages.

Setup on Render:
  1. Create new Web Service
  2. Paste this file
  3. Build command: pip install flask
  4. Start command: python server.py
"""

from flask import Flask, request, jsonify
import time
import os

app = Flask(__name__)

# In-memory message store: { "vector_name": [ {msg}, ... ] }
# Messages are deleted after being read (like a queue)
inbox = {}

SECRET = os.environ.get("VECTOR_SECRET", "changeme123")  # set this in Render env vars


def auth(req):
    return req.headers.get("X-Secret") == SECRET


# ── POST /send ────────────────────────────────────────────────────────────────
@app.route("/send", methods=["POST"])
def send():
    if not auth(request):
        return jsonify({"error": "unauthorized"}), 401

    data = request.json
    to   = data.get("to")       # recipient vector name e.g. "hayes"
    frm  = data.get("from")     # sender name e.g. "friend"
    msg  = data.get("message")  # the text message

    if not all([to, frm, msg]):
        return jsonify({"error": "missing fields: to, from, message"}), 400

    if to not in inbox:
        inbox[to] = []

    inbox[to].append({
        "from":      frm,
        "message":   msg,
        "timestamp": time.time(),
        "id":        f"{time.time():.6f}"
    })

    print(f"[MSG] {frm} -> {to}: {msg}")
    return jsonify({"status": "sent"}), 200


# ── GET /poll ─────────────────────────────────────────────────────────────────
@app.route("/poll", methods=["GET"])
def poll():
    if not auth(request):
        return jsonify({"error": "unauthorized"}), 401

    name = request.args.get("name")   # which inbox to check
    if not name:
        return jsonify({"error": "missing name param"}), 400

    messages = inbox.pop(name, [])    # grab and clear
    return jsonify({"messages": messages}), 200


# ── GET /ping ─────────────────────────────────────────────────────────────────
@app.route("/ping", methods=["GET"])
def ping():
    return jsonify({"status": "online", "inboxes": list(inbox.keys())}), 200


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print(f"Vector Messenger Server running on port {port}")
    app.run(host="0.0.0.0", port=port)
