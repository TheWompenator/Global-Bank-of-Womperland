# THIS TOOL IS NOW DEPRECATED IN FAVOR OF THE "account_registration.py" FILE !!!

from database import get_db
from auth import hash_pin

db = get_db()

db.execute(
    """
    INSERT INTO accounts
    (
        account_id,
        account_title,
        pin_hash,
        balance
    )
    VALUES (?, ?, ?, ?)
    """,
    (
        chosen_account_id,
        chosen_account_title,
        hash_pin(str(chosen_account_pin)),
        chosen_account_balance
    )
)

db.commit()