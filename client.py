""" Client.py - see README.md for details """


#server binds to 0.0.0.0:5555  → listens on ALL interfaces, port 5555
#client connects to 127.0.0.1:5555 → goes to that specific address and port


import socket
import getpass

HOST = "127.0.0.1"  # server IP address (localhost there)
PORT = 5555

def main():
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client.connect((HOST, PORT))
    
    while True:
        message = client.recv(1024).decode()
        if message == "INPUT": 
            response = input()
            client.send(response.encode())
        else:
            print(message)

if __name__ == "__main__":
    main()