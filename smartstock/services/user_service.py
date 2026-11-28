"""Login and staff account rules (FR-001, FR-002, NFR-001, BR-001)."""
from werkzeug.security import check_password_hash, generate_password_hash

from ..repositories import user_repo
from . import ValidationError
from .validators import clean_text

MIN_PASSWORD_LENGTH = 6


def authenticate(username, password):
    """Return the user row if the login is valid, otherwise None.
    Deactivated accounts cannot log in."""
    username = (username or "").strip()
    if not username or not password:
        return None
    user = user_repo.find_user_by_username(username)
    if user is None or not user["is_active"]:
        return None
    if not check_password_hash(user["password_hash"], password):
        return None
    return user


def get_user(user_id):
    return user_repo.find_user_by_id(user_id)


def list_users():
    return user_repo.list_users()


def create_staff(username, full_name, password):
    username = clean_text(username, "Username", 30).lower()
    if " " in username:
        raise ValidationError("Username must not contain spaces.")
    full_name = clean_text(full_name, "Full name")
    if len(password or "") < MIN_PASSWORD_LENGTH:
        raise ValidationError(f"Password must be at least {MIN_PASSWORD_LENGTH} characters.")
    if user_repo.find_user_by_username(username):
        raise ValidationError("That username is already taken.")
    # The owner can only create STAFF accounts. There is one owner account.
    return user_repo.insert_user(username, full_name, generate_password_hash(password), "STAFF")


def update_staff(user_id, full_name, is_active, new_password=""):
    user = user_repo.find_user_by_id(user_id)
    if user is None:
        raise ValidationError("Account not found.")
    if user["role"] == "OWNER" and not is_active:
        raise ValidationError("The owner account cannot be deactivated.")
    full_name = clean_text(full_name, "Full name")
    password_hash = None
    if new_password:
        if len(new_password) < MIN_PASSWORD_LENGTH:
            raise ValidationError(f"Password must be at least {MIN_PASSWORD_LENGTH} characters.")
        password_hash = generate_password_hash(new_password)
    user_repo.update_user(user_id, full_name, 1 if is_active else 0, password_hash)
