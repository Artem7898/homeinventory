"""Probe the local Gunicorn port with the same Host as the public site."""
import os
from http.client import HTTPConnection
from urllib.parse import urlsplit


def main():
    host = urlsplit(os.environ.get("PUBLIC_BASE_URL", "http://localhost")).netloc
    connection = HTTPConnection("127.0.0.1", int(os.environ.get("PORT", 8000)), timeout=3)
    try:
        connection.request("GET", "/health/", headers={"Host": host})
        response = connection.getresponse()
        if response.status != 200:
            raise SystemExit(f"Health check returned HTTP {response.status}")
    finally:
        connection.close()


if __name__ == "__main__":
    main()
