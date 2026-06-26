import argparse
import socket
import threading


def forward(src, dst):
    try:
        while True:
            data = src.recv(65536)
            if not data:
                break
            dst.sendall(data)
    except OSError:
        pass
    finally:
        try:
            dst.shutdown(socket.SHUT_WR)
        except OSError:
            pass
        try:
            src.shutdown(socket.SHUT_RD)
        except OSError:
            pass


def handle(client, target_host, target_port):
    try:
        target = socket.create_connection((target_host, target_port))
    except OSError:
        client.close()
        return

    threading.Thread(target=forward, args=(client, target), daemon=True).start()
    threading.Thread(target=forward, args=(target, client), daemon=True).start()


def parse_args():
    parser = argparse.ArgumentParser(description="Forward an IPv6 listener to a local IPv4 service.")
    parser.add_argument("--listen-host", default="::")
    parser.add_argument("--listen-port", type=int, default=9005)
    parser.add_argument("--target-host", default="127.0.0.1")
    parser.add_argument("--target-port", type=int, default=7860)
    return parser.parse_args()


def main():
    args = parse_args()
    server = socket.socket(socket.AF_INET6, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((args.listen_host, args.listen_port))
    server.listen(128)

    print(
        f"proxy listening on http://[{args.listen_host}]:{args.listen_port} "
        f"-> http://{args.target_host}:{args.target_port}"
    )

    try:
        while True:
            client, _ = server.accept()
            threading.Thread(
                target=handle,
                args=(client, args.target_host, args.target_port),
                daemon=True,
            ).start()
    except KeyboardInterrupt:
        print("\nproxy stopped")


if __name__ == "__main__":
    main()
