import sqlite3

def get_balance(account_number, owner):
    try:
        con = sqlite3.connect('bank.db')
        cur = con.cursor()
        cur.execute('''
            SELECT balance FROM accounts where id=? and owner=?''', 
            (account_number, owner))
        row = cur.fetchone()
        if row is None:
            return 0
        return row[0]
    finally:
        con.close()

def do_transfer(source, target, amount, owner):
    try:
        con = sqlite3.connect('bank.db')
        cur = con.cursor()
        cur.execute('''
            SELECT balance FROM accounts where id=? AND owner=?''', # added ownership check
            (source, owner)) # Ensure the source account belongs to this user
        
        row = cur.fetchone()
        if row is None: # Account doesn't exist / user doesnt own it
            return False
        if row[0] < amount:
            return False # Not enough balance
        
        cur.execute('SELECT 1 FROM accounts WHERE id = ?', # Ensure target account exists
                    (target,))
        if cur.fetchone() is None:
            return False
        
        cur.execute("BEGIN IMMEDIATE") # Lock to prevent race conditions
        # Remove balance from source account and add to target account
        cur.execute(''' 
            UPDATE accounts SET balance=balance-? where id=?''',
            (amount, source))
        cur.execute('''
            UPDATE accounts SET balance=balance+? where id=?''',
            (amount, target))
        con.commit()
        return True
    
    except sqlite3.Error: # Undo changes if anything goes wrong
        con.rollback() 
        return False
    finally:
        con.close()