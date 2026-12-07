# step 9


# import os
# import sqlite3
# import uuid
# from datetime import datetime
# from urllib.parse import urlencode
# from flask import Flask, request, redirect, url_for, render_template_string, session
# from werkzeug.security import generate_password_hash, check_password_hash

# try:
#     import razorpay
# except ImportError:
#     razorpay = None

# app = Flask(__name__)
# app.secret_key = os.environ.get("QUICKPAY_SECRET_KEY", "quickpay-step9-dev-key")
# DB_NAME = os.environ.get("QUICKPAY_DB", "quickpay_v5.db")

# RAZORPAY_KEY_ID = os.environ.get("RAZORPAY_KEY_ID", "")
# RAZORPAY_KEY_SECRET = os.environ.get("RAZORPAY_KEY_SECRET", "")


# def get_razorpay_client():
#     if razorpay and RAZORPAY_KEY_ID and RAZORPAY_KEY_SECRET:
#         return razorpay.Client(auth=(RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET))
#     return None


# def setup_database():
#     """Users, tx_ledger, aur money_requests tables banata hai."""
#     conn = sqlite3.connect(DB_NAME)
#     cursor = conn.cursor()

#     cursor.execute("""
#         CREATE TABLE IF NOT EXISTS users (
#             id INTEGER PRIMARY KEY AUTOINCREMENT,
#             name TEXT NOT NULL,
#             upi_id TEXT UNIQUE NOT NULL,
#             password_hash TEXT NOT NULL,
#             pin_hash TEXT NOT NULL,
#             balance REAL NOT NULL DEFAULT 1000.0
#         )
#     """)

#     cursor.execute("""
#         CREATE TABLE IF NOT EXISTS tx_ledger (
#             id INTEGER PRIMARY KEY AUTOINCREMENT,
#             sender_upi TEXT NOT NULL,
#             receiver_upi TEXT NOT NULL,
#             amount REAL NOT NULL,
#             tx_ref TEXT NOT NULL,
#             created_at TEXT NOT NULL
#         )
#     """)

#     cursor.execute("""
#         CREATE TABLE IF NOT EXISTS money_requests (
#             id INTEGER PRIMARY KEY AUTOINCREMENT,
#             requester_upi TEXT NOT NULL,
#             payer_upi TEXT NOT NULL,
#             amount REAL NOT NULL,
#             note TEXT NOT NULL DEFAULT '',
#             status TEXT NOT NULL DEFAULT 'PENDING',
#             created_at TEXT NOT NULL
#         )
#     """)

#     cursor.execute("SELECT COUNT(*) FROM users")
#     if cursor.fetchone()[0] == 0:
#         demo_users = [
#             (
#                 "Rahul Sharma",
#                 "rahul@quickpay",
#                 generate_password_hash("1234"),
#                 generate_password_hash("1234"),
#                 5000.0,
#             ),
#             (
#                 "Priya Verma",
#                 "priya@quickpay",
#                 generate_password_hash("1234"),
#                 generate_password_hash("1234"),
#                 3000.0,
#             ),
#         ]
#         cursor.executemany(
#             "INSERT INTO users (name, upi_id, password_hash, pin_hash, balance) VALUES (?, ?, ?, ?, ?)",
#             demo_users,
#         )

#     conn.commit()
#     conn.close()


# def get_user(upi_id):
#     conn = sqlite3.connect(DB_NAME)
#     cursor = conn.cursor()
#     cursor.execute(
#         "SELECT id, name, upi_id, password_hash, pin_hash, balance FROM users WHERE upi_id = ?",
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
#         "password_hash": row[3],
#         "pin_hash": row[4],
#         "balance": row[5],
#     }


# def get_other_users(current_upi):
#     conn = sqlite3.connect(DB_NAME)
#     cursor = conn.cursor()
#     cursor.execute(
#         "SELECT name, upi_id FROM users WHERE upi_id != ? ORDER BY name ASC LIMIT 8",
#         (current_upi,),
#     )
#     rows = cursor.fetchall()
#     conn.close()
#     return rows


# def get_pending_requests(payer_upi):
#     conn = sqlite3.connect(DB_NAME)
#     cursor = conn.cursor()
#     cursor.execute(
#         """
#         SELECT id, requester_upi, amount, note, created_at
#         FROM money_requests
#         WHERE payer_upi = ? AND status = 'PENDING'
#         ORDER BY id DESC
#         """,
#         (payer_upi,),
#     )
#     rows = cursor.fetchall()
#     conn.close()
#     return rows


# def get_user_transactions(upi_id, search_q="", tx_filter="all"):
#     conn = sqlite3.connect(DB_NAME)
#     cursor = conn.cursor()

#     sql = """
#         SELECT id, sender_upi, receiver_upi, amount, tx_ref, created_at
#         FROM tx_ledger
#         WHERE
#     """
#     params = []

