import sqlite3
from datetime import datetime, timedelta
from passlib.hash import pbkdf2_sha256
from flask import request, g
from collections import defaultdict
import jwt
import time
import random
login_attempts = defaultdict(list)
SECRET = 'bfg28y7efg238re7r6t32gfo23vfy7237yibdyo238do2v3'

def get_user_with_credentials(email, password):
    # Block brute force attacks -> allow max 5 attempts and reset after 60 seconds
    now = time.time()
    login_attempts[email] = [t for t in login_attempts[email] if now - t < 60] # Remove attempts that are older than 60 seconds
    if len(login_attempts[email]) >= 5: # Block if too many attempts
        return None
    try:
        con = sqlite3.connect('bank.db')
        cur = con.cursor()
        cur.execute('''
            SELECT email, name, password FROM users where email=?''',
            (email,))
        row = cur.fetchone()
        if row is None:
            pbkdf2_sha256.verify(password, pbkdf2_sha256.hash("dummy")) # User enumeration defense: hash a dummy password to avoid timing differences
            time.sleep(random.uniform(0,0.3)) # Wait a random amount of time to make timing attacks even more difficult, but not too long to avoid performance trade-offs
            login_attempts[email].append(now) # User not found -> record attempt
            return None
        
        email, name, hash = row
        if not pbkdf2_sha256.verify(password, hash):
            time.sleep(random.uniform(0,0.3))
            login_attempts[email].append(now) # Wrong password -> record attempt
            return None
        return {"email": email, "name": name, "token": create_token(email)}
    finally:
        con.close()

def logged_in(): # read token and verify it is still correct
    token = request.cookies.get('auth_token')
    if not token: # Prevent crashes -> if cookie doesn't exist just return False
     return False
    try:
        data = jwt.decode(token, SECRET, algorithms=['HS256']) # Verify JWT signature and expiration, to ensure it hasn't expired/ been tampered with
        g.user = data['sub']
        return True
    except jwt.InvalidTokenError:
        return False

def create_token(email):
    now = datetime.utcnow()
    payload = {'sub': email, 'iat': now, 'exp': now + timedelta(minutes=60)}
    token = jwt.encode(payload, SECRET, algorithm='HS256')
    return token