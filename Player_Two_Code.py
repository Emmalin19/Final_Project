#Player 2 Code
#Final Project
#Authors: Peyton Anderson, Emmalin Sisa-At, Niko Diaz
#Player 2 is the control station: pick Easy or Hard, start a round on
#Player 1, and watch the results come in.


import socket    #lets the two Pis talk over Wi-Fi
import time      #for delays

PLAYER1_IP = "10.133.0.138"   #player 1 ip
PORT = 5000                    #match the port in Player 1's code


EASY_WINDOW = 1.0    #seconds Player 1 gets to react in Easy mode
HARD_WINDOW = 0.4    #seconds Player 1 gets to react in Hard mode

def connect_to_player1():
    #keep trying until Player 1's code is running and accepts the connection
    print("Connecting to Player 1 at " + PLAYER1_IP + "...")
    while True:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            s.connect((PLAYER1_IP, PORT))
            print("Connected to Player 1!")
            return s
        except Exception as e:
            print(f"Can't reach Player 1 yet ({e}). Trying again in 2 seconds...")
            s.close()
            time.sleep(2)


def send_to_player1(text):
    #send one line of text to Player 1
    s.send((text + "\n").encode())


def watch_round():
    #print everything Player 1 sends until it says DONE.
    #returns False if Player 1 disconnected.
    leftover = ""   #holds a message that arrived only partly
    while True:
        data = s.recv(1024)   #wait for data from Player 1

        if not data:
            print("Player 1 disconnected.")
            return False

        #several messages can arrive together, so split them on new lines
        leftover = leftover + data.decode()
        lines = leftover.split("\n")
        leftover = lines[-1]    #the last piece may not be finished yet

        for i in range(len(lines) - 1):
            line = lines[i]
            if line == "DONE":
                return True     #round is finished
            print(line)


def show_menu():
    print("")
    print("===== REACTION ARENA - PLAYER 2 =====")
    print("1 = Start a round (Easy)")
    print("2 = Start a round (Hard)")
    print("3 = Quit")

s = connect_to_player1()

try:
    while True:
        show_menu()
        choice = input("Choose 1, 2, or 3: ").strip()

        if choice == "1":
            #message looks like "START,1.0"
            send_to_player1("START," + str(EASY_WINDOW))
            if not watch_round():
                break

        elif choice == "2":
            send_to_player1("START," + str(HARD_WINDOW))
            if not watch_round():
                break

        elif choice == "3":
            send_to_player1("END")   #tells Player 1 to stop too
            print("Game over. Thanks for playing!")
            break

        else:
            print("Please type 1, 2, or 3.")

except KeyboardInterrupt:
    print("Program terminated by user.")

finally:
    s.close()
    print("Goodbye!")
