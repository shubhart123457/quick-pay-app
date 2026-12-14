QuickPay — Step 9
A Flask-based demo wallet and payment-flow project built with Python, SQLite, and a simple responsive web interface.


QuickPay demonstrates common digital-wallet concepts such as user registration, wallet balances, transfers between demo users, payment requests, transaction history, QR-code payment links, receipts, and an optional Razorpay checkout integration.
Important: This repository is a learning/demo project. It is not a real UPI app, bank, or production payment service. The built-in gateway is a simulator unless Razorpay test credentials are configured. Do not use real customer funds or sensitive personal data.


Features
- Account registration and login using a UPI-style demo ID.
- Password and PIN hashing with Werkzeug security helpers.
- Demo wallet balance for each account.
- Send money between registered QuickPay demo users.
- Request money from another user, with pending, paid, and declined states.
- Transaction history with sent/received filters and text search.
- Payment receipts with a print / save-as-PDF option.
- QR-code payment link for a user's QuickPay profile.
- Add-money flow with a built-in test simulator and optional Razorpay checkout.
- SQLite storage for users, transactions, and payment requests.

- 
Tech stack
- Python
- Flask
- SQLite
- Werkzeug password hashing
- Tailwind CSS (loaded from CDN)
- QRCode.js (loaded from CDN)
- Optional: Razorpay Python SDK

- 
Demo accounts
The application seeds these accounts when the database is first created and the users table is empty:
Name	Demo UPI ID	Password	PIN	Starting balance
Rahul Sharma	rahul@quickpay	1234	1234	₹5,000
Priya Verma	priya@quickpay	1234	1234	₹3,000


New accounts receive a demo welcome balance of ₹1,000.

These credentials are public demo credentials. Never reuse them for a real service.
Requirements
- Python 3.9 or newer
- pip
Core dependency:
pip install Flask
Optional Razorpay dependency:
pip install razorpay
Run locally
1. Clone the repository:
   git clone https://github.com/shubhart123457/quick-pay-app
   cd quickpay
2. Create and activate a virtual environment (recommended):
   Windows
   py -m venv .venv
   .venv\Scripts\activate
   macOS / Linux
   python3 -m venv .venv
   source .venv/bin/activate
3. Install dependencies:
   pip install Flask
4. Start the app:
   python quickpay9.py
5. Open http://127.0.0.1:5000 in your browser.
Important note about the uploaded source file
The quickpay9.py file supplied for this documentation appears to have its Python code commented out. A fully commented file will not start the Flask application. Uncomment the intended source code before running it, then test the app locally.
Configuration
The app reads the following environment variables:
Variable	Purpose	Default
QUICKPAY_SECRET_KEY	Flask session signing key	Development fallback in source
QUICKPAY_DB	SQLite database filename	quickpay_v5.db
RAZORPAY_KEY_ID	Razorpay key ID	Empty
RAZORPAY_KEY_SECRET	Razorpay key secret	Empty
PORT	Web server port	5000
FLASK_DEBUG	Flask debug setting (1 enables it in source)	1


Example (PowerShell):
$env:QUICKPAY_SECRET_KEY = "replace-with-a-long-random-secret"
$env:QUICKPAY_DB = "quickpay_v5.db"
$env:FLASK_DEBUG = "0"
python quickpay9.py
For Razorpay test checkout, install the optional SDK and set your test key ID and secret as environment variables. Never commit API secrets to GitHub.
Project flow
1. A user signs up or logs in with a QuickPay demo ID.
2. The dashboard displays the user's demo wallet balance and payment activity.
3. The user can send money, request money, or respond to an incoming request.
4. Successful demo transfers are recorded in the SQLite transaction ledger.
5. Users can search/filter transactions and open a receipt using its reference ID.
6. The add-money page uses the built-in simulator unless Razorpay credentials are configured.
Current scope and limitations
- This is a local demonstration of wallet logic, not a connection to the NPCI UPI network or a bank.
- The built-in test gateway simulates payment success/failure; it does not move real money.
- The source includes an optional Razorpay checkout flow, but it must be properly configured and independently security-reviewed before any real integration.
- The current implementation should be treated as a prototype, not as audited financial software.
Security checklist before any public or production deployment
The current source is for learning and experimentation. Before exposing it to the internet or handling real payments, address at least the following:
- Use a strong secret key from environment variables; remove the development fallback.
- Disable debug mode in every non-local environment.
- Implement CSRF protection for state-changing forms.
- Add server-side Razorpay signature verification and verify payment/order details before crediting a wallet. Do not trust a browser-submitted status=success value.
- Use robust transaction handling, validation, rate limits, and authentication/session protections.
- Add authorization checks and security tests for every payment and request endpoint.
- Use a proper payment-provider/webhook reconciliation design; never treat a demo balance as withdrawable money.
- Review privacy, logging, deployment, and applicable financial regulations.
Roadmap ideas
- Separate templates, routes, and database logic into maintainable modules.
- Add automated tests for registration, transfers, requests, and receipts.
- Add CSRF protection, rate limiting, and stronger input validation.
- Add verified payment webhooks and reconciliation for a properly configured payment integration.
- Add deployment documentation and a production configuration.
License
No license is specified in the supplied source. Add a LICENSE file before allowing others to reuse, modify, or distribute this project.
Project: QuickPay
Current source file: quickpay9.py
Milestone represented by this code: Step 9 — Send Money, Request Money, QR & Receipts
