#Player 1 Code
#Final Project
#Authors: Peyton Anderson, Emmalin Sisa-At, Niko Diaz

from gpiozero import LED, Button
from gpiozero import MCP3008
#Analog joystick info source:
#https://gpiozero.readthedocs.io/en/stable/api_spi.html#gpiozero.MCP3008
import socket
import time
import random

#3 player prompts
names = ["DOWN", "BUTTON", "BOTH"]

#Green LED(22) - joystick down
#Yellow LED(27) - press button
#Red LED(17) - do both actions at the same time
leds = [LED(22), LED(27), LED(17)]

button = Button(23)

#0.0 to 1.0 values
joystick_x = MCP3008(channel=0)

#joystick value that counts as input
DOWN_LIMIT = 0.8

#time between actions
COMBO_TIME = 0.2

#30 second round
ROUND_TIME = 30

#reaction time window
reaction_window = 1.0

def turn_off_all_leds():
    #turn every LED off
    for led in leds:
        led.off()


def flash_all_leds():
    #flash all LEDs 3 times, this is for wrong or missed answers
    for i in range(3):
        for led in leds:
            led.on()
        time.sleep(0.1)
        turn_off_all_leds()
        time.sleep(0.1)


def joystick_DOWN():
    #true when joystick pushed down
    return joystick_x.value > DOWN_LIMIT


def read_input():
    #reads what the player is doing
    DOWN = joystick_DOWN()
    pressed = button.is_pressed
    if DOWN and pressed:
        #both actions
        return 2
    if DOWN:
        #just down
        return 0
    if pressed:
        #button
        return 1
    return -1


def send_to_player2(text):
    #sends message to player 2
    print(text)
    connection.send((text + "\n").encode())


def wait_for_release():
    #waiting for button to be released
    while read_input() != -1:
        time.sleep(0.01)


def play_round(window):
    #starting values
    score = 0
    wrong = 0
    missed = 0
    #list of reaction times
    reaction_times = []

    send_to_player2("ROUND STARTED! You have 30 seconds.")
    time.sleep(1)

    round_start = time.time()

    #keep going until 30 seconds have passed
    while time.time() - round_start < ROUND_TIME:

        #random.uniform is used to pick a random time to wait before the next prompt comes up
        # https://docs.python.org/3/library/random.html#random.uniform
        time.sleep(random.uniform(0.5, 1.2))

        #random.randint used to pick a random LED to light up
        #https://docs.python.org/3/library/random.html#random.randint
        choice = random.randint(0, len(names) - 1)
        leds[choice].on()

        #start the reaction timer
        prompt_start = time.time()
        pressed = -1

        #wait for player action
        while time.time() - prompt_start < window and pressed == -1:
            pressed = read_input()
            time.sleep(0.001)

        #calculate the time of reaction in milliseconds
        reaction_ms = (time.time() - prompt_start) * 1000

        #small buffer for checking concurrent inputs
        combo_start = time.time()
        while pressed != -1 and pressed != 2 and time.time() - combo_start < COMBO_TIME:
            if read_input() == 2:
                pressed = 2
            time.sleep(0.001)

        #turn the LEDs off
        turn_off_all_leds()

        #check what happened to the player
        if pressed == -1:
            #player ran out of time
            missed = missed + 1
            send_to_player2("MISSED - the prompt was " + names[choice])
            flash_all_leds()

        elif pressed == choice:
            #correct answer adds to score
            score = score + 1
            reaction_times.append(reaction_ms)
            #next prompt gets faster
            window = window * 0.95
            if window < 0.4:
                #no faster than this ms value (400)
                window = 0.4
            send_to_player2("CORRECT - " + names[choice] + " in "
                            + str(int(reaction_ms)) + " ms | Score: " + str(score))

        else:
            #wrong input
            wrong = wrong + 1
            send_to_player2("WRONG - you pressed " + names[pressed]
                            + " but the prompt was " + names[choice])
            flash_all_leds()

        #wait for the player to let go before the next prompt
        wait_for_release()

    #show stats of final round
    send_to_player2("")
    send_to_player2("ROUND OVER")
    send_to_player2("Final Score: " + str(score))
    send_to_player2("Wrong inputs: " + str(wrong))
    send_to_player2("Missed: " + str(missed))

    if len(reaction_times) > 0:
        average = sum(reaction_times) / len(reaction_times)
        send_to_player2("Average reaction: " + str(int(average)) + " ms")
        #Sources for min and max:
        #https://docs.python.org/3/library/functions.html#min
        #https://docs.python.org/3/library/functions.html#max
        send_to_player2("Fastest reaction: " + str(int(min(reaction_times))) + " ms")
        send_to_player2("Slowest reaction: " + str(int(max(reaction_times))) + " ms")
    else:
        send_to_player2("No correct reactions this round.")

    send_to_player2("======================")
    send_to_player2("DONE")

#match the port in p2 code
PORT = 5000

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
#listening on pi 1
server.bind(("0.0.0.0", PORT))
server.listen(1)

print("Waiting for Player 2 to connect...")
connection, address = server.accept()
print("Player 2 connected")


while True:
    #wait for a message here
    data = connection.recv(1024)

    #if no data, disconnect player 2
    if not data:
        print("Player 2 disconnected.")
        break
    #turns bytes from data into text
    message = data.decode().strip()
    print("Received:", message)

    if message.startswith("START"):
        #message looks like "START,1.0"
        reaction_window = float(message.split(",")[1])
        play_round(reaction_window)

    elif message == "DIFFICULTY,EASY":
        reaction_window = 1.0
        print("Easy mode set")

    elif message == "DIFFICULTY,HARD":
        reaction_window = 0.4
        print("Hard mode set")

    elif message == "END":
        print("Game ended by Player 2.")
        break


turn_off_all_leds()
connection.close()
server.close()
print("Goodbye!")
