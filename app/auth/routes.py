from flask import render_template, redirect, url_for, flash, request, session
from flask_login import login_user, logout_user, login_required, current_user
import bcrypt
from app import db
from app.auth import auth_bp
from app.auth.forms import RegistrationForm, LoginForm
from app.models import User, EncryptionKey
from app.encryption import encryption_manager

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('passwords.dashboard'))
    
    form = RegistrationForm()
    if form.validate_on_submit():
        password_hash = bcrypt.hashpw(form.password.data.encode(), bcrypt.gensalt())
        
        fernet_key = encryption_manager.generate_fernet_key()
        encrypted_key, salt = encryption_manager.encrypt_fernet_key(fernet_key, form.password.data)
        
        user = User(
            username=form.username.data,
            email=form.email.data,
            password_hash=password_hash.decode()
        )
        db.session.add(user)
        db.session.flush()
        
        enc_key = EncryptionKey(
            user_id=user.id,
            encrypted_key=encrypted_key,
            salt=salt
        )
        db.session.add(enc_key)
        db.session.commit()
        
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('auth.login'))
    
    return render_template('register.html', form=form)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('passwords.dashboard'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter(
            (User.username == form.username.data) | 
            (User.email == form.username.data)
        ).first()
        
        if user and bcrypt.checkpw(form.password.data.encode(), user.password_hash.encode()):
            login_user(user)
            
            fernet_key = encryption_manager.decrypt_fernet_key(
                user.encryption_key.encrypted_key, 
                form.password.data,
                user.encryption_key.salt
            )
            session['encryption_key'] = fernet_key.decode()
            
            flash('Login successful!', 'success')
            next_page = request.args.get('next')
            return redirect(next_page or url_for('passwords.dashboard'))
        
        flash('Invalid username/email or password.', 'danger')
    
    return render_template('login.html', form=form)

@auth_bp.route('/logout')
@login_required
def logout():
    session.pop('encryption_key', None)
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('auth.login'))
