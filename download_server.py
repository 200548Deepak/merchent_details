from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path

HOST = "0.0.0.0"
PORT = 8000

BASE_DIR = Path(__file__).resolve().parent

ALLOWED_FILES = {
    "binance_merch.db",
    "merch_details.db"
}


class DownloadHandler(BaseHTTPRequestHandler):

    def do_GET(self):
        filename = self.path.lstrip("/").split("?")[0]

        # Only allow the two database files
        if filename not in ALLOWED_FILES:
            self.send_response(404)
            self.send_header("Content-Type", "text/plain")
            self.end_headers()
            self.wfile.write(b"File not found")
            return

        file_path = BASE_DIR / filename

        if not file_path.exists():
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b"Database file does not exist")
            return

        try:
            file_size = file_path.stat().st_size

            self.send_response(200)
            self.send_header(
                "Content-Type",
                "application/octet-stream"
            )
            self.send_header(
                "Content-Disposition",
                f'attachment; filename="{filename}"'
            )
            self.send_header("Content-Length", str(file_size))
            self.end_headers()

            with open(file_path, "rb") as file:
                while chunk := file.read(1024 * 1024):
                    self.wfile.write(chunk)

            print(f"Downloaded: {filename}")

        except BrokenPipeError:
            print(f"Download interrupted: {filename}")


if __name__ == "__main__":
    server = HTTPServer((HOST, PORT), DownloadHandler)

    print("=" * 50)
    print("Database Download Server Started")
    print("=" * 50)
    print("Download links:")
    print("http://43.204.219.117:8000/binance_merch.db")
    print("http://43.204.219.117:8000/merch_details.db")
    print("=" * 50)

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
        server.server_close()