#     if tx_filter == "sent":
#         sql += " sender_upi = ?"
#         params.append(upi_id)
#     elif tx_filter == "received":
#         sql += " receiver_upi = ?"
#         params.append(upi_id)
#     else:
#         sql += " (sender_upi = ? OR receiver_upi = ?)"
#         params.extend([upi_id, upi_id])

#     if search_q:
#         like_q = f"%{search_q}%"
#         sql += " AND (sender_upi LIKE ? OR receiver_upi LIKE ? OR tx_ref LIKE ?)"
#         params.extend([like_q, like_q, like_q])

#     sql += " ORDER BY id DESC LIMIT 30"
#     cursor.execute(sql, tuple(params))
#     rows = cursor.fetchall()
#     conn.close()
#     return rows


# def get_transaction_by_ref(tx_ref, user_upi):
#     conn = sqlite3.connect(DB_NAME)
#     cursor = conn.cursor()
#     cursor.execute(
#         """
#         SELECT id, sender_upi, receiver_upi, amount, tx_ref, created_at
#         FROM tx_ledger
#         WHERE tx_ref = ? AND (sender_upi = ? OR receiver_upi = ?)
#         """,
#         (tx_ref, user_upi, user_upi),
#     )
#     row = cursor.fetchone()
#     conn.close()
#     return row


# def redirect_with_msg(message, is_error=False):
#     query = urlencode({"msg": message, "err": "1" if is_error else "0"})
#     return redirect(url_for("home") + "?" + query)


# AUTH_TEMPLATE = """
# <!DOCTYPE html>
# <html lang="en">
# <head>
#   <meta charset="UTF-8" />
#   <meta name="viewport" content="width=device-width, initial-scale=1.0" />
#   <title>QuickPay — Login (Step 9)</title>
#   <script src="https://cdn.tailwindcss.com/3.4.17"></script>
# </head>
# <body class="min-h-screen bg-slate-100 text-slate-900 flex items-center justify-center p-4">
#   <main class="w-full max-w-md bg-white rounded-3xl shadow-xl border border-slate-200 overflow-hidden">
#     <header class="bg-gradient-to-r from-violet-700 to-indigo-700 text-white px-6 py-5">
#       <h1 class="text-xl font-bold">QuickPay — Step 9</h1>
#       <p class="text-xs text-violet-200 mt-0.5">Send, Request Money, QR &amp; Receipts</p>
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

#       <section class="pt-4 border-t border-slate-200">
#         <h2 class="text-sm font-semibold text-slate-800 mb-2.5">Naya Account Banayein (₹1,000 Bonus)</h2>
#         <form action="/signup" method="POST" class="space-y-3">
#           <input name="name" type="text" required placeholder="Poora Naam"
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
#             Create Secure Account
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
#   <script src="https://cdnjs.cloudflare.com/ajax/libs/qrcodejs/1.0.0/qrcode.min.js"></script>
# </head>
# <body class="min-h-screen bg-slate-100 text-slate-900 flex items-center justify-center p-4">
#   <main class="w-full max-w-md bg-white rounded-3xl shadow-xl border border-slate-200 overflow-hidden">
#     <header class="bg-gradient-to-r from-violet-700 to-indigo-700 text-white px-6 py-5 flex items-center justify-between">
#       <div>
#         <h1 class="text-lg font-bold">{{ user.name }}</h1>
#         <p class="text-xs text-violet-200">{{ user.upi_id }} • Secured</p>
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

#       <section class="bg-violet-50 border border-violet-200 rounded-2xl p-5 flex items-center justify-between gap-4">
#         <div>
#           <p class="text-xs font-semibold uppercase tracking-wider text-violet-700">Wallet Balance</p>
#           <p class="text-3xl font-bold text-slate-900 mt-1">₹{{ "{:,.2f}".format(user.balance) }}</p>
#         </div>
#         <button type="button" id="toggleQrBtn"
#           class="px-3.5 py-2 bg-white hover:bg-violet-100 text-violet-800 border border-violet-300 rounded-xl text-xs font-semibold cursor-pointer shrink-0">
#           My QR Code
#         </button>
#       </section>

#       <section id="qrCard" class="hidden bg-slate-50 border border-slate-200 rounded-2xl p-5 text-center space-y-3">
#         <p class="text-xs font-semibold uppercase tracking-wider text-slate-500">Scan to Pay {{ user.name }}</p>
#         <div id="qrcode" class="inline-block bg-white p-3 rounded-2xl border border-slate-200 shadow-sm"></div>
#         <p class="text-xs text-slate-600">UPI ID: <span class="font-semibold text-slate-900">{{ user.upi_id }}</span></p>
#       </section>

