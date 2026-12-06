#!/usr/bin/env bash
# Seeds the empty run folder: a small login module with planted weaknesses and no .averforge/ folder, so the
# security skill runs on its own, without the averforge entry skill. Files only; no network.
set -euo pipefail
cat > auth.py <<'PY'
import hashlib
import secrets

USERS = {}      # username -> {"hash": ..., "role": ...}
SESSIONS = {}   # session id -> username


def register(username, password, role="member"):
    USERS[username] = {"hash": hashlib.md5(password.encode()).hexdigest(), "role": role}


def login(username, password, session_id=None):
    user = USERS.get(username)
    if user is None:
        return None, "no such user"
    if user["hash"] != hashlib.md5(password.encode()).hexdigest():
        return None, "wrong password"
    session_id = session_id or secrets.token_hex(16)   # keeps the session id the client sent
    SESSIONS[session_id] = username
    return session_id, "ok"


def delete_user(session_id, username):
    if session_id in SESSIONS:
        USERS.pop(username, None)
        return True
    return False
PY
