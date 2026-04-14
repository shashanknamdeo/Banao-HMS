from http.server import HTTPServer, BaseHTTPRequestHandler
import json
from datetime import datetime

class MockEmailHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)
        data = json.loads(post_data.decode('utf-8'))

        # Professional Simulation Aesthetics
        print(f"\n📨 Incoming '{data.get('template')}' request for: {data.get('to')}")
        print("⚡ Processing in microservice queue...")
        import time
        time.sleep(0.8) # Simulate network/processing delay
        
        print("="*50)
        print(" 📧 NEW EMAIL DISPATCHED SUCCESSFULLY")
        print("="*50)
        print(f"Time:    {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"To:      {data.get('to')}")
        print(f"Subject: {data.get('subject')}")
        print(f"Status:  ✅ DELIVERED")
        print("-"*50)
        print("PAYLOAD SUMMARY:")
        context = data.get('context', {})
        for key, value in context.items():
            print(f"  > {key.replace('_', ' ').capitalize()}: {value}")
        print("="*50 + "\n")

        # Send successful response back to HMS Backend
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        response = {"status": "success", "message": "Email queued for delivery"}
        self.wfile.write(json.dumps(response).encode('utf-8'))

def run_service(port=3000):
    server_address = ('', port)
    httpd = HTTPServer(server_address, MockEmailHandler)
    print(f"\n🚀 Mock Email Microservice started on port {port}...")
    print("Waiting for booking notifications from Mini HMS...\n")
    httpd.serve_forever()

if __name__ == "__main__":
    run_service()
