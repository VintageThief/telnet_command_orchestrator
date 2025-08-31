import socket
import threading

HOST = '0.0.0.0'
PORT = 23
USERNAME = 'testuser'
PASSWORD = 'testpass'

def handle_client(conn, addr):
    print(f"Подключение от {addr}")
    try:
        conn.send(b"login: ")
        user = conn.recv(1024).decode().strip()

        conn.send(b"Password: ")
        pwd = conn.recv(1024).decode().strip()

        if user != USERNAME or pwd != PASSWORD:
            conn.send(b"Login failed\n")
            conn.close()
            return

        conn.send(b"Welcome! Type commands (e.g. ls, echo hello, exit)\n")
        conn.send(b"$ ")

        buffer = ""
        while True:
            data = conn.recv(1).decode('utf-8', errors='ignore')
            if not data:
                break

            if data == '\r' or data == '\n':
                buffer = buffer.strip()
                if buffer:
                    print(f"Команда от {addr}: {buffer}")

                    # Эмулируем ответ
                    if buffer == "exit":
                        conn.send(b"Bye!\n")
                        break
                    elif buffer.startswith("echo "):
                        response = buffer[5:] + "\n"
                        conn.send(response.encode())
                    elif buffer == "ls":
                        conn.send(b"file1.txt  file2.conf  dir/\n")
                    elif buffer == "pwd":
                        conn.send(b"/home/testuser\n")
                    elif buffer == "whoami":
                        conn.send(b"testuser\n")
                    else:
                        conn.send(b"Command not found\n")
                buffer = ""
                conn.send(b"$ ")
            else:
                buffer += data
                # Эхо
                conn.send(data.encode())

    except Exception as e:
        print(f"Ошибка с {addr}: {e}")
    finally:
        conn.close()

def main():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen(5)
    print(f"Telnet-тестовый сервер слушает на {HOST}:{PORT}...")

    try:
        while True:
            conn, addr = server.accept()
            thread = threading.Thread(target=handle_client, args=(conn, addr))
            thread.start()
    except KeyboardInterrupt:
        print("\nСервер остановлен.")
    finally:
        server.close()

if __name__ == "__main__":
    main()