#       <!-- Incoming Pending Money Requests -->
#       {% if pending_requests %}
#         <section class="bg-amber-50 border border-amber-200 rounded-2xl p-4 space-y-3">
#           <h2 class="text-xs font-bold uppercase tracking-wider text-amber-800">
#             Pending Payment Requests ({{ pending_requests|length }})
#           </h2>
#           {% for req_id, req_upi, req_amt, req_note, req_time in pending_requests %}
#             <div class="bg-white border border-amber-200 rounded-xl p-3 space-y-2.5">
#               <div class="flex items-center justify-between text-sm">
#                 <div>
#                   <p class="font-semibold text-slate-900">{{ req_upi }} ne maange hain</p>
#                   {% if req_note %}<p class="text-xs text-slate-500">"{{ req_note }}"</p>{% endif %}
#                 </div>
#                 <span class="font-bold text-amber-700">₹{{ "{:,.2f}".format(req_amt) }}</span>
#               </div>
#               <div class="flex items-center gap-2">
#                 <form action="/requests/{{ req_id }}/pay" method="POST" class="flex-1 flex gap-2">
#                   <input name="pin" type="password" maxlength="4" required placeholder="PIN"
#                     class="w-20 px-2.5 py-1.5 rounded-lg border border-slate-300 text-xs" />
#                   <button type="submit"
#                     class="flex-1 py-1.5 bg-emerald-600 hover:bg-emerald-700 text-white font-semibold rounded-lg text-xs cursor-pointer">
#                     Pay
#                   </button>
#                 </form>
#                 <form action="/requests/{{ req_id }}/decline" method="POST">
#                   <button type="submit"
#                     class="px-3 py-1.5 bg-rose-100 hover:bg-rose-200 text-rose-800 font-semibold rounded-lg text-xs cursor-pointer">
#                     Decline
#                   </button>
#                 </form>
#               </div>
#             </div>
#           {% endfor %}
#         </section>
#       {% endif %}

#       {% if contacts %}
#         <section>
#           <p class="text-xs font-semibold uppercase tracking-wider text-slate-500 mb-2">Quick Contacts (1-Tap Fill)</p>
#           <div class="flex flex-wrap gap-2">
#             {% for c_name, c_upi in contacts %}
#               <button type="button"
#                 onclick="selectReceiver('{{ c_upi }}')"
#                 class="px-3 py-1.5 bg-slate-100 hover:bg-violet-100 hover:text-violet-800 border border-slate-200 rounded-full text-xs font-medium cursor-pointer transition">
#                 {{ c_name }}
#               </button>
#             {% endfor %}
#           </div>
#         </section>
#       {% endif %}

#       <!-- Send Money / Request Money Tabs -->
#       <section>
#         <div class="flex gap-2 mb-3 bg-slate-100 p-1 rounded-xl">
#           <button type="button" id="tabSend" onclick="switchTab('send')"
#             class="flex-1 py-2 rounded-lg text-xs font-semibold bg-white text-violet-700 shadow-sm cursor-pointer">
#             Send Money
#           </button>
#           <button type="button" id="tabRequest" onclick="switchTab('request')"
#             class="flex-1 py-2 rounded-lg text-xs font-semibold text-slate-600 cursor-pointer">
#             Request Money
#           </button>
#         </div>

#         <form id="sendForm" action="/send" method="POST" class="space-y-3">
#           <input id="receiverInput" name="receiver_upi" type="text" required
#             value="{{ pay_to }}"
#             placeholder="Receiver UPI ID (e.g. priya@quickpay)"
#             class="w-full px-4 py-2.5 rounded-xl border border-slate-300 text-sm" />
#           <div class="grid grid-cols-2 gap-3">
#             <input id="amountInput" name="amount" type="number" step="any" min="1" required placeholder="Amount (₹)"
#               class="w-full px-4 py-2.5 rounded-xl border border-slate-300 text-sm" />
#             <input name="pin" type="password" maxlength="4" required placeholder="4-digit PIN"
#               class="w-full px-4 py-2.5 rounded-xl border border-slate-300 text-sm" />
#           </div>
#           <button type="submit"
#             class="w-full py-3 bg-violet-700 hover:bg-violet-800 text-white font-semibold rounded-xl text-sm cursor-pointer">
#             Pay Securely
#           </button>
#         </form>

#         <form id="requestForm" action="/request-money" method="POST" class="hidden space-y-3">
#           <input id="payerInput" name="payer_upi" type="text" required
#             placeholder="Kisse maangna hai? (e.g. priya@quickpay)"
#             class="w-full px-4 py-2.5 rounded-xl border border-slate-300 text-sm" />
#           <div class="grid grid-cols-2 gap-3">
#             <input name="amount" type="number" step="any" min="1" required placeholder="Amount (₹)"
#               class="w-full px-4 py-2.5 rounded-xl border border-slate-300 text-sm" />
#             <input name="note" type="text" maxlength="40" placeholder="Note (e.g. Dinner)"
#               class="w-full px-4 py-2.5 rounded-xl border border-slate-300 text-sm" />
#           </div>
#           <button type="submit"
#             class="w-full py-3 bg-amber-600 hover:bg-amber-700 text-white font-semibold rounded-xl text-sm cursor-pointer">
#             Send Request
#           </button>
#         </form>
#       </section>

