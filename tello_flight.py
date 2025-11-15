import socket
import time

# Tello IP og port
TELLO_IP = "192.168.10.1"
TELLO_PORT = 8889
TELLO_ADDRESS = (TELLO_IP, TELLO_PORT)

# Opret UDP socket
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind(("", 9000))  # lokal port til at modtage svar

def send(cmd, delay=5):
    """Sender kommando til Tello og venter på svar"""
    print(f">> Sender kommando: {cmd}")
    sock.sendto(cmd.encode("utf-8"), TELLO_ADDRESS)

    try:
        response, _ = sock.recvfrom(1024)
        print(f"<< Svar: {response.decode('utf-8')}")
    except socket.timeout:
        print("!! Ingen svar (timeout)")

    #time.sleep(delay)

def main():
    print("Forbinder til Tello ...")
    send("command", 2)
    send("streamoff", 2)       # Stopper videostream
    send("battery?", 2)
    # --- DIN FLYVNING STARTER HER ---
    send("time?", 2)
    send("takeoff", 7)
    send("up 50", 3)           # Flyver 50 cm opad
    send("flip f", 5)          # Flip fremad
    send("flip b", 5)          # Flip fremad
    send("flip l", 5)          # Flip fremad
    send("flip r", 5)          # Flip fremad
    send("flip f", 5)          # Flip fremad
    send("land", 5)            # Lander kontrolleret
    send("time?", 2)
    # --- FLYVNING SLUT ---

    print("Flyvning afsluttet!")
    sock.close()

if __name__ == "__main__":
    main()
