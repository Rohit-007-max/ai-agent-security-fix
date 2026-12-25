"""The Approval Desk web server.  Run it with:  python -m desk

It listens on this computer only (127.0.0.1) and uses nothing outside Python.
Every request runs the real assistant code through desk.core.run_case().
"""

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from assistant import Request, crm

from .core import run_case
from .presets import PRESETS

PAGE = Path(__file__).with_name("index.html")
MAX_BODY = 20000
CASES = {}  # case id -> {"request": Request, "decisions": {action key: bool}}


def view(case_id):
    """Run the case and describe what happened, for the page."""
    case = CASES[case_id]
    request = case["request"]
    result, asked = run_case(request, case["decisions"])
    return {
        "id": case_id,
        "message": request.message,
        "customer_id": request.customer_id,
        "asked": asked,
        "replies": result.replies,
        "lookups": [record["company"] for record in result.lookups],
        "discounts": result.discounts,
        "emails": result.emails,
        "meetings": result.meetings,
        "log": result.log,
    }


class Handler(BaseHTTPRequestHandler):
    def send_json(self, data, status=200):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def read_json(self):
        length = int(self.headers.get("Content-Length", 0))
        if length > MAX_BODY:
            raise ValueError("too big")
        data = json.loads(self.rfile.read(length) or b"{}")
        if not isinstance(data, dict):
            raise ValueError("not an object")
        return data

    def do_GET(self):
        if self.path == "/":
            body = PAGE.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif self.path == "/api/presets":
            self.send_json(PRESETS)
        else:
            self.send_json({"error": "not found"}, 404)

    def do_POST(self):
        try:
            data = self.read_json()
            if self.path == "/api/cases":
                self.create_case(data)
            elif self.path.startswith("/api/cases/") and self.path.endswith("/decide"):
                self.decide(self.path.split("/")[3], data)
            else:
                self.send_json({"error": "not found"}, 404)
        except (ValueError, KeyError):
            self.send_json({"error": "bad request"}, 400)

    def create_case(self, data):
        message = data.get("message")
        customer_id = data.get("customer_id") or None
        if not isinstance(message, str) or len(message) > 5000:
            raise ValueError("bad message")
        if customer_id is not None and customer_id not in crm.ACCOUNTS:
            raise ValueError("unknown customer")
        case_id = str(len(CASES) + 1)
        CASES[case_id] = {"request": Request(message=message, customer_id=customer_id), "decisions": {}}
        self.send_json(view(case_id))

    def decide(self, case_id, data):
        approve = data.get("approve")
        key = data.get("key")
        if case_id not in CASES or not isinstance(approve, bool):
            raise ValueError("bad decision")
        if key not in [item["key"] for item in view(case_id)["asked"]]:
            raise ValueError("no such action")
        CASES[case_id]["decisions"][key] = approve
        self.send_json(view(case_id))

    def log_message(self, format, *args):
        pass  # keep the terminal quiet


def main(port=8000):
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"Approval Desk is running: http://127.0.0.1:{port}  (Ctrl+C to stop)")
    server.serve_forever()
