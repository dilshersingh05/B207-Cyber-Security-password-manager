from flask import render_template, redirect, url_for, flash, session, request
from flask_login import login_required, current_user
from app import db
from app.passwords import passwords_bp
from app.passwords.forms import PasswordForm
from app.models import Password
from app.encryption import encryption_manager

@passwords_bp.route('/')
@login_required
def dashboard():
    passwords = Password.query.filter_by(user_id=current_user.id).all()
    
    key = session.get('encryption_key')
    if key:
        key = key.encode()
    
    decrypted_passwords = []
    for pwd in passwords:
        try:
            username = encryption_manager.decrypt_data(pwd.username_encrypted, key)
            decrypted_passwords.append({
                'id': pwd.id,
                'title': pwd.title,
                'username': username,
                'category': pwd.category,
                'updated_at': pwd.updated_at
            })
        except:
            decrypted_passwords.append({
                'id': pwd.id,
                'title': pwd.title,
                'username': '***',
                'category': pwd.category,
                'updated_at': pwd.updated_at
            })
    
    return render_template('dashboard.html', passwords=decrypted_passwords)

@passwords_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add_password():
    form = PasswordForm()
    if form.validate_on_submit():
        key = session.get('encryption_key').encode()
        
        username_encrypted = encryption_manager.encrypt_data(form.username.data, key)
        password_encrypted = encryption_manager.encrypt_data(form.password.data, key)
        notes_encrypted = encryption_manager.encrypt_data(form.notes.data, key) if form.notes.data else None
        
        password = Password(
            user_id=current_user.id,
            title=form.title.data,
            username_encrypted=username_encrypted,
            password_encrypted=password_encrypted,
            url=form.url.data,
            notes_encrypted=notes_encrypted,
            category=form.category.data
        )
        db.session.add(password)
        db.session.commit()
        
        flash('Password added successfully!', 'success')
        return redirect(url_for('passwords.dashboard'))
    
    return render_template('add_password.html', form=form)

@passwords_bp.route('/password/<int:password_id>')
@login_required
def view_password(password_id):
    password = Password.query.get_or_404(password_id)
    if password.user_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('passwords.dashboard'))
    
    key = session.get('encryption_key').encode()
    
    username = encryption_manager.decrypt_data(password.username_encrypted, key)
    decrypted_password = encryption_manager.decrypt_data(password.password_encrypted, key)
    notes = encryption_manager.decrypt_data(password.notes_encrypted, key) if password.notes_encrypted else None
    
    return render_template('view_password.html', 
                         password=password,
                         username=username,
                         decrypted_password=decrypted_password,
                         notes=notes)

@passwords_bp.route('/password/<int:password_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_password(password_id):
    password = Password.query.get_or_404(password_id)
    if password.user_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('passwords.dashboard'))
    
    key = session.get('encryption_key').encode()
    
    form = PasswordForm()
    if form.validate_on_submit():
        password.title = form.title.data
        password.username_encrypted = encryption_manager.encrypt_data(form.username.data, key)
        password.password_encrypted = encryption_manager.encrypt_data(form.password.data, key)
        password.url = form.url.data
        password.notes_encrypted = encryption_manager.encrypt_data(form.notes.data, key) if form.notes.data else None
        password.category = form.category.data
        
        db.session.commit()
        flash('Password updated successfully!', 'success')
        return redirect(url_for('passwords.view_password', password_id=password.id))
    
    elif request.method == 'GET':
        form.title.data = password.title
        form.username.data = encryption_manager.decrypt_data(password.username_encrypted, key)
        form.password.data = encryption_manager.decrypt_data(password.password_encrypted, key)
        form.url.data = password.url
        form.notes.data = encryption_manager.decrypt_data(password.notes_encrypted, key) if password.notes_encrypted else None
        form.category.data = password.category
    
    return render_template('edit_password.html', form=form, password=password)

@passwords_bp.route('/password/<int:password_id>/delete', methods=['POST'])
@login_required
def delete_password(password_id):
    password = Password.query.get_or_404(password_id)
    if password.user_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('passwords.dashboard'))
    
    db.session.delete(password)
    db.session.commit()
    
    flash('Password deleted successfully!', 'success')
    return redirect(url_for('passwords.dashboard'))
