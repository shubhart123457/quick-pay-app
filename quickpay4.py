# step 4


# import sqlite3
# from datetime import datetime
# from urllib.parse import urlencode
# from flask import Flask, request, redirect, url_for, render_template_string, session

# app = Flask(__name__)
# # Note: Production app mein secret key ko environment variable se load karna chahiye
# app.secret_key = "quickpay-demo-secret-key"
# DB_NAME = "quickpay_v4.db"


# def setup_database():
#     """Multi-user tables banata hai aur 2 demo accounts seed karta hai."""
#     conn = sqlite3.connect(DB_NAME)
#     cursor = conn.cursor()

#     cursor.execute("""
#         CREATE TABLE IF NOT EXISTS users (
#             id INTEGER PRIMARY KEY AUTOINCREMENT,
#             name TEXT NOT NULL,
#             upi_id TEXT UNIQUE NOT NULL,
#             password TEXT NOT NULL,
#             upi_pin TEXT NOT NULL,
#             balance REAL NOT NULL DEFAULT 1000.0
#         )
#     """)

#     cursor.execute("""
#         CREATE TABLE IF NOT EXISTS tx_ledger (
#             id INTEGER PRIMARY KEY AUTOINCREMENT,
#             sender_upi TEXT NOT NULL,
#             receiver_upi TEXT NOT NULL,
#             amount REAL NOT NULL,
#             tx_note TEXT NOT NULL,
#             created_at TEXT NOT NULL
#         )
#     """)

#     cursor.execute("SELECT COUNT(*) FROM users")
#     if cursor.fetchone()[0] == 0:
#         demo_users = [
#             ("Rahul Sharma", "rahul@quickpay", "1234", "1234", 5000.0),
#             ("Priya Verma", "priya@quickpay", "1234", "1234", 3000.0),
#         ]
#         cursor.executemany(
#             "INSERT INTO users (name, upi_id, password, upi_pin, balance) VALUES (?, ?, ?, ?, ?)",
#             demo_users,
#         )

#     conn.commit()
#     conn.close()


# def get_user(upi_id):
#     conn = sqlite3.connect(DB_NAME)
#     cursor = conn.cursor()
#     cursor.execute(
#         "SELECT id, name, upi_id, password, upi_pin, balance FROM users WHERE upi_id = ?",
#         (upi_id.lower().strip(),),
#     )
#     row = cursor.fetchone()
#     conn.close()
#     if not row:
#         return None
#     return {
#         "id": row[0],
#         "name": row[1],
#         "upi_id": row[2],
#         "password": row[3],
#         "upi_pin": row[4],
#         "balance": row[5],
#     }


# def get_user_transactions(upi_id):
#     conn = sqlite3.connect(DB_NAME)
#     cursor = conn.cursor()
#     cursor.execute(
#         """
#         SELECT id, sender_upi, receiver_upi, amount, tx_note, created_at
#         FROM tx_ledger
#         WHERE sender_upi = ? OR receiver_upi = ?
#         ORDER BY id DESC LIMIT 20
#         """,
#         (upi_id, upi_id),
#     )
#     rows = cursor.fetchall()
#     conn.close()
#     return rows


# def redirect_with_msg(message, is_error=False):
#     query = urlencode({"msg": message, "err": "1" if is_error else "0"})
#     return redirect(url_for("home") + "?" + query)


# AUTH_TEMPLATE = """
# <!DOCTYPE html>
# <html lang="en">
# <head>
#   <meta charset="UTF-8" />
#   <meta name="viewport" content="width=device-width, initial-scale=1.0" />
#   <title>QuickPay — Login / Signup (Step 4)</title>
#   <script src="https://cdn.tailwindcss.com/3.4.17"></script>
# </head>
# <body class="min-h-screen bg-slate-100 text-slate-900 flex items-center justify-center p-4">
#   <main class="w-full max-w-md bg-white rounded-3xl shadow-xl border border-slate-200 overflow-hidden">
#     <header class="bg-gradient-to-r from-violet-700 to-indigo-700 text-white px-6 py-5">
#       <h1 class="text-xl font-bold">QuickPay — Step 4</h1>
#       <p class="text-xs text-violet-200 mt-0.5">Multi-User Login &amp; User-to-User Transfer</p>
#     </header>

#     <div class="p-6 space-y-5">
#       {% if msg %}
#         <div class="rounded-2xl p-3.5 text-sm font-medium border {{ 'bg-rose-50 text-rose-800 border-rose-200' if is_error else 'bg-emerald-50 text-emerald-800 border-emerald-200' }}">
#           {{ msg }}
#         </div>
#       {% endif %}

