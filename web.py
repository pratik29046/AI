"""Open our offline agent as a web page: python web.py

It runs only on this computer. Nothing is sent to the internet.
"""
import sys
import webbrowser

from order_helper.web import make_server


def main():
    try:
        server = make_server(8000)
    except OSError:
        sys.exit("Port 8000 is already in use. Close the other program and try again.")
    address = f"http://127.0.0.1:{server.server_port}"
    print(f"Open {address}\nPress Ctrl+C to stop.")
    webbrowser.open(address)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
