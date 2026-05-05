# Pizza banking web app

## Overview

This is a secure Flask-based webapp that simulates a banking system where users hold a savings and checking account, and can transfer pizza slices between accounts and between users.

## Security features

-Passwords are hashed using PBKDF2 with salt

-Plaintext passwords are never stored

-Users are authenticated with JWT tokens, which expire and are stored in HTTPonly cookies.

-General authorization

-CSRF protection using Flask-WTF

-XSS protection using Jinja2

-SQL Injection protection using parameterized SQL

-User enumeration protection using dummy hashing and random delays

-Brute force protection using rate limiting