#       <div class="bg-violet-50 border border-violet-200 rounded-2xl p-3.5 text-xs text-violet-900 space-y-1">
#         <p class="font-semibold">Demo Accounts (Password: 1234 | PIN: 1234):</p>
#         <p>• <code>rahul@quickpay</code> (₹5,000) &nbsp;|&nbsp; • <code>priya@quickpay</code> (₹3,000)</p>
#       </div>

#       <!-- Login Form -->
#       <section>
#         <h2 class="text-sm font-semibold text-slate-800 mb-2.5">Login</h2>
#         <form action="/login" method="POST" class="space-y-3">
#           <input name="upi_id" type="text" required placeholder="UPI ID (e.g. rahul@quickpay)"
#             class="w-full px-4 py-2.5 rounded-xl border border-slate-300 text-sm" />
#           <input name="password" type="password" required placeholder="Password"
#             class="w-full px-4 py-2.5 rounded-xl border border-slate-300 text-sm" />
#           <button type="submit"
#             class="w-full py-2.5 bg-violet-700 hover:bg-violet-800 text-white font-semibold rounded-xl text-sm cursor-pointer">
#             Login
#           </button>
#         </form>
#       </section>

#       <!-- Signup Form -->
#       <section class="pt-4 border-t border-slate-200">
#         <h2 class="text-sm font-semibold text-slate-800 mb-2.5">Naya Account Banayein (₹1,000 Bonus)</h2>
#         <form action="/signup" method="POST" class="space-y-3">
#           <input name="name" type="text" required placeholder="Poora Naam (e.g. Amit Kumar)"
#             class="w-full px-4 py-2.5 rounded-xl border border-slate-300 text-sm" />
#           <input name="upi_id" type="text" required placeholder="Naya UPI ID (e.g. amit@quickpay)"
#             class="w-full px-4 py-2.5 rounded-xl border border-slate-300 text-sm" />
#           <div class="grid grid-cols-2 gap-3">
#             <input name="password" type="password" required placeholder="Password"
#               class="w-full px-3 py-2.5 rounded-xl border border-slate-300 text-sm" />
#             <input name="upi_pin" type="password" maxlength="4" required placeholder="4-digit PIN"
#               class="w-full px-3 py-2.5 rounded-xl border border-slate-300 text-sm" />
#           </div>
#           <button type="submit"
#             class="w-full py-2.5 bg-slate-800 hover:bg-slate-900 text-white font-semibold rounded-xl text-sm cursor-pointer">
#             Create Account
#           </button>
#         </form>
#       </section>
#     </div>
#   </main>
# </body>
# </html>
# """


# DASHBOARD_TEMPLATE = """
# <!DOCTYPE html>
# <html lang="en">
# <head>
#   <meta charset="UTF-8" />
#   <meta name="viewport" content="width=device-width, initial-scale=1.0" />
#   <title>QuickPay — {{ user.name }}</title>
#   <script src="https://cdn.tailwindcss.com/3.4.17"></script>
# </head>
# <body class="min-h-screen bg-slate-100 text-slate-900 flex items-center justify-center p-4">
#   <main class="w-full max-w-md bg-white rounded-3xl shadow-xl border border-slate-200 overflow-hidden">
#     <header class="bg-gradient-to-r from-violet-700 to-indigo-700 text-white px-6 py-5 flex items-center justify-between">
#       <div>
#         <h1 class="text-lg font-bold">{{ user.name }}</h1>
#         <p class="text-xs text-violet-200">{{ user.upi_id }}</p>
#       </div>
#       <a href="/logout"
#         class="text-xs font-medium bg-white/15 hover:bg-white/25 border border-white/25 px-3 py-1.5 rounded-full">
#         Logout
#       </a>
#     </header>

#     <div class="p-6 space-y-6">
#       {% if msg %}
#         <div class="rounded-2xl p-3.5 text-sm font-medium border {{ 'bg-rose-50 text-rose-800 border-rose-200' if is_error else 'bg-emerald-50 text-emerald-800 border-emerald-200' }}">
#           {{ msg }}
#         </div>
#       {% endif %}

#       <section class="bg-violet-50 border border-violet-200 rounded-2xl p-5">
#         <p class="text-xs font-semibold uppercase tracking-wider text-violet-700">Wallet Balance</p>
#         <p class="text-3xl font-bold text-slate-900 mt-1">₹{{ "{:,.2f}".format(user.balance) }}</p>
#       </section>