#       <section class="grid grid-cols-1 sm:grid-cols-2 gap-4 pt-2 border-t border-slate-200">
#         <form action="/gateway/create-order" method="POST" class="space-y-2">
#           <h3 class="text-xs font-semibold uppercase tracking-wider text-slate-500">
#             Add Money ({{ 'Razorpay' if razorpay_live else 'Test Mode' }})
#           </h3>
#           <input name="amount" type="number" step="any" min="1" required placeholder="Amount (₹)"
#             class="w-full px-3 py-2 rounded-xl border border-slate-300 text-sm" />
#           <button type="submit"
#             class="w-full py-2 bg-emerald-600 hover:bg-emerald-700 text-white font-semibold rounded-xl text-xs cursor-pointer">
#             Proceed to Pay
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

#       <section class="pt-2 border-t border-slate-200 space-y-3">
#         <h2 class="text-sm font-semibold text-slate-800">Transaction History</h2>
#         <form action="/" method="GET" class="flex flex-wrap gap-2">
#           <input name="q" type="text" value="{{ search_q }}" placeholder="Search UPI ID ya Ref..."
#             class="flex-1 min-w-[140px] px-3 py-2 rounded-xl border border-slate-300 text-xs" />
#           <select name="filter" class="px-2.5 py-2 rounded-xl border border-slate-300 text-xs bg-white">
#             <option value="all" {{ 'selected' if tx_filter == 'all' else '' }}>All</option>
#             <option value="sent" {{ 'selected' if tx_filter == 'sent' else '' }}>Sent</option>
#             <option value="received" {{ 'selected' if tx_filter == 'received' else '' }}>Received</option>
#           </select>
#           <button type="submit"
#             class="px-3 py-2 bg-violet-700 hover:bg-violet-800 text-white font-semibold rounded-xl text-xs cursor-pointer">
#             Filter
#           </button>
#         </form>

#         {% if transactions %}
#           <ul class="space-y-2.5 max-h-56 overflow-y-auto pr-1">
#             {% for tx_id, sender_upi, receiver_upi, amount, tx_ref, created_at in transactions %}
#               {% set is_credit = (receiver_upi == user.upi_id) %}
#               <li class="flex items-center justify-between p-3 rounded-xl bg-slate-50 border border-slate-200 text-sm gap-2">
#                 <div class="min-w-0">
#                   {% if sender_upi == 'GATEWAY' %}
#                     <p class="font-medium text-slate-800 truncate">Gateway Top-up</p>
#                   {% elif is_credit %}
#                     <p class="font-medium text-slate-800 truncate">From: {{ sender_upi }}</p>
#                   {% else %}
#                     <p class="font-medium text-slate-800 truncate">To: {{ receiver_upi }}</p>
#                   {% endif %}
#                   <p class="text-[11px] text-slate-500">{{ created_at }} • Ref: {{ tx_ref }}</p>
#                 </div>
#                 <div class="text-right shrink-0 space-y-1">
#                   <p class="font-bold {{ 'text-emerald-600' if is_credit else 'text-rose-600' }}">
#                     {{ '+' if is_credit else '-' }}₹{{ "{:,.2f}".format(amount) }}
#                   </p>
#                   <a href="/receipt/{{ tx_ref }}"
#                     class="inline-block text-[11px] font-semibold text-violet-700 hover:underline">
#                     Receipt →
#                   </a>
#                 </div>
#               </li>
#             {% endfor %}
#           </ul>
#         {% else %}
#           <p class="text-xs text-slate-500">Koi matching transaction nahi mila.</p>
#         {% endif %}
#       </section>
#     </div>
#   </main>

#   <script>
#     const qrCard = document.getElementById('qrCard');
#     const toggleQrBtn = document.getElementById('toggleQrBtn');
#     let qrRendered = false;

#     toggleQrBtn.addEventListener('click', function () {
#       qrCard.classList.toggle('hidden');
#       if (!qrRendered) {
#         const payLink = window.location.origin + '/?pay_to={{ user.upi_id }}';
#         new QRCode(document.getElementById('qrcode'), {
#           text: payLink,
#           width: 150,
#           height: 150
#         });
#         qrRendered = true;
#       }
#     });

#     function selectReceiver(upiId) {
#       document.getElementById('receiverInput').value = upiId;
#       document.getElementById('payerInput').value = upiId;
#     }

