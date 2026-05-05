from flask import Flask, request, make_response, redirect, render_template, g, abort
from user_service import get_user_with_credentials, logged_in
from flask_wtf.csrf import CSRFProtect
from account_service import get_balance, do_transfer

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secrettokensecrettoken'
csrf = CSRFProtect(app) # CSRF protection to ensure all post requests include a valid token

@app.route("/", methods=['GET'])
def home():
    if not logged_in():
        return render_template("login.html")
    return redirect('/dashboard')

@app.route("/login", methods=["POST"])
def login():
    email = request.form.get("email")
    password = request.form.get("password")
    user = get_user_with_credentials(email, password)
    if not user: # Use "invalid credentials" so user cannot tell if password is wrong or username.
        return render_template("login.html", error="Invalid credentials")
    response = make_response(redirect("/dashboard"))
    response.set_cookie("auth_token", 
                        user["token"],
                        httponly=True, # Helps against XSS by preventing Javascript
                        samesite="Lax", # helps against CSRF by blocking cross-site cookies
                        secure=True, # Ensure cookies are sent only through https, helping against XSS attacks
                        max_age=3600) # Expire after one hour
    return response, 303

@app.route("/logout", methods=['GET'])
def logout():
    response = make_response(redirect("/dashboard"))
    response.delete_cookie('auth_token')
    return response, 303

@app.route("/dashboard", methods=['GET'])
def dashboard():
    if not logged_in():
        return render_template("login.html")
    return render_template("dashboard.html", email=g.user)

@app.route("/details", methods=['GET'])
def details():
    if not logged_in():
        return render_template("login.html")
    account_number = request.args['account']
    balance = get_balance(account_number, g.user)

    if balance is None: # Prevent viewing other accounts
        abort(403, "Unauthorized access to account")

    return render_template(
        "details.html",
        user=g.user,
        account_number=account_number,
        balance=balance
)

@app.route("/transfer", methods=["GET", "POST"])
def transfer():
    if not logged_in():
        return render_template("login.html")
    
    if request.method == "GET":
        return render_template("transfer.html")
    # POST request (user clicked Submit)
    source = request.form.get("from")
    target = request.form.get("to")
    if not source or not target: # Input validation defense, ensure only valid account id's are processed
        abort(400, "Invalid account input")
    
    try:
        amount = int(request.form.get("amount"))
    except (TypeError, ValueError): # allow only numbers
        abort(400, "Input must be a number")
        
    if amount < 0: # only allow transfers between 0 and 1000
        abort(400, "Amount must be larger than 0")
    if amount > 1000:
        abort(400, "Amount must be smaller than 1000")

    available_balance = get_balance(source, g.user)
    if available_balance is None: # Ensure you have access & enough balance for the transfer
        abort(404, "Account not found")
    if amount > available_balance:
        abort(400, "You don't have that much")

    if do_transfer(source, target, amount, g.user):
        return render_template(
            "transfer.html",
            message="Pizza transfer completed successfully!"
    )
    else:
        abort(400, "Something bad happened")
