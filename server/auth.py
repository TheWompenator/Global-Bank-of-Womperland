from passlib.hash import bcrypt
import secrets
import string

def hash_pin(pin):
    return bcrypt.hash(pin)

def verify_pin(pin, hashed):
    return bcrypt.verify(pin, hashed)

def generate_id():
    alphabet = string.ascii_uppercase + string.digits

    random_string = "-".join(
        "".join(secrets.choice(alphabet) for _ in range(4))
        for _ in range(4)
    )
    return random_string