#     function switchTab(tab) {
#       const sendForm = document.getElementById('sendForm');
#       const reqForm = document.getElementById('requestForm');
#       const tabSend = document.getElementById('tabSend');
#       const tabReq = document.getElementById('tabRequest');
#       if (tab === 'send') {
#         sendForm.classList.remove('hidden');
#         reqForm.classList.add('hidden');
#         tabSend.classList.add('bg-white', 'text-violet-700', 'shadow-sm');
#         tabReq.classList.remove('bg-white', 'text-violet-700', 'shadow-sm');
#       } else {
#         reqForm.classList.remove('hidden');
#         sendForm.classList.add('hidden');
#         tabReq.classList.add('bg-white', 'text-violet-700', 'shadow-sm');
#         tabSend.classList.remove('bg-white', 'text-violet-700', 'shadow-sm');
#       }
#     }
#   </script>
# </body>
# </html>
# """
# RECEIPT_TEMPLATE = """
# <!DOCTYPE html>
# <html lang="en">
# <head>
#   <meta charset="UTF-8" />
#   <meta name="viewport" content="width=device-width, initial-scale=1.0" />
#   <title>Payment Receipt — {{ tx_ref }}</title>
#   <script src="https://cdn.tailwindcss.com/3.4.17"></script>
#   <style>
#     @media print { .no-print { display: none !important; } }
#   </style>
# </head>
# <body class="min-h-screen bg-slate-100 text-slate-900 flex items-center justify-center p-4">
#   <main class="w-full max-w-sm bg-white rounded-3xl shadow-xl border border-slate-200 overflow-hidden">
#     <header class="bg-emerald-600 text-white px-6 py-6 text-center">
#       <div class="w-12 h-12 bg-white/20 rounded-full flex items-center justify-center mx-auto text-2xl font-bold">✓</div>
#       <p class="text-xs uppercase tracking-wider text-emerald-100 mt-3">Payment Successful</p>
#       <h1 class="text-3xl font-bold mt-1">₹{{ "{:,.2f}".format(amount) }}</h1>
#     </header>

#     <div class="p-6 space-y-4 text-sm">
#       <div class="flex justify-between py-2 border-b border-slate-100">
#         <span class="text-slate-500">Reference ID</span>
#         <span class="font-semibold text-slate-900">{{ tx_ref }}</span>
#       </div>
#       <div class="flex justify-between py-2 border-b border-slate-100">
#         <span class="text-slate-500">From</span>
#         <span class="font-semibold text-slate-900">{{ sender_upi }}</span>
#       </div>
#       <div class="flex justify-between py-2 border-b border-slate-100">
#         <span class="text-slate-500">To</span>
#         <span class="font-semibold text-slate-900">{{ receiver_upi }}</span>
#       </div>
#       <div class="flex justify-between py-2 border-b border-slate-100">
#         <span class="text-slate-500">Date &amp; Time</span>
#         <span class="font-semibold text-slate-900">{{ created_at }}</span>
#       </div>

#       <div class="pt-3 flex gap-3 no-print">
#         <button onclick="window.print()"
#           class="flex-1 py-2.5 bg-violet-700 hover:bg-violet-800 text-white font-semibold rounded-xl text-xs cursor-pointer">
#           Print / Save PDF
#         </button>
#         <a href="/"
#           class="flex-1 py-2.5 text-center bg-slate-100 hover:bg-slate-200 text-slate-800 font-semibold rounded-xl text-xs">
#           Back to App
#         </a>
#       </div>
#     </div>
#   </main>
# </body>
# </html>
# """


