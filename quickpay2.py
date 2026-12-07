

# import sqlite3
# from datetime import datetime

# DB_NAME = "quickpay.db"
# DEFAULT_PIN = "1234"


# def setup_database():
#     """Wallet aur transactions tables banata hai (Step 1 ke DB ko bhi upgrade karta hai)."""
#     conn = sqlite3.connect(DB_NAME)
#     cursor = conn.cursor()

#     cursor.execute("""
#         CREATE TABLE IF NOT EXISTS wallet (
#             id INTEGER PRIMARY KEY,
#             owner_name TEXT NOT NULL,
#             balance REAL NOT NULL,
#             upi_pin TEXT NOT NULL DEFAULT '1234'
#         )
#     """)

#     # Agar Step 1 ka purana DB ho jisme upi_pin column na ho, to add kar do
#     cursor.execute("PRAGMA table_info(wallet)")
#     columns = [col[1] for col in cursor.fetchall()]
#     if "upi_pin" not in columns:
#         cursor.execute("ALTER TABLE wallet ADD COLUMN upi_pin TEXT NOT NULL DEFAULT '1234'")

#     cursor.execute("SELECT COUNT(*) FROM wallet")
#     if cursor.fetchone()[0] == 0:
#         cursor.execute(
#             "INSERT INTO wallet (id, owner_name, balance, upi_pin) VALUES (1, 'My Wallet', 5000.0, ?)",
#             (DEFAULT_PIN,),
#         )

#     cursor.execute("""
#         CREATE TABLE IF NOT EXISTS transactions (
#             id INTEGER PRIMARY KEY AUTOINCREMENT,
#             receiver TEXT NOT NULL,
#             amount REAL NOT NULL,
#             created_at TEXT NOT NULL
#         )
#     """)

#     conn.commit()
#     conn.close()


# def get_balance():
#     """Database se current wallet balance nikalta hai."""
#     conn = sqlite3.connect(DB_NAME)
#     cursor = conn.cursor()
#     cursor.execute("SELECT balance FROM wallet WHERE id = 1")
#     row = cursor.fetchone()
#     conn.close()
#     return row[0] if row else 0.0


# def verify_pin(entered_pin):
#     """Database mein saved UPI PIN se match karta hai."""
#     conn = sqlite3.connect(DB_NAME)
#     cursor = conn.cursor()
#     cursor.execute("SELECT upi_pin FROM wallet WHERE id = 1")
#     row = cursor.fetchone()
#     conn.close()
#     return row is not None and row[0] == entered_pin.strip()


# def send_money(receiver, amount, pin):
#     """PIN aur balance verify karke paise bhejta hai aur transaction save karta hai."""
#     if not receiver.strip():
#         print("Error: Receiver ka naam ya UPI ID khaali nahi ho sakta.")
#         return

#     if amount <= 0:
#         print("Error: Amount ₹0 se zyada hona chahiye.")
#         return

#     if not verify_pin(pin):
#         print("Error: Galat UPI PIN! Transaction cancel kar diya gaya.")
#         return

#     current_balance = get_balance()
#     if amount > current_balance:
#         print(f"Error: Insufficient balance! Aapke wallet mein sirf ₹{current_balance:,.2f} hain.")
#         return

#     new_balance = current_balance - amount
#     timestamp = datetime.now().strftime("%d-%m-%Y %I:%M %p")

#     conn = sqlite3.connect(DB_NAME)
#     cursor = conn.cursor()
#     cursor.execute("UPDATE wallet SET balance = ? WHERE id = 1", (new_balance,))
#     cursor.execute(
#         "INSERT INTO transactions (receiver, amount, created_at) VALUES (?, ?, ?)",
#         (receiver.strip(), amount, timestamp),
#     )
#     conn.commit()
#     conn.close()

#     print(f"Success! ₹{amount:,.2f} '{receiver.strip()}' ko bhej diye gaye.")
#     print(f"Naya Balance: ₹{new_balance:,.2f}")


# def show_history():
#     """Database se saare purane transactions dikhata hai."""
#     conn = sqlite3.connect(DB_NAME)
#     cursor = conn.cursor()
#     cursor.execute(
#         "SELECT id, receiver, amount, created_at FROM transactions ORDER BY id DESC"
#     )
#     rows = cursor.fetchall()
#     conn.close()

#     if not rows:
#         print("\nAbhi tak koi transaction nahi hua hai.")
#         return

#     print("\n--- Transaction History ---")
#     for tx_id, receiver, amount, created_at in rows:
#         print(f"#{tx_id} | {created_at} | To: {receiver} | -₹{amount:,.2f}")


# def main():
#     setup_database()
#     print("=== QuickPay (Python + SQLite) - Step 2 ===")
#     print(f"(Demo UPI PIN: {DEFAULT_PIN})")

#     while True:
#         print("\n1. Check Balance")
#         print("2. Send Money")
#         print("3. Transaction History")
#         print("4. Exit")
#         choice = input("Apna option chunein (1/2/3/4): ").strip()

#         if choice == "1":
#             print(f"Aapka Wallet Balance: ₹{get_balance():,.2f}")
#         elif choice == "2":
#             receiver = input("Receiver ka naam ya UPI ID daalein: ")
#             try:
#                 amount = float(input("Amount (₹) daalein: "))
#             except ValueError:
#                 print("Error: Kripya sahi number daalein.")
#                 continue
#             pin = input("4-digit UPI PIN daalein: ")
#             send_money(receiver, amount, pin)
#         elif choice == "3":
#             show_history()
#         elif choice == "4":
#             print("QuickPay band ho raha hai. Dhanyavaad!")
#             break
#         else:
#             print("Galat option. Kripya 1, 2, 3, ya 4 chunein.")


# if __name__ == "__main__":
#     main()