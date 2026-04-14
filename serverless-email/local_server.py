"""
Local development server that simulates the AWS Lambda + API Gateway
behavior for the HMS Email Microservice.

Run with:  python local_server.py
Listens on: http://localhost:3000/dev/send-email
"""

import json
import sys
import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from handler import send_email  # Import our Lambda function directly

HOST = "localhost"
PORT = 3000
PATH = "/dev/send-email"


class LambdaSimulator(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        # Custom clean logging
        print(f"[LOCAL SERVER] {self.address_string()} - {format % args}", flush=True)

    def do_POST(self):
        if self.path != PATH:
            self._send(404, {"message": "Not Found"})
            return

        content_length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_length).decode("utf-8")

        # Simulate API Gateway event
        event = {"body": body, "httpMethod": "POST", "path": PATH}

        try:
            result = send_email(event, {})
            status_code = result.get("statusCode", 200)
            response_body = result.get("body", "{}")
            self._send(status_code, json.loads(response_body))
        except Exception as e:
            print(f"[LOCAL SERVER ERROR] {e}")
            self._send(500, {"message": "Internal server error"})

    def _send(self, status_code, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", len(body))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    server = ThreadingHTTPServer((HOST, PORT), LambdaSimulator)
    print("")
    print("  ================================================")
    print("   HMS Email Microservice (Local Simulation)")
    print(f"   Listening : http://{HOST}:{PORT}{PATH}")
    print("   Simulates : AWS Lambda + API Gateway")
    print("  ================================================")
    print("")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[LOCAL SERVER] Shutting down.")
        server.server_close()
