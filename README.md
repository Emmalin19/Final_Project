# Final Project - Reaction Time

## Hardware Setup

### Parts List

- 2 x Raspberry Pi
- 1 X Joystick
- 1 x Push button
- 3 x 330Ω Resistors
- 3 x LEDs
- 20 x Wires

## Software

To run the reaction game:

1. Start the server (Player 1). SSH into or open a terminal on Player 1’s Pi and run the file. It waits for Player 2 to connect. 

2. Start the client (Player 2). On Player 2’s Pi, open an SSH terminal and run the file. If the connection fails, the client prints an error and exits. 

3. Choose a menu option (Player 2). 

4. Pick a difficulty (Easy or Hard). 

5. Start a round. Choose Start Game. A 30-seecond round begins 

6. Play (Player 1). When an LED lights up, press the matching joystick direction or button as fast as possible, then release it. 

Correct: The score goes up and the next prompt comes faster (the reaction window shrinks 5%). 

Wrong input or missed prompt: All LEDs flash and a message is sent to Player 2. 

7. Watch live results (Player 2). Live log lines appear in the SSH terminal during the round. 

8. View final stats. When time is up, both players see the score, wrong count, missed count, and the average, fastest, and slowest reaction times. Player 2 returns to the menu. 

9. End the session. Choose End Game on Player 2. The connection closes and the server shut down. 
