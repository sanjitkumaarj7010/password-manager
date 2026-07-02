import os
import json
import base64
import hashlib
import getpass
from cryptography.fernet import Fernet

DATA_FILE = "passwords.dat"
SALT = b"MyPasswordManagerSalt"


def generate_key(master_password):
    key = hashlib.pbkdf2_hmac(
        "sha256",
        master_password.encode(),
        SALT,
        100000
    )
    return base64.urlsafe_b64encode(key)


def load_data(cipher):
    if not os.path.exists(DATA_FILE):
        return {}

    with open(DATA_FILE, "rb") as f:
        encrypted = f.read()

    try:
        decrypted = cipher.decrypt(encrypted)
        return json.loads(decrypted.decode())
    except:
        print("Wrong master password!")
        return None


def save_data(data, cipher):
    encrypted = cipher.encrypt(json.dumps(data).encode())

    with open(DATA_FILE, "wb") as f:
        f.write(encrypted)


def main():
    print("=" * 40)
    print("PASSWORD MANAGER")
    print("=" * 40)

    master = getpass.getpass("Enter Master Password: ")

    key = generate_key(master)
    cipher = Fernet(key)

    data = load_data(cipher)

    if data is None:
        return

    while True:
        print("\n1. Add Password")
        print("2. View Password")
        print("3. List Accounts")
        print("4. Exit")

        choice = input("Choose: ")

        if choice == "1":
            website = input("Website: ")
            username = input("Username: ")
            password = getpass.getpass("Password: ")

            data[website] = {
                "username": username,
                "password": password
            }

            save_data(data, cipher)
            print("Saved Successfully!")

        elif choice == "2":
            website = input("Website: ")

            if website in data:
                print("\nUsername:", data[website]["username"])
                print("Password:", data[website]["password"])
            else:
                print("Not Found!")

        elif choice == "3":
            if not data:
                print("No passwords stored.")
            else:
                print("\nAccounts:")
                for site in data:
                    print("-", site)

        elif choice == "4":
            print("Goodbye!")
            break

        else:
            print("Invalid choice.")


if __name__ == "__main__":
    main()
