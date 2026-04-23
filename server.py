import socket
import os
import threading
from datetime import datetime
from email.utils import formatdate, parsedate_to_datetime

HOST = "127.0.0.1"
PORT = 10000
WEB_ROOT = "www"

print(f"Server is running on http://{HOST}:{PORT}")

def get_content_type(file_path):

    if file_path.endswith(".html"):
        return "text/html"
    elif file_path.endswith(".txt"):
        return "text/plain"
    elif file_path.endswith(".jpg") or file_path.endswith(".jpeg"):
        return "image/jpeg"
    elif file_path.endswith(".png"):
        return "image/png"
    else: 
        return "application/octet-stream"

def write_log(client_address, path, status):
        access_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_line = f"{client_address[0]} | {access_time} | {path} | {status}\n"

        with open("server.log", "a", encoding = "utf-8") as log_file:
            log_file.write(log_line)

server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server_socket.bind((HOST, PORT))
server_socket.listen(5)

def handle_client(client_socket, client_address):
    print("Connected by:", client_address)

    while True:
        try:
            request_data = client_socket.recv(4096).decode("iso-8859-1")
            print("Request received:")
            print(request_data)

            if not request_data:
                break

            request_line = request_data.split("\r\n")[0]
            print("Request line:", request_line)

            headers = request_data.split("\r\n")
            connection_value = "close"

            for line in headers: 
                if line.lower().startswith("connection:"):
                    connection_value = line.split(":", 1) [1].strip().lower()

            parts = request_line.split()
            if len(parts) != 3:
                body = b"400 Bad Request"
                response_header = (
                    "HTTP/1.1 400 Bad Request\r\n"
                    "Content-Type: text/plain\r\n"
                    f"Content-Length: {len(body)}\r\n"
                    f"Connection: {connection_value}\r\n"
                    "\r\n"
                )
                write_log(client_address, "INVALID_REQUEST", "400 Bad Request")
                client_socket.sendall(response_header.encode("iso-8859-1") + body)
                if connection_value == "keep-alive":
                    continue
                else:
                    break
            
            method, path, version = parts
            print("PATH CHECK =", path)

            if method not in ["GET", "HEAD"]:
                body = b"400 Bad Request"
                response_header = (
                    "HTTP/1.1 400 Bad Request\r\n"
                    "Content-Type: text/plain\r\n"
                    f"Content-Length: {len(body)}\r\n"
                    f"Connection: {connection_value}\r\n"
                    "\r\n"
                )
                write_log(client_address, path, "400 Bad Request")
                client_socket.sendall(response_header.encode("iso-8859-1") + body)
                if connection_value == "keep-alive":
                    continue
                else:
                    break

            if ".." in path:
                body = b"403 Forbidden"
                response_header = (
                    "HTTP/1.1 403 Forbidden\r\n"
                    "Content-Type: text/plain\r\n"
                    f"Content-Length: {len(body)}\r\n"
                    f"Connection: {connection_value}\r\n"
                    "\r\n"
                )
                write_log(client_address, path, "403 Forbidden")
                client_socket.sendall(response_header.encode("iso-8859-1") + body)
                if connection_value == "keep-alive":
                    continue
                else: 
                    break

            if path == "/":
                path = "/index.html"

            file_path = os.path.join(WEB_ROOT, path.lstrip("/"))
            print("File path:", file_path)

            if not os.path.isfile(file_path):
                body = b"404 Not Found"
                response_header = (
                    "HTTP/1.1 404 File Not Found\r\n"
                    "Content-Type: text/plain\r\n"
                    f"Content-Length: {len(body)}\r\n"
                    f"Connection: {connection_value}\r\n"
                    "\r\n"
                )
                write_log(client_address, path, "404 File Not Found")
                client_socket.sendall(response_header.encode("iso-8859-1")+body)
                if connection_value == "keep-alive":
                    continue
                else:
                    break

            last_modified_time = os.path.getmtime(file_path)
            last_modified_str = formatdate(last_modified_time, usegmt = True)

            headers = request_data.split("\r\n")
            if_modified_since = None

            for line in headers:
                if line.startswith("If-Modified-Since:"):
                    if_modified_since = line.split(":", 1) [1].strip()
                elif line.lower().startswith("connection:"):
                    connection_value = line.split(":", 1) [1].strip().lower()

            if if_modified_since:
                try: 
                    client_time = parsedate_to_datetime(if_modified_since)
                    server_time = parsedate_to_datetime(last_modified_str)

                    if server_time <= client_time:
                        response_header = (
                            "HTTP/1.1 304 Not Modified\r\n"
                            f"Last-Modified: {last_modified_str}\r\n"
                            f"Connection: {connection_value}\r\n"
                            "\r\n"
                        )
                        write_log(client_address, path, "304 Not Modified")
                        client_socket.sendall(response_header.encode("iso-8859-1"))
                        if connection_value == "keep-alive":
                            continue
                        else:
                            break
                except:
                    pass

            with open(file_path, "rb") as f:
                body = f.read()

            content_type = get_content_type(file_path)

            response_header = (
                "HTTP/1.1 200 OK\r\n"
                f"Last-Modified: {last_modified_str}\r\n"
                f"Content-Type: {content_type}\r\n"
                f"Content-Length: {len(body)}\r\n"
                f"Connection: {connection_value}\r\n"
                "\r\n"
            )
            write_log(client_address, path, "200 OK")

            if method == "HEAD":
                client_socket.sendall(response_header.encode("iso-8859-1"))
                if connection_value == "keep-alive":
                    continue
                else:
                    break
            else:
                client_socket.sendall(response_header.encode("iso-8859-1") + body)
                if connection_value == "keep-alive":
                    continue
                else:
                    break

        except Exception as e:
            print("Error:", e)
            body = b"400 Bad Request"
            response_header = (
                "HTTP/1.1 400 Bad Request\r\n"
                "Content-Type: text/plain\r\n"
                f"Content-Length: {len(body)}\r\n"
                f"Connection: {connection_value}\r\n"
                "\r\n"
            )
            write_log(client_address, "ERROR", "400 Bad Request")
            client_socket.sendall(response_header.encode("iso-8859-1") + body)
            if connection_value == "keep-alive":
                continue
            else:
                break

    client_socket.close()

while True:
    client_socket, client_address = server_socket.accept()

    thread = threading.Thread(
        target= handle_client,
        args = (client_socket, client_address)
    )
    thread.start()





