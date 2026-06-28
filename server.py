""" Server.py - see README.md for details """

import hashlib
import socket
import random as rd

accounts = {}

HOST = "0.0.0.0"  # listen on all available network interfaces
PORT = 5555       # any number between 1024 and 65535

SYMBOLS = {
    "🍒": {"count": 6, "value": 2},
    "🍋": {"count": 4, "value": 3},
    "🍊": {"count": 3, "value": 4},
    "⭐": {"count": 2, "value": 6},
    "💎": {"count": 1, "value": 10},
}

ROWS = 3
COLS = 3

MAX_LINES = 3
MIN_BET = 1
MAX_BET = 100


def create_account(conn):
    conn.send("Enter your username : ".encode())
    username = conn.recv(1024).decode()
    conn.send("Enter your password : ".encode())
    password = conn.recv(1024).decode()
    hashed_password = hashlib.sha256(password.encode()).hexdigest()
    accounts[username] = hashed_password
    conn.send("Account created successfully!".encode())

def login_account(conn):
    conn.send("Enter your username : ".encode())
    username = conn.recv(1024).decode()
    conn.send("Enter your password : ".encode())
    password = conn.recv(1024).decode()
    hashed_password = hashlib.sha256(password.encode()).hexdigest()
    if username in accounts.keys() and accounts[username] == hashed_password:
        conn.send("Login successful!\n".encode())
        return True
    else:
        conn.send("Invalid username or password.".encode())
        return False

def connection(conn):
    while True:
        conn.send("Enter 1 to create an account, 2 to login, or 0 to exit: ".encode())
        choice = conn.recv(1024).decode()
        if choice == "1":
            create_account(conn)
        elif choice == "2":
            if login_account(conn):
                return True
        elif choice == "0":
            break
        else:
            conn.send("Invalid choice.".encode())
    return False

def deposit(conn):
    while True:
        conn.send("Select the amount you want to deposit : €".encode())
        amount = conn.recv(1024).decode()
        if amount.isdigit():
            amount = int(amount)
            if amount > 0:
                break
            else:
                conn.send("The amount has to be positive.".encode())
        else:
            conn.send("The amount must be a number.".encode())
    return amount


def get_number_of_lines(conn): #The player chooses how many lines to bet on
    while True: #The number of lines has to be valid
        conn.send(f"Select the number of lines you want to bet on (1 - {MAX_LINES}): ".encode())
        lines = conn.recv(1024).decode()
        if lines.isdigit(): #The number of lines must be a number
            lines = int(lines)
            if 1 <= lines <= MAX_LINES:  #The number of lines has to be within the valid range
                break
            else:
                conn.send(f"The number of lines has to be between 1 and {MAX_LINES}".encode())
        else:
            conn.send("The number of lines must be a number".encode())
    return lines

def get_bet(conn): #The player chooses the amount he wants to bet on
    while True: #The bet has to be valid
        conn.send(f"What would you like to bet on each line? ({MIN_BET} - {MAX_BET}): ".encode())
        bet = conn.recv(1024).decode()
        if bet.isdigit(): #The bet must be a number
            bet = int(bet)
            if MIN_BET <= bet <= MAX_BET:  #The bet has to be within the valid range
                break
            else:
                conn.send(f"The bet has to be between {MIN_BET} and {MAX_BET}".encode())
        else:
            conn.send("The bet must be a number".encode())
    return bet

def all_symbols():
    all_symbols = []
    for symbol, symbol_info in SYMBOLS.items():
        for _ in range(symbol_info["count"]):
            all_symbols.append(symbol)
    return all_symbols

def generate_grid(symbols):
    """
    Generates a 3x3 grid, fills it with symbols, rarer symbols appear less often
    """
    grid = []
    for _ in range(ROWS):
        row = []
        for _ in range(COLS):
            cell = rd.choice(symbols)
            row.append(cell)
            symbols.remove(cell)
        grid.append(row)
    return grid

def check_winnings(grid, bet, number_of_line):
    winnings = 0
    for i in range(number_of_line):
        row = grid[i]
        if row[0] == row[1] == row[2]:
            winnings += SYMBOLS[row[0]]["value"] * bet
    return winnings

def spin(bet, number_of_line):
    """
    Takes the player's bet and number of lines as parameters.
    Runs the slot machine logic and returns the grid and winnings.
    """
    symbols = all_symbols()
    grid = generate_grid(symbols)
    winnings = check_winnings(grid, bet, number_of_line)
    return grid, winnings

def main():
    """
    Creates the server socket, handles the login system, and then runs the game loop.
    
    Three phases:
    - Setup: get the server ready and wait for someone to connect
    - Authentication: handle player login
    - Game loop: keep playing until the player quits or runs out of money
    """
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((HOST, PORT))
    server.listen(1)
    print(f"Server started on {HOST}:{PORT}, waiting for connection...")
    conn, addr = server.accept()
    print(f"Client connected from {addr}")
    logged_in = connection(conn)
    if logged_in:
        balance = deposit(conn) 
        while True:
            conn.send(f"Current balance is €{balance}".encode())
            conn.send("Press enter to play (q to quit).".encode())
            answer = conn.recv(1024).decode()
            if answer == "q":
                break
            lines = get_number_of_lines(conn)
            while True: #Keep asking until the bet is within the user's balance
                bet = get_bet(conn)
                total_bet = bet * lines

                if total_bet > balance:
                    conn.send(f"Your current balance is {balance}€, you don't have enough money to bet {total_bet}".encode())
                else:
                    break
                
            conn.send(f"You are betting {bet}€ on {lines} lines. Total bet is equal to: {total_bet}€".encode())
            grid, winnings = spin(bet, lines)
            conn.send(str(grid).encode())
            conn.send(f"You won €{winnings}".encode())
            balance = balance - total_bet + winnings
            if balance <= 0:
                conn.send("Game over.".encode())
                break
    conn.close()


if __name__ == "__main__":
    main()