# GATEWAY_TEMPLATE = """
# <!DOCTYPE html>
# <html lang="en">
# <head>
#   <meta charset="UTF-8" />
#   <meta name="viewport" content="width=device-width, initial-scale=1.0" />
#   <title>QuickPay — Test Payment Gateway</title>
#   <script src="https://cdn.tailwindcss.com/3.4.17"></script>
#   {% if razorpay_key %}
#     <script src="https://checkout.razorpay.com/v1/checkout.js"></script>
#   {% endif %}
# </head>
# <body class="min-h-screen bg-slate-900 text-slate-900 flex items-center justify-center p-4">
#   <main class="w-full max-w-sm bg-white rounded-3xl shadow-2xl overflow-hidden">
#     <header class="bg-indigo-600 text-white px-6 py-5">
#       <p class="text-xs uppercase tracking-wider text-indigo-200">
#         {{ 'Razorpay Test Checkout' if razorpay_key else 'Test Payment Gateway' }}
#       </p>
#       <h1 class="text-2xl font-bold mt-1">₹{{ "{:,.2f}".format(amount) }}</h1>
#       <p class="text-xs text-indigo-100 mt-1">Order ID: {{ order_id }}</p>
#     </header>
#     <div class="p-6 space-y-4">
#       {% if razorpay_key %}
#         <button id="rzpPayBtn"
#           class="w-full py-3 bg-indigo-600 hover:bg-indigo-700 text-white font-semibold rounded-xl text-sm cursor-pointer">
#           Pay with Razorpay (Test)
#         </button>
#         <form id="rzpForm" action="/gateway/verify" method="POST" class="hidden">
#           <input type="hidden" name="order_id" value="{{ order_id }}" />
#           <input type="hidden" name="amount" value="{{ amount }}" />
#           <input type="hidden" name="status" value="success" />
#           <input type="hidden" id="rzpPaymentId" name="razorpay_payment_id" value="" />
#         </form>
#         <script>
#           const options = {
#             key: "{{ razorpay_key }}",
#             amount: {{ (amount * 100)|int }},
#             currency: "INR",
#             name: "QuickPay Demo",
#             order_id: "{{ order_id }}",
#             handler: function (response) {
#               document.getElementById('rzpPaymentId').value = response.razorpay_payment_id;
#               document.getElementById('rzpForm').submit();
#             }
#           };
#           document.getElementById('rzpPayBtn').onclick = function () {
#             new Razorpay(options).open();
#           };
#         </script>
#       {% else %}
#         <p class="text-xs text-slate-600">
#           Built-in Test Simulator chal raha hai (Razorpay keys set karne par asli Razorpay popup khulta hai).
#         </p>
#         <form action="/gateway/verify" method="POST" class="space-y-2.5">
#           <input type="hidden" name="order_id" value="{{ order_id }}" />
#           <input type="hidden" name="amount" value="{{ amount }}" />
#           <button type="submit" name="status" value="success"
#             class="w-full py-3 bg-emerald-600 hover:bg-emerald-700 text-white font-semibold rounded-xl text-sm cursor-pointer">
#             Simulate Payment Success
#           </button>
#           <button type="submit" name="status" value="failed"
#             class="w-full py-2.5 bg-rose-100 hover:bg-rose-200 text-rose-800 font-semibold rounded-xl text-sm cursor-pointer">
#             Simulate Payment Failed
#           </button>
#         </form>
#       {% endif %}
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
#     pay_to = request.args.get("pay_to", "").strip()
#     search_q = request.args.get("q", "").strip()
#     tx_filter = request.args.get("filter", "all").strip()
#     user_upi = session.get("user_upi")

#     if not user_upi:
#         return render_template_string(AUTH_TEMPLATE, msg=msg, is_error=is_error)

#     user = get_user(user_upi)
#     if not user:
#         session.clear()
#         return render_template_string(AUTH_TEMPLATE, msg="Dobara login karein.", is_error=True)

#     contacts = get_other_users(user["upi_id"])
#     pending_requests = get_pending_requests(user["upi_id"])
#     transactions = get_user_transactions(user["upi_id"], search_q=search_q, tx_filter=tx_filter)
#     return render_template_string(
#         DASHBOARD_TEMPLATE,
#         user=user,
#         contacts=contacts,
#         pending_requests=pending_requests,
#         transactions=transactions,
#         pay_to=pay_to,
#         search_q=search_q,
#         tx_filter=tx_filter,
#         razorpay_live=bool(get_razorpay_client()),
#         msg=msg,
#         is_error=is_error,
#     )


# @app.route("/request-money", methods=["POST"])
# def request_money():
#     setup_database()
#     requester_upi = session.get("user_upi")
#     if not requester_upi:
#         return redirect_with_msg("Pehle login karein.", True)

#     payer_upi = request.form.get("payer_upi", "").lower().strip()
#     note = request.form.get("note", "").strip()
#     try:
#         amount = float(request.form.get("amount", "0"))
#     except ValueError:
#         return redirect_with_msg("Sahi amount daalein.", True)

#     if not get_user(payer_upi):
#         return redirect_with_msg(f"'{payer_upi}' naam ka user nahi mila.", True)
#     if payer_upi == requester_upi:
#         return redirect_with_msg("Khud se paise nahi maang sakte.", True)
#     if amount <= 0:
#         return redirect_with_msg("Amount ₹0 se zyada hona chahiye.", True)

#     timestamp = datetime.now().strftime("%d-%m-%Y %I:%M %p")
#     conn = sqlite3.connect(DB_NAME)
#     conn.execute(
#         "INSERT INTO money_requests (requester_upi, payer_upi, amount, note, status, created_at) VALUES (?, ?, ?, ?, 'PENDING', ?)",
#         (requester_upi, payer_upi, amount, note, timestamp),
#     )
#     conn.commit()
#     conn.close()
#     return redirect_with_msg(f"₹{amount:,.2f} ki payment request '{payer_upi}' ko bhej di gayi!")


# @app.route("/requests/<int:req_id>/pay", methods=["POST"])
# def pay_request(req_id):
#     setup_database()
#     payer_upi = session.get("user_upi")
#     if not payer_upi:
#         return redirect_with_msg("Pehle login karein.", True)

#     pin = request.form.get("pin", "").strip()
#     payer = get_user(payer_upi)

#     conn = sqlite3.connect(DB_NAME)
#     cursor = conn.cursor()
#     cursor.execute(
#         "SELECT requester_upi, amount FROM money_requests WHERE id = ? AND payer_upi = ? AND status = 'PENDING'",
#         (req_id, payer_upi),
#     )
#     row = cursor.fetchone()
#     if not row:
#         conn.close()
#         return redirect_with_msg("Request nahi mili ya pehle hi process ho chuki hai.", True)

