import socket
import threading
import sys


def receive_messages(sock):
    """Listen for incoming messages from the server."""
    while True:
        try:
            data = sock.recv(1024)
            if not data:
                print("Disconnected from server.")
                break
            print(data.decode("utf-8"), end="")
        except Exception:
            print("Connection closed.")
            break


def run_client(host="127.0.0.1", port=7777):
    """Start the chat client."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        sock.connect((host, int(port)))
    except Exception as e:
        print(f"Could not connect to server: {e}")
        return

   
    username = input("Enter your username: ").strip()
    sock.sendall(username.encode("utf-8"))

   
    print(f"username: {username}\n")

    
    t = threading.Thread(target=receive_messages, args=(sock,), daemon=True)
    t.start()

    try:
        while True:
            msg = sys.stdin.readline()
            if not msg:
                break
            try:
                sock.sendall(msg.encode("utf-8"))
            except BrokenPipeError:
                print(" Connection to server lost.")
                break
    except KeyboardInterrupt:
        print("\nExiting...")
    finally:
        sock.close()


if __name__ == "__main__":
    host = sys.argv[1] if len(sys.argv) > 1 else "127.0.0.1"
    port = int(sys.argv[2]) if len(sys.argv) > 2 else 7777
    run_client(host, port)
