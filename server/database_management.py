# This tool aims to replace the old "create_account.py" with improved intigration with the 2nd edition holder/account system.
from auth import generate_id, hash_pin
from input_validation import get_valid_input
from terminal import clear_terminal
import sqlite3
import config

BLOCK = "==============================================================="
TITLE = "GLOBAL BANK OF WOMPERLAND DATABASE ENTRY MANAGEMENT TOOL V1.0.0"
HEADER= "                           MAIN MENU                           "
def reset_terminal():
    clear_terminal()
    print(BLOCK)
    print(TITLE)
    print(HEADER)
    print(BLOCK)
    print("")

def get_db():
    conn = sqlite3.connect(config.DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def get_cursor():
    conn = sqlite3.connect(config.DATABASE)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    return cursor

def create_holder(id, title, pin):
    db = get_db()

    db.execute(
        """
        INSERT INTO holders
        (
            id,
            title,
            pin_hash
        )
        VALUES (?, ?, ?)
        """,
        (
            id,
            title,
            hash_pin(str(pin)),
        )
    )
    db.commit()

def create_admin(id, pin):
    db = get_db()

    db.execute(
        """
        INSERT INTO admins
        (
            id,
            pin_hash
        )
        VALUES (?, ?)
        """,
        (
            id,
            hash_pin(str(pin)),
        )
    )
    db.commit()

def create_account(id, holder_id, title, balance):
    db = get_db()

    holder = db.execute(
            """
            SELECT title
            FROM holders
            WHERE id = ?
            """,
            (holder_id,)
        ).fetchone()

    if not holder:
        return(404)

    db.execute(
        """
        INSERT INTO accounts
        (
            id,
            holder_id,
            title,
            balance
        )
        VALUES (?, ?, ?, ?)
        """,
        (
            id,
            holder_id,
            title,
            balance
        )
    )
    db.commit()

def admin_creation_wizard():
    HEADER = "                     ADMIN CREATION WIZARD                     "
    reset_terminal()
    print("\nWould you like to auto-generate an admin ID? [Y/N]\n")
    chosen_option = get_valid_input(["Y", "N"], "> ")
    admin_id = ""
    if chosen_option == "Y":
        while True:
            admin_id = generate_id()
            cursor = get_cursor()
            
            cursor.execute("SELECT id FROM admins")
            ids = [row[0] for row in cursor.fetchall()]
            if not admin_id in ids:
                break
    else:
        reset_terminal()
        print("\nPlease enter an admin ID (WARNING! Manual entry does NOT have input validation!!!)\n")
        admin_id = input("> ")
    reset_terminal()
    print(f"\nAdmin ID chosen: {admin_id}\n")
    print(f"Please enter the PIN for admin {admin_id} (It is reccomended to make the pin 6 digits long)")
    admin_pin = input("> ")
    reset_terminal()
    print(f"Admin ID: {admin_id}")
    print(f"Admin PIN: {admin_pin}")
    create_admin(admin_id, admin_pin)
    print("\nAdmin account created sucessfully! Press enter to return to main menu")
    input()

def holder_creation_wizard():
    HEADER = "                    HOLDER CREATION WIZARD                     "
    reset_terminal()
    print("\nWould you like to auto-generate a holder ID? [Y/N]\n")
    chosen_option = get_valid_input(["Y", "N"], "> ")
    holder_id = ""
    if chosen_option == "Y":
        while True:
            holder_id = generate_id()
            cursor = get_cursor()
            
            cursor.execute("SELECT id FROM holders")
            ids = [row[0] for row in cursor.fetchall()]
            if not holder_id in ids:
                break
    else:
        reset_terminal()
        print("\nPlease enter a holder ID (WARNING! Manual entry does NOT have input validation!!!)\n")
        holder_id = input("> ")
    reset_terminal()
    print(f"\nHolder ID chosen: {holder_id}\n")
    print(f"Please enter the title for holder {holder_id} (It is reccomended to make the title the full name of the holder)")
    holder_title = input("> ")
    reset_terminal()
    print(f"\nholder title chosen: {holder_title}\n")
    print(f"Please enter the PIN for holder {holder_id} (It is reccomended to make the pin 6 digits long)")
    holder_pin = input("> ")
    reset_terminal()
    print(f"Holder ID: {holder_id}")
    print(f"Holder Title: {holder_title}")
    print(f"Holder PIN: {holder_pin}")
    create_holder(holder_id, holder_title, holder_pin)
    print("\nHolder created sucessfully! Press enter to return to main menu")
    input()

def account_creation_wizard():
    HEADER = "                   ACCOUNT CREATION WIZARD                     "
    reset_terminal()
    print("\nWould you like to auto-generate an account ID? [Y/N]\n")
    chosen_option = get_valid_input(["Y", "N"], "> ")
    account_id = ""
    if chosen_option == "Y":
        while True:
            account_id = generate_id()
            cursor = get_cursor()
            
            cursor.execute("SELECT id FROM accounts")
            ids = [row[0] for row in cursor.fetchall()]
            if not account_id in ids:
                break
    else:
        reset_terminal()
        print("\nPlease enter an account ID (WARNING! Manual entry does NOT have input validation!!!)\n")
        account_id = input("> ")
    reset_terminal()
    print(f"\nAccount ID chosen: {account_id}\n")
    print(f"Please enter the ID of the holder of the account {account_id} (Ensure the holder ID is registered)")
    account_holder = ""
    while True:
        account_holder = input("> ")
        cursor = get_cursor()
        
        cursor.execute("SELECT id FROM holders")
        ids = [row[0] for row in cursor.fetchall()]
        if account_holder in ids:
            break
        print("Holder ID is not registered!")
    reset_terminal()
    print(f"\nAccount holder chosen: {account_holder}\n")
    print(f"Please enter the title for account {account_id} (It is reccomended to make the title refer to the use of the account)")
    account_title = input("> ")
    reset_terminal()
    print(f"Account title chosen: {account_title}\n")
    print(f"Please enter the starting balance for account {account_id}")
    account_balance = int(input("> "))
    reset_terminal()
    print(f"Account ID: {account_id}")
    print(f"Account Holder: {account_holder}")
    print(f"Account Title: {account_title}")
    print(f"Account Balance: {account_balance}")
    create_account(account_id, account_holder, account_title, account_balance)
    print("\nAccount created sucessfully! Press enter to return to main menu")
    input()


if __name__ == "__main__":
    # Run a creation wizard when script is ran standalone
    while True:
        reset_terminal()
        print("1) Create a new admin account")
        print("2) Create a new standard account holder")
        print("3) Create a new bank account")
        print("4) Exit the program\n")
        chosen_option = get_valid_input(["1", "2", "3", "4"], "> ")

        # Enter admin creation wizard
        if chosen_option == "1":
            admin_creation_wizard()

        # Enter standard holder creation wizard
        if chosen_option == "2":
            holder_creation_wizard()

        # Enter bank account creation wizard
        if chosen_option == "3":
            account_creation_wizard()

        # Exit the program
        if chosen_option == "4":
            break