#       <!-- Send Money to Another User -->
#       <section>
#         <h2 class="text-sm font-semibold text-slate-800 mb-3">Send Money to User</h2>
#         <form action="/send" method="POST" class="space-y-3">
#           <input name="receiver_upi" type="text" required placeholder="Receiver UPI ID (e.g. priya@quickpay)"
#             class="w-full px-4 py-2.5 rounded-xl border border-slate-300 text-sm" />
#           <div class="grid grid-cols-2 gap-3">
#             <input name="amount" type="number" step="any" min="1" required placeholder="Amount (₹)"
#               class="w-full px-4 py-2.5 rounded-xl border border-slate-300 text-sm" />
#             <input name="pin" type="password" maxlength="4" required placeholder="4-digit PIN"
#               class="w-full px-4 py-2.5 rounded-xl border border-slate-300 text-sm" />
#           </div>
#           <button type="submit"
#             class="w-full py-3 bg-violet-700 hover:bg-violet-800 text-white font-semibold rounded-xl text-sm cursor-pointer">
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
#             class="w-full py-2 bg-emerald-600 hover:bg-emerald-700 text-white font-semibold rounded-xl text-xs cursor-pointer">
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
#             class="w-full py-2 bg-slate-800 hover:bg-slate-900 text-white font-semibold rounded-xl text-xs cursor-pointer">
#             Update PIN
#           </button>
#         </form>
#       </section>

#       <!-- Transaction History -->
#       <section class="pt-2 border-t border-slate-200">
#         <h2 class="text-sm font-semibold text-slate-800 mb-3">Transaction History</h2>
#         {% if transactions %}
#           <ul class="space-y-2.5 max-h-56 overflow-y-auto pr-1">
#             {% for tx_id, sender_upi, receiver_upi, amount, tx_note, created_at in transactions %}
#               {% set is_credit = (receiver_upi == user.upi_id) %}
#               <li class="flex items-center justify-between p-3 rounded-xl bg-slate-50 border border-slate-200 text-sm">
#                 <div>
#                   {% if sender_upi == 'SYSTEM' %}
#                     <p class="font-medium text-slate-800">Wallet Top-up</p>
#                   {% elif is_credit %}
#                     <p class="font-medium text-slate-800">From: {{ sender_upi }}</p>
#                   {% else %}
#                     <p class="font-medium text-slate-800">To: {{ receiver_upi }}</p>
#                   {% endif %}
#                   <p class="text-xs text-slate-500">{{ created_at }}</p>
#                 </div>
#                 <span class="font-bold {{ 'text-emerald-600' if is_credit else 'text-rose-600' }}">
#                   {{ '+' if is_credit else '-' }}₹{{ "{:,.2f}".format(amount) }}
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
#     msg = request.args.get("msg", "")
#     is_error = request.args.get("err") == "1"
#     user_upi = session.get("user_upi")

#     if not user_upi:
#         return render_template_string(AUTH_TEMPLATE, msg=msg, is_error=is_error)

#     user = get_user(user_upi)
#     if not user:
#         session.clear()
#         return render_template_string(AUTH_TEMPLATE, msg="Dobara login karein.", is_error=True)

#     transactions = get_user_transactions(user["upi_id"])
#     return render_template_string(
#         DASHBOARD_TEMPLATE,
#         user=user,
#         transactions=transactions,
#         msg=msg,
#         is_error=is_error,
#     )


# @app.route("/login", methods=["POST"])
# def login():
#     setup_database()
#     upi_id = request.form.get("upi_id", "").lower().strip()
#     password = request.form.get("password", "").strip()
#     user = get_user(upi_id)
#     if not user or user["password"] != password:
#         return redirect_with_msg("Galat UPI ID ya password.", True)
#     session["user_upi"] = user["upi_id"]
#     return redirect_with_msg(f"Welcome back, {user['name']}!")


# @app.route("/signup", methods=["POST"])
# def signup():
#     setup_database()
#     name = request.form.get("name", "").strip()
#     upi_id = request.form.get("upi_id", "").lower().strip()
#     password = request.form.get("password", "").strip()
#     upi_pin = request.form.get("upi_pin", "").strip()

#     if not name or "@" not in upi_id or not password:
#         return redirect_with_msg("Naam, valid UPI ID (e.g. amit@quickpay), aur password zaroori hai.", True)
#     if not (upi_pin.isdigit() and len(upi_pin) == 4):
#         return redirect_with_msg("UPI PIN 4 digits ka number hona chahiye.", True)
#     if get_user(upi_id):
#         return redirect_with_msg("Yeh UPI ID pehle se registered hai.", True)

#     conn = sqlite3.connect(DB_NAME)
#     cursor = conn.cursor()
#     cursor.execute(
#         "INSERT INTO users (name, upi_id, password, upi_pin, balance) VALUES (?, ?, ?, ?, 1000.0)",
#         (name, upi_id, password, upi_pin),
#     )
#     conn.commit()
#     conn.close()

