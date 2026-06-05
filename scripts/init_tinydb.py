from tinydb import TinyDB, Query
from pathlib import Path
import json

def init_db():
    db_path = Path(".data/db.json")
    db_path.parent.mkdir(parents=True, exist_ok=True)
    
    db = TinyDB(db_path)
    
    # Tables
    user_table = db.table('bzcm_user')
    password_table = db.table('bzcm_password')
    
    # Clear existing data if any (optional, but good for idempotency)
    user_table.truncate()
    password_table.truncate()
    
    # User data
    users = [
      {
        "user_id": "JV-PTR-IAM-06E4C8X5N00010N1HSDTGZ0000",
        "first_name": None,
        "last_name": None,
        "full_name": "임채원",
        "login_id": "imchaewon",
        "email": "cw.im@okestro.com",
        "email_verified": 0,
        "phone": "",
        "phone_verified": 0,
        "status": "ACTIVE",
        "failed_attempts": 0,
        "type": "ADMIN",
        "client_id": None,
        "ldap_id": None,
        "created_at": "2026-02-10 06:01:07",
        "updated_at": "2026-06-04 04:53:02",
        "last_login_at": "2026-06-04 05:22:47",
        "last_failed_attempt_at": None
      }
    ]
    
    # Password data
    passwords = [
      {
        "password_id": "JV-PTR-IAM-06F8D91PSW000DPZQ7BAJ10000",
        "user_id": "JV-PTR-IAM-06E4C8X5N00010N1HSDTGZ0000",
        "hashed_password": "TnmJiBu1cI+M21OcQAjWWm/vcAIP86Dzinlm9USxZVw=",
        "credential_data": "{\"salt\":\"9ObAsBHuQ2EwjOEIr6eCSiwglolw0mGx\",\"algorithm\":\"PBKDF2WithHmacSHA256\",\"iteration\":200000,\"params\":null}",
        "temporary": 0,
        "expires_at": "2026-08-31 04:42:49",
        "created_at": "2026-06-02 04:42:49"
      }
    ]
    
    user_table.insert_multiple(users)
    password_table.insert_multiple(passwords)
    
    print(f"TinyDB initialized at {db_path}")
    print(f"Inserted {len(users)} users and {len(passwords)} passwords.")

if __name__ == "__main__":
    init_db()