#     requester_upi, amount = row
#     if not check_password_hash(payer["pin_hash"], pin):
#         conn.close()
#         return redirect_with_msg("Galat UPI PIN! Request pay nahi hui.", True)
#     if amount > payer["balance"]:
#         conn.close()
#         return redirect_with_msg("Insufficient balance!", True)

#     tx_ref = "QP" + uuid.uuid4().hex[:8].upper()
#     timestamp = datetime.now().strftime("%d-%m-%Y %I:%M %p")
#     try:
#         conn.execute("BEGIN")
#         conn.execute("UPDATE users SET balance = balance - ? WHERE upi_id = ?", (amount, payer_upi))
#         conn.execute("UPDATE users SET balance = balance + ? WHERE upi_id = ?", (amount, requester_upi))
#         conn.execute("UPDATE money_requests SET status = 'PAID' WHERE id = ?", (req_id,))
#         conn.execute(
#             "INSERT INTO tx_ledger (sender_upi, receiver_upi, amount, tx_ref, created_at) VALUES (?, ?, ?, ?, ?)",
#             (payer_upi, requester_upi, amount, tx_ref, timestamp),
#         )
#         conn.commit()
#     except Exception:
#         conn.rollback()
#         conn.close()
#         return redirect_with_msg("Technical error! Paisa nahi kata.", True)

#     conn.close()
#     return redirect_with_msg(f"Request paid! ₹{amount:,.2f} '{requester_upi}' ko bhej diye gaye.")
# @app.route("/requests/<int:req_id>/decline", methods=["POST"])
# def decline_request(req_id):
#     setup_database()
#     payer_upi = session.get("user_upi")
#     if not payer_upi:
#         return redirect_with_msg("Pehle login karein.", True)

#     conn = sqlite3.connect(DB_NAME)
#     conn.execute(
#         "UPDATE money_requests SET status = 'DECLINED' WHERE id = ? AND payer_upi = ? AND status = 'PENDING'",
#         (req_id, payer_upi),
#     )
#     conn.commit()
#     conn.close()
#     return redirect_with_msg("Payment request decline kar di gayi.")


# @app.route("/receipt/<tx_ref>")
# def receipt(tx_ref):
#     setup_database()
#     user_upi = session.get("user_upi")
#     if not user_upi:
#         return redirect_with_msg("Receipt dekhne ke liye login karein.", True)

#     row = get_transaction_by_ref(tx_ref, user_upi)
#     if not row:
#         return redirect_with_msg("Receipt nahi mili.", True)

#     _, sender_upi, receiver_upi, amount, ref, created_at = row
#     return render_template_string(
#         RECEIPT_TEMPLATE,
#         sender_upi=sender_upi,
#         receiver_upi=receiver_upi,
#         amount=amount,
#         tx_ref=ref,
#         created_at=created_at,
#     )


# @app.route("/login", methods=["POST"])
# def login():
#     setup_database()
#     upi_id = request.form.get("upi_id", "").lower().strip()
#     password = request.form.get("password", "").strip()
#     user = get_user(upi_id)

#     if not user or not check_password_hash(user["password_hash"], password):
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
#         return redirect_with_msg("Naam, valid UPI ID, aur password zaroori hai.", True)
#     if not (upi_pin.isdigit() and len(upi_pin) == 4):
#         return redirect_with_msg("UPI PIN 4 digits ka number hona chahiye.", True)
#     if get_user(upi_id):
#         return redirect_with_msg("Yeh UPI ID pehle se registered hai.", True)

#     conn = sqlite3.connect(DB_NAME)
#     cursor = conn.cursor()
#     cursor.execute(
#         "INSERT INTO users (name, upi_id, password_hash, pin_hash, balance) VALUES (?, ?, ?, ?, 1000.0)",
#         (name, upi_id, generate_password_hash(password), generate_password_hash(upi_pin)),
#     )
#     conn.commit()
#     conn.close()

#     session["user_upi"] = upi_id
#     return redirect_with_msg("Secure account ban gaya! ₹1,000.00 welcome balance mil gaya.")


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
#         return redirect_with_msg(f"'{receiver_upi}' naam ka user nahi mila.", True)
#     if receiver_upi == sender_upi:
#         return redirect_with_msg("Khud ko paise nahi bhej sakte.", True)
#     if amount <= 0:
#         return redirect_with_msg("Amount ₹0 se zyada hona chahiye.", True)
#     if not check_password_hash(sender["pin_hash"], pin):
#         return redirect_with_msg("Galat UPI PIN! Payment cancel ho gaya.", True)
#     if amount > sender["balance"]:
#         return redirect_with_msg(f"Insufficient balance! Wallet mein ₹{sender['balance']:,.2f} hain.", True)

