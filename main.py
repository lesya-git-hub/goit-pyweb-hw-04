from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs
from pathlib import Path
from datetime import datetime
import socket
import threading
import json


BASE_DIR = Path(__file__).parent
STORAGE_DIR = BASE_DIR / "storage"
DATA_FILE = STORAGE_DIR / "data.json"

HTTP_HOST = "0.0.0.0"
HTTP_PORT = 3000

SOCKET_HOST = "127.0.0.1"
SOCKET_PORT = 5000


def ensure_storage():
    STORAGE_DIR.mkdir(exist_ok=True)

    if not DATA_FILE.exists():
        with open(DATA_FILE, "w", encoding="utf-8") as file:
            json.dump({}, file)


def send_data_to_socket(data: dict):
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        message = json.dumps(data).encode("utf-8")
        sock.sendto(message, (SOCKET_HOST, SOCKET_PORT))


def save_data_from_socket(data: dict):
    ensure_storage()

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            storage_data = json.load(file)
    except json.JSONDecodeError:
        storage_data = {}

    storage_data[str(datetime.now())] = data

    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(storage_data, file, ensure_ascii=False, indent=4)


def run_socket_server():
    ensure_storage()

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind((SOCKET_HOST, SOCKET_PORT))

    print(f"Socket server is running on port {SOCKET_PORT}")

    while True:
        data, address = sock.recvfrom(1024)
        print(f"Received data from {address}")

        try:
            decoded_data = json.loads(data.decode("utf-8"))
            save_data_from_socket(decoded_data)
        except json.JSONDecodeError:
            print("Invalid JSON received")


class WebHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        routes = {
            "/": "index.html",
            "/message": "message.html",
            "/style.css": "style.css",
            "/logo.png": "logo.png",
        }

        file_name = routes.get(self.path)

        if file_name:
            self.send_static_file(file_name)
        else:
            self.send_error_page()

    def do_POST(self):
        if self.path == "/message":
            content_length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(content_length).decode("utf-8")

            parsed_data = parse_qs(body)

            data = {
                "username": parsed_data.get("username", [""])[0],
                "message": parsed_data.get("message", [""])[0],
            }

            send_data_to_socket(data)

            self.send_response(302)
            self.send_header("Location", "/")
            self.end_headers()
        else:
            self.send_error_page()

    def send_static_file(self, file_name):
        file_path = BASE_DIR / file_name

        if not file_path.exists():
            self.send_error_page()
            return

        content_type = self.get_content_type(file_name)

        self.send_response(200)
        self.send_header("Content-type", content_type)
        self.end_headers()

        mode = "rb" if file_name.endswith(".png") else "r"

        if mode == "rb":
            with open(file_path, mode) as file:
                self.wfile.write(file.read())
        else:
            with open(file_path, mode, encoding="utf-8") as file:
                self.wfile.write(file.read().encode("utf-8"))

    def send_error_page(self):
        file_path = BASE_DIR / "error.html"

        self.send_response(404)
        self.send_header("Content-type", "text/html")
        self.end_headers()

        with open(file_path, "r", encoding="utf-8") as file:
            self.wfile.write(file.read().encode("utf-8"))

    @staticmethod
    def get_content_type(file_name):
        if file_name.endswith(".html"):
            return "text/html"
        if file_name.endswith(".css"):
            return "text/css"
        if file_name.endswith(".png"):
            return "image/png"
        return "text/plain"


def run_http_server():
    server = HTTPServer((HTTP_HOST, HTTP_PORT), WebHandler)
    print(f"HTTP server is running on port {HTTP_PORT}")
    server.serve_forever()


if __name__ == "__main__":
    ensure_storage()

    socket_thread = threading.Thread(target=run_socket_server, daemon=True)
    http_thread = threading.Thread(target=run_http_server, daemon=True)

    socket_thread.start()
    http_thread.start()

    socket_thread.join()
    http_thread.join()