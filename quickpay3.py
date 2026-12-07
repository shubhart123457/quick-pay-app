# import sqlite3
# from datetime import datetime
# from urllib.parse import urlencode
# from flask import Flask, request, redirect, url_for, render_template_string

# app = Flask(__name__)
# DB_NAME = "quickpay.db"
# DEFAULT_PIN = "1234"


# def setup_database():
#     """Wallet aur transactions tables banata/upgrade karta hai."""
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

#     cursor.execute("PRAGMA table_info(wallet)")
#     wallet_cols = [col[1] for col in cursor.fetchall()]
#     if "upi_pin" not in wallet_cols:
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
#             tx_type TEXT NOT NULL DEFAULT 'DEBIT',
#             receiver TEXT NOT NULL,
#             amount REAL NOT NULL,
#             created_at TEXT NOT NULL
#         )
#     """)

#     cursor.execute("PRAGMA table_info(transactions)")
#     tx_cols = [col[1] for col in cursor.fetchall()]
#     if "tx_type" not in tx_cols:
#         cursor.execute("ALTER TABLE transactions ADD COLUMN tx_type TEXT NOT NULL DEFAULT 'DEBIT'")

#     conn.commit()
#     conn.close()


# def get_wallet():
#     """Database se current balance aur PIN nikalta hai."""
#     conn = sqlite3.connect(DB_NAME)
#     cursor = conn.cursor()
#     cursor.execute("SELECT balance, upi_pin FROM wallet WHERE id = 1")
#     row = cursor.fetchone()
#     conn.close()
#     return (row[0], row[1]) if row else (0.0, DEFAULT_PIN)


# def get_transactions():
#     """Saare transactions naye se purane order mein laata hai."""
#     conn = sqlite3.connect(DB_NAME)
#     cursor = conn.cursor()
#     cursor.execute(
#         "SELECT id, tx_type, receiver, amount, created_at FROM transactions ORDER BY id DESC LIMIT 20"
#     )
#     rows = cursor.fetchall()
#     conn.close()
#     return rows


# def redirect_with_msg(message, is_error=False):
#     query = urlencode({"msg": message, "err": "1" if is_error else "0"})
#     return redirect(url_for("home") + "?" + query)


# HTML_TEMPLATE = """
# <!DOCTYPE html>
# <html lang="en">
# <head>
#   <meta charset="UTF-8" />
#   <meta name="viewport" content="width=device-width, initial-scale=1.0" />
#   <title>QuickPay — Python Flask App (Step 3)</title>
#   <script src="https://cdn.tailwindcss.com/3.4.17"></script>
# </head>
# <body class="min-h-screen bg-slate-100 text-slate-900 flex items-center justify-center p-4">
#   <main class="w-full max-w-md bg-white rounded-3xl shadow-xl border border-slate-200 overflow-hidden">
#     <header class="bg-gradient-to-r from-violet-700 to-indigo-700 text-white px-6 py-5 flex items-center justify-between">
#       <div>
#         <h1 class="text-xl font-bold">QuickPay</h1>
#         <p class="text-xs text-violet-200">Step 3: Python Flask + SQLite</p>
#       </div>
#       <span class="text-xs font-medium bg-white/15 border border-white/25 px-2.5 py-1 rounded-full">
#         Demo PIN: 1234
#       </span>
#     </header>

#     <div class="p-6 space-y-6">
#       {% if msg %}
#         <div class="rounded-2xl p-3.5 text-sm font-medium border {{ 'bg-rose-50 text-rose-800 border-rose-200' if is_error else 'bg-emerald-50 text-emerald-800 border-emerald-200' }}">
#           {{ msg }}
#         </div>
#       {% endif %}

#       <!-- Wallet Balance -->
#       <section class="bg-violet-50 border border-violet-200 rounded-2xl p-5">
#         <p class="text-xs font-semibold uppercase tracking-wider text-violet-700">Wallet Balance</p>
#         <p class="text-3xl font-bold text-slate-900 mt-1">₹{{ "{:,.2f}".format(balance) }}</p>
#       </section>

