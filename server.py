import socket
import threading
import datetime

clients = {}  
clients_lock = threading.Lock()


def broadcast(message, source_sock=None):
    """Send a message to all connected clients except the source_sock."""
    with clients_lock:
        to_remove = []
        for sock in list(clients.keys()):
            if sock is source_sock:
                continue
            try:
                sock.sendall(message.encode("utf-8"))
            except Exception:
                to_remove.append(sock)

        for r in to_remove:
            remove_client(r)


def remove_client(sock):
    """Remove a client from the chat."""
    with clients_lock:
        uname = clients.pop(sock, None)
    try:
        sock.close()
    except Exception:
        pass
    if uname:
        ts = datetime.datetime.now().strftime("%H:%M:%S")
        broadcast(f"[{ts}] * {uname} left the chat.\n")
        print(f"{uname} disconnected")


def handle_client(sock, addr):
    """Handle communication with a single client."""
    try:
       
        username = sock.recv(1024).decode("utf-8").strip()
        if not username:
            username = f"{addr[0]}:{addr[1]}"

        with clients_lock:
            clients[sock] = username

        ts = datetime.datetime.now().strftime("%H:%M:%S")
        broadcast(f"[{ts}] * {username} joined the chat.\n", source_sock=None)
        print(f"{username} connected from {addr}")

        while True:
            data = sock.recv(1024)
            if not data:
                break
            msg = data.decode("utf-8")
            ts = datetime.datetime.now().strftime("%H:%M:%S")
            broadcast(f"[{ts}] {username}: {msg}", source_sock=sock)

    except Exception as e:
        print(f"Error with {addr}: {e}")
    finally:
        remove_client(sock)


def run_server(host="0.0.0.0", port=7777):
    """Start the chat server."""
    server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_sock.bind((host, port))
    server_sock.listen(5)
    print(f"Server listening on {host}:{port}")

    try:
        while True:
            client_sock, addr = server_sock.accept()
            t = threading.Thread(target=handle_client, args=(client_sock, addr), daemon=True)
            t.start()
    except KeyboardInterrupt:
        print("\nServer shutting down...")
    finally:
        server_sock.close()


if __name__ == "__main__":
    run_server()
