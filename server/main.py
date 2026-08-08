# GLOBAL BANK OF WOMPERLAND SERVER V1.0.0

import config
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from database_management import get_db
from auth import verify_pin
from datetime import datetime
import uuid

if __name__ == "__main__":
    print("\nALERT! THIS SCRIPT IS NOT DESIGNED TO RUN STANDALONE. PLEASE RUN IT USING THE PROVIDED RUN SCRIPT!\n")

# Print config data
print(f"Starting server for {config.SERVER_TITLE}.")

app = FastAPI(
    title=config.SERVER_TITLE
)

@app.get("/")
def home():
    return {
        "status": "online"
    }

# Standered interface
class LoginRequest(BaseModel):
    holder_id: str
    pin: str

@app.post("/login")
def login(data: LoginRequest):
    holder_id = data.holder_id
    pin = data.pin

    # Pull the SQLite database
    db = get_db()

    # Grab information relating to the provided holder ID
    holder = db.execute(
        """
        SELECT *
        FROM holders
        WHERE id = ?
        """,
        (holder_id)
    ).fetchone()

    # Verify if holder ID exists
    if not holder:
        raise HTTPException(
            404,
            "Holder not found"
        )

    # Verify the pin matches the corrosponding pin hash
    if not verify_pin(pin, holder["pin_hash"]):
        raise HTTPException(
            401,
            "Incorrect PIN"
        )
    
    # Pull accounts corrosponding to the verified holder
    accounts = db.execute(
            """
            SELECT id, title
            FROM accounts
            WHERE holder_id = ?
            """,
            (holder_id,)
        )
    rows = accounts.fetchall()

    ids = [row[0] for row in rows]
    titles = [row[1] for row in rows]

    return {
        "holder_title": holder["title"],
        "holder_account_ids": ids,
        "holder_account_titles": titles
    }


class BalanceRequest(BaseModel):
    holder_id: str
    pin: str
    account_id: str

@app.post("/balance")
def balance(data: BalanceRequest):
    holder_id = data.holder_id
    pin = data.pin
    account_id = data.account_id

    db = get_db()

    # Grab information relating to the provided holder ID
    holder = db.execute(
        """
        SELECT *
        FROM holders
        WHERE id = ?
        """,
        (holder_id)
    ).fetchone()

    # Verify if holder ID exists
    if not holder:
        raise HTTPException(
            404,
            "Holder not found"
        )

    # Verify the pin matches the corrosponding pin hash
    if not verify_pin(pin, holder["pin_hash"]):
        raise HTTPException(
            401,
            "Incorrect PIN"
        )

    account = db.execute(
        """
        SELECT balance, holder_id
        FROM accounts
        WHERE account_id=?
        """,
        (account_id)
    ).fetchone()

    if not account:
        raise HTTPException(
            404,
            "Account not found"
        )

    if not account["holder_id"] == holder_id:
        raise HTTPException(
            401,
            "Incorrect holder ID"
        )


    return {
        "balance": account["balance"]
    }

class TransferRequest(BaseModel):
    origin_holder : str
    origin_pin : str

    origin_account_id : str
    reciving_account_id : str

    transaction_amount : int
    transaction_description : str

@app.post("/transfer")
def transfer(data: TransferRequest):
    origin_holder = data.origin_holder
    origin_pin = data.origin_pin

    origin_account_id = data.origin_account_id
    reciving_account_id = data.reciving_account_id
    
    transaction_amount = data.transaction_amount
    transaction_description = data.transaction_description

    if transaction_amount < config.MINIMUM_TRANSFER:
         raise HTTPException(
                     400,
                     "Invalid transfer amount"
                 )

    db = get_db()

    # Grab information relating to the provided holder ID
    holder = db.execute(
        """
        SELECT pin_hash
        FROM holders
        WHERE id = ?
        """,
        (origin_holder)
    ).fetchone()

    # Verify if holder ID exists
    if not holder:
        raise HTTPException(
            404,
            "Holder not found"
        )

    # Verify the pin matches the corrosponding pin hash
    if not verify_pin(origin_pin, holder["pin_hash"]):
        raise HTTPException(
            401,
            "Incorrect PIN"
        )

    account = db.execute(
        """
        SELECT balance
        FROM accounts
        WHERE account_id=?
        AND holder_id=?
        """,
        (origin_account_id, origin_holder)
    ).fetchone()

    if not account:
        raise HTTPException(
            404,
            "Account not found"
        )

    if account["balance"] < transaction_amount:
        raise HTTPException(
            400,
            "Insufficient funds"
        )

    receiver = db.execute(
        """
        SELECT account_id
        FROM accounts
        WHERE account_id=?
        """,
        (reciving_account_id)
    ).fetchone()

    if receiver is None:
        raise HTTPException(
            404,
            "Receiver missing"
        )

    db.execute(
        """
        UPDATE accounts
        SET balance = balance - ?
        WHERE account_id=?
        """,
        (
            transaction_amount,
            origin_account_id
        )
    )

    db.execute(
        """
        UPDATE accounts
        SET balance = balance + ?
        WHERE account_id=?
        """,
        (
            transaction_amount,
            reciving_account_id
        )
    )


    db.execute(
        """
        INSERT INTO transactions
        (
        id,
        origin_account_id,
        destination_account_id,
        amount,
        timestamp,
        description
        )
        VALUES (?,?,?,?,?,?)
        """,
        (
            0,
            origin_account_id,
            reciving_account_id,
            transaction_amount,
            datetime.utcnow().isoformat(),
            transaction_description
        )
    )

    db.commit()

    return {
        "success": True
    }

# Admin user interface