#     tx_ref = "QP" + uuid.uuid4().hex[:8].upper()
#     timestamp = datetime.now().strftime("%d-%m-%Y %I:%M %p")

#     conn = sqlite3.connect(DB_NAME)
#     try:
#         conn.execute("BEGIN")
#         conn.execute("UPDATE users SET balance = balance - ? WHERE upi_id = ?", (amount, sender_upi))
#         conn.execute("UPDATE users SET balance = balance + ? WHERE upi_id = ?", (amount, receiver_upi))
#         conn.execute(
#             "INSERT INTO tx_ledger (sender_upi, receiver_upi, amount, tx_ref, created_at) VALUES (?, ?, ?, ?, ?)",
#             (sender_upi, receiver_upi, amount, tx_ref, timestamp),
#         )
#         conn.commit()
#     except Exception:
#         conn.rollback()
#         conn.close()
#         return redirect_with_msg("Technical error! Paisa nahi kata.", True)

#     conn.close()
#     return redirect_with_msg(f"Success! ₹{amount:,.2f} '{receiver_upi}' ko bhej diye gaye (Ref: {tx_ref}).")


# @app.route("/gateway/create-order", methods=["POST"])
# def create_gateway_order():
#     setup_database()
#     if not session.get("user_upi"):
#         return redirect_with_msg("Pehle login karein.", True)

#     try:
#         amount = float(request.form.get("amount", "0"))
#     except ValueError:
#         return redirect_with_msg("Sahi amount daalein.", True)
#     if amount <= 0:
#         return redirect_with_msg("Amount ₹0 se zyada hona chahiye.", True)

#     client = get_razorpay_client()
#     if client:
#         order = client.order.create({"amount": int(amount * 100), "currency": "INR", "payment_capture": 1})
#         return render_template_string(
#             GATEWAY_TEMPLATE,
#             amount=amount,
#             order_id=order["id"],
#             razorpay_key=RAZORPAY_KEY_ID,
#         )
#     order_id = "order_QP_" + uuid.uuid4().hex[:8].upper()
#     return render_template_string(GATEWAY_TEMPLATE, amount=amount, order_id=order_id, razorpay_key="")


# @app.route("/gateway/verify", methods=["POST"])
# def verify_gateway_payment():
#     setup_database()
#     user_upi = session.get("user_upi")
#     if not user_upi:
#         return redirect_with_msg("Pehle login karein.", True)

#     status = request.form.get("status")
#     order_id = request.form.get("order_id", "")
#     rzp_payment_id = request.form.get("razorpay_payment_id", "").strip()
#     try:
#         amount = float(request.form.get("amount", "0"))
#     except ValueError:
#         return redirect_with_msg("Invalid amount.", True)

#     if status != "success":
#         return redirect_with_msg(f"Payment failed for {order_id}. Paisa add nahi hua.", True)

#     pay_ref = rzp_payment_id or ("pay_" + uuid.uuid4().hex[:8].upper())
#     timestamp = datetime.now().strftime("%d-%m-%Y %I:%M %p")
#     conn = sqlite3.connect(DB_NAME)
#     conn.execute("UPDATE users SET balance = balance + ? WHERE upi_id = ?", (amount, user_upi))
#     conn.execute(
#         "INSERT INTO tx_ledger (sender_upi, receiver_upi, amount, tx_ref, created_at) VALUES ('GATEWAY', ?, ?, ?, ?)",
#         (user_upi, amount, pay_ref, timestamp),
#     )
#     conn.commit()
#     conn.close()
#     return redirect_with_msg(f"₹{amount:,.2f} Gateway se add ho gaye! (Ref: {pay_ref})")


# @app.route("/change-pin", methods=["POST"])
# def change_pin():
#     setup_database()
#     user_upi = session.get("user_upi")
#     if not user_upi:
#         return redirect_with_msg("Pehle login karein.", True)

#     old_pin = request.form.get("old_pin", "").strip()
#     new_pin = request.form.get("new_pin", "").strip()
#     user = get_user(user_upi)

#     if not check_password_hash(user["pin_hash"], old_pin):
#         return redirect_with_msg("Purana UPI PIN galat hai.", True)
#     if not (new_pin.isdigit() and len(new_pin) == 4):
#         return redirect_with_msg("Naya PIN 4 digits ka number hona chahiye.", True)

#     conn = sqlite3.connect(DB_NAME)
#     conn.execute(
#         "UPDATE users SET pin_hash = ? WHERE upi_id = ?",
#         (generate_password_hash(new_pin), user_upi),
#     )
#     conn.commit()
#     conn.close()
#     return redirect_with_msg("UPI PIN securely update ho gaya!")


# if __name__ == "__main__":
#     setup_database()
#     port = int(os.environ.get("PORT", 5000))
#     debug = os.environ.get("FLASK_DEBUG", "1") == "1"
#     app.run(host="0.0.0.0", port=port, debug=debug)