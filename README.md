# Secure Password Manager

A secure password manager built with Flask that stores encrypted credentials and provides a web interface for managing passwords.

## Features

- User registration and authentication
- Secure password storage with Fernet encryption
- Password generator with customizable options
- Clean, responsive web interface
- CSRF protection and secure session management

## Setup

1. Clone the repository
2. Create virtual environment:
   ```bash
   python -m venv venv
   venv\Scripts\activate  # Windows
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run the application:
   ```bash
   python run.py
   ```

5. Access the application at http://localhost:5000

## Security Features

- Passwords encrypted with Fernet (AES-128-CBC)
- Master password hashed with bcrypt
- CSRF protection on all forms
- Secure session management
- SQL injection prevention via SQLAlchemy ORM

## Project Structure

```
password_manager/
├── app/
│   ├── __init__.py
│   ├── models.py
│   ├── encryption/
│   ├── auth/
│   ├── passwords/
│   ├── generator/
│   ├── templates/
│   └── static/
├── database/
├── config.py
├── requirements.txt
└── run.py
```