#     session["user_upi"] = upi_id
#     return redirect_with_msg(f"Account ban gaya! ₹1,000.00 welcome balance mil gaya.")


# @app.route("/logout")
# def logout():
#     session.clear()
#     return redirect_with_msg("Aap logout ho gaye hain.")


# @app.route("/send", methods=["POST"])
# def send_money():
#     setup_database()
#     sender_upi = session.get("user_upi")
#     if not sender_upi:
#         return redirect_with_msg("Pehle login karein.", True)

#     receiver_upi = request.form.get("receiver_upi", "").lower().strip()
#     pin = request.form.get("pin", "").strip()
#     try:
#         amount = float(request.form.get("amount", "0"))
#     except ValueError:
#         return redirect_with_msg("Sahi amount daalein.", True)

#     sender = get_user(sender_upi)
#     receiver = get_user(receiver_upi)

#     if not receiver:
#         return redirect_with_msg(f"'{receiver_upi}' naam ka koi QuickPay user nahi mila.", True)
#     if receiver_upi == sender_upi:
#         return redirect_with_msg("Aap khud ko paise nahi bhej sakte.", True)
#     if amount <= 0:
#         return redirect_with_msg("Amount ₹0 se zyada hona chahiye.", True)
#     if pin != sender["upi_pin"]:
#         return redirect_with_msg("Galat UPI PIN! Payment cancel ho gaya.", True)
#     if amount > sender["balance"]:
#         return redirect_with_msg(f"Insufficient balance! Aapke paas ₹{sender['balance']:,.2f} hain.", True)

#     timestamp = datetime.now().strftime("%d-%m-%Y %I:%M %p")
#     conn = sqlite3.connect(DB_NAME)
#     cursor = conn.cursor()
#     cursor.execute("UPDATE users SET balance = balance - ? WHERE upi_id = ?", (amount, sender_upi))
#     cursor.execute("UPDATE users SET balance = balance + ? WHERE upi_id = ?", (amount, receiver_upi))
#     cursor.execute(
#         "INSERT INTO tx_ledger (sender_upi, receiver_upi, amount, tx_note, created_at) VALUES (?, ?, ?, 'Transfer', ?)",
#         (sender_upi, receiver_upi, amount, timestamp),
#     )
#     conn.commit()
#     conn.close()

#     return redirect_with_msg(f"Success! ₹{amount:,.2f} '{receiver_upi}' ko transfer ho gaye.")


# @app.route("/add-money", methods=["POST"])
# def add_money():
#     setup_database()
#     user_upi = session.get("user_upi")
#     if not user_upi:
#         return redirect_with_msg("Pehle login karein.", True)

#     try:
#         amount = float(request.form.get("amount", "0"))
#     except ValueError:
#         return redirect_with_msg("Sahi amount daalein.", True)
#     if amount <= 0:
#         return redirect_with_msg("Amount ₹0 se zyada hona chahiye.", True)

#     timestamp = datetime.now().strftime("%d-%m-%Y %I:%M %p")
#     conn = sqlite3.connect(DB_NAME)
#     cursor = conn.cursor()
#     cursor.execute("UPDATE users SET balance = balance + ? WHERE upi_id = ?", (amount, user_upi))
#     cursor.execute(
#         "INSERT INTO tx_ledger (sender_upi, receiver_upi, amount, tx_note, created_at) VALUES ('SYSTEM', ?, ?, 'Top-up', ?)",
#         (user_upi, amount, timestamp),
#     )
#     conn.commit()
#     conn.close()
#     return redirect_with_msg(f"₹{amount:,.2f} aapke wallet mein add ho gaye!")


# @app.route("/change-pin", methods=["POST"])
# def change_pin():
#     setup_database()
#     user_upi = session.get("user_upi")
#     if not user_upi:
#         return redirect_with_msg("Pehle login karein.", True)

#     old_pin = request.form.get("old_pin", "").strip()
#     new_pin = request.form.get("new_pin", "").strip()
#     user = get_user(user_upi)

#     if old_pin != user["upi_pin"]:
#         return redirect_with_msg("Purana UPI PIN galat hai.", True)
#     if not (new_pin.isdigit() and len(new_pin) == 4):
#         return redirect_with_msg("Naya PIN exactly 4 digits ka number hona chahiye.", True)

#     conn = sqlite3.connect(DB_NAME)
#     cursor = conn.cursor()
#     cursor.execute("UPDATE users SET upi_pin = ? WHERE upi_id = ?", (new_pin, user_upi))
#     conn.commit()
#     conn.close()
#     return redirect_with_msg("UPI PIN safaltapurvak badal diya gaya!")


# if __name__ == "__main__":
#     setup_database()
#     app.run(debug=True, port=5000)