#       <!-- Send Money -->
#       <section>
#         <h2 class="text-sm font-semibold text-slate-800 mb-3">Send Money</h2>
#         <form action="/send" method="POST" class="space-y-3">
#           <input name="receiver" type="text" required placeholder="Receiver Name ya UPI ID (e.g. rahul@upi)"
#             class="w-full px-4 py-2.5 rounded-xl border border-slate-300 text-sm focus:outline-none focus:ring-2 focus:ring-violet-600" />
#           <div class="grid grid-cols-2 gap-3">
#             <input name="amount" type="number" step="any" min="1" required placeholder="Amount (₹)"
#               class="w-full px-4 py-2.5 rounded-xl border border-slate-300 text-sm focus:outline-none focus:ring-2 focus:ring-violet-600" />
#             <input name="pin" type="password" maxlength="4" required placeholder="4-digit PIN"
#               class="w-full px-4 py-2.5 rounded-xl border border-slate-300 text-sm focus:outline-none focus:ring-2 focus:ring-violet-600" />
#           </div>
#           <button type="submit"
#             class="w-full py-3 bg-violet-700 hover:bg-violet-800 text-white font-semibold rounded-xl text-sm transition cursor-pointer">
#             Pay Now
#           </button>
#         </form>
#       </section>

#       <!-- Add Money & Change PIN -->
#       <section class="grid grid-cols-1 sm:grid-cols-2 gap-4 pt-2 border-t border-slate-200">
#         <form action="/add-money" method="POST" class="space-y-2">
#           <h3 class="text-xs font-semibold uppercase tracking-wider text-slate-500">Add Money</h3>
#           <input name="amount" type="number" step="any" min="1" required placeholder="Amount (₹)"
#             class="w-full px-3 py-2 rounded-xl border border-slate-300 text-sm" />
#           <button type="submit"
#             class="w-full py-2 bg-emerald-600 hover:bg-emerald-700 text-white font-semibold rounded-xl text-xs transition cursor-pointer">
#             + Add to Wallet
#           </button>
#         </form>

#         <form action="/change-pin" method="POST" class="space-y-2">
#           <h3 class="text-xs font-semibold uppercase tracking-wider text-slate-500">Change UPI PIN</h3>
#           <div class="grid grid-cols-2 gap-2">
#             <input name="old_pin" type="password" maxlength="4" required placeholder="Old PIN"
#               class="w-full px-2.5 py-2 rounded-xl border border-slate-300 text-xs" />
#             <input name="new_pin" type="password" maxlength="4" required placeholder="New PIN"
#               class="w-full px-2.5 py-2 rounded-xl border border-slate-300 text-xs" />
#           </div>
#           <button type="submit"
#             class="w-full py-2 bg-slate-800 hover:bg-slate-900 text-white font-semibold rounded-xl text-xs transition cursor-pointer">
#             Update PIN
#           </button>
#         </form>
#       </section>

#       <!-- Transaction History -->
#       <section class="pt-2 border-t border-slate-200">
#         <h2 class="text-sm font-semibold text-slate-800 mb-3">Recent Transactions</h2>
#         {% if transactions %}
#           <ul class="space-y-2.5 max-h-56 overflow-y-auto pr-1">
#             {% for tx_id, tx_type, receiver, amount, created_at in transactions %}
#               <li class="flex items-center justify-between p-3 rounded-xl bg-slate-50 border border-slate-200 text-sm">
#                 <div>
#                   <p class="font-medium text-slate-800">{{ receiver }}</p>
#                   <p class="text-xs text-slate-500">{{ created_at }}</p>
#                 </div>
#                 <span class="font-bold {{ 'text-emerald-600' if tx_type == 'CREDIT' else 'text-rose-600' }}">
#                   {{ '+' if tx_type == 'CREDIT' else '-' }}₹{{ "{:,.2f}".format(amount) }}
#                 </span>
#               </li>
#             {% endfor %}
#           </ul>
#         {% else %}
#           <p class="text-xs text-slate-500">Abhi tak koi transaction nahi hua hai.</p>
#         {% endif %}
#       </section>
#     </div>
#   </main>
# </body>
# </html>
# """


# @app.route("/")
# def home():
#     setup_database()
#     balance, _ = get_wallet()
#     transactions = get_transactions()
#     msg = request.args.get("msg", "")
#     is_error = request.args.get("err") == "1"
#     return render_template_string(
#         HTML_TEMPLATE,
#         balance=balance,
#         transactions=transactions,
#         msg=msg,
#         is_error=is_error,
#     )


# @app.route("/send", methods=["POST"])
# def send_money():
#     setup_database()
#     receiver = request.form.get("receiver", "").strip()
#     pin = request.form.get("pin", "").strip()
#     try:
#         amount = float(request.form.get("amount", "0"))
#     except ValueError:
#         return redirect_with_msg("Sahi amount daalein.", True)

#     balance, saved_pin = get_wallet()
#     if not receiver:
#         return redirect_with_msg("Receiver ka naam ya UPI ID zaroori hai.", True)
#     if amount <= 0:
#         return redirect_with_msg("Amount ₹0 se zyada hona chahiye.", True)
#     if pin != saved_pin:
#         return redirect_with_msg("Galat UPI PIN! Payment cancel ho gaya.", True)
#     if amount > balance:
#         return redirect_with_msg(f"Insufficient balance! Wallet mein ₹{balance:,.2f} hain.", True)

#     new_balance = balance - amount
#     timestamp = datetime.now().strftime("%d-%m-%Y %I:%M %p")
#     conn = sqlite3.connect(DB_NAME)
#     cursor = conn.cursor()
#     cursor.execute("UPDATE wallet SET balance = ? WHERE id = 1", (new_balance,))
#     cursor.execute(
#         "INSERT INTO transactions (tx_type, receiver, amount, created_at) VALUES ('DEBIT', ?, ?, ?)",
#         (receiver, amount, timestamp),
#     )
#     conn.commit()
#     conn.close()
#     return redirect_with_msg(f"Success! ₹{amount:,.2f} '{receiver}' ko bhej diye gaye.")


# @app.route("/add-money", methods=["POST"])
# def add_money():
#     setup_database()
#     try:
#         amount = float(request.form.get("amount", "0"))
#     except ValueError:
#         return redirect_with_msg("Sahi amount daalein.", True)

#     if amount <= 0:
#         return redirect_with_msg("Add karne ke liye amount ₹0 se zyada hona chahiye.", True)

#     balance, _ = get_wallet()
#     new_balance = balance + amount
#     timestamp = datetime.now().strftime("%d-%m-%Y %I:%M %p")
#     conn = sqlite3.connect(DB_NAME)
#     cursor = conn.cursor()
#     cursor.execute("UPDATE wallet SET balance = ? WHERE id = 1", (new_balance,))
#     cursor.execute(
#         "INSERT INTO transactions (tx_type, receiver, amount, created_at) VALUES ('CREDIT', 'Wallet Top-up', ?, ?)",
#         (amount, timestamp),
#     )
#     conn.commit()
#     conn.close()
#     return redirect_with_msg(f"₹{amount:,.2f} wallet mein add ho gaye!")


# @app.route("/change-pin", methods=["POST"])
# def change_pin():
#     setup_database()
#     old_pin = request.form.get("old_pin", "").strip()
#     new_pin = request.form.get("new_pin", "").strip()
#     _, saved_pin = get_wallet()

#     if old_pin != saved_pin:
#         return redirect_with_msg("Purana UPI PIN galat hai.", True)
#     if not (new_pin.isdigit() and len(new_pin) == 4):
#         return redirect_with_msg("Naya PIN exactly 4 digits ka number hona chahiye.", True)

#     conn = sqlite3.connect(DB_NAME)
#     cursor = conn.cursor()
#     cursor.execute("UPDATE wallet SET upi_pin = ? WHERE id = 1", (new_pin,))
#     conn.commit()
#     conn.close()
#     return redirect_with_msg("UPI PIN safaltapurvak badal diya gaya!")


# if __name__ == "__main__":
#     setup_database()
#     app.run(debug=True, port=5000)
