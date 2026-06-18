import secrets
import string
from flask import render_template, request, jsonify
from flask_login import login_required
from app.generator import generator_bp
from app import csrf

def generate_password(length=16, use_upper=True, use_lower=True, 
                     use_digits=True, use_symbols=True, exclude_ambiguous=False):
    chars = ''
    if use_upper:
        chars += string.ascii_uppercase
    if use_lower:
        chars += string.ascii_lowercase
    if use_digits:
        chars += string.digits
    if use_symbols:
        chars += string.punctuation
    
    if exclude_ambiguous:
        ambiguous = '0O1lI'
        chars = ''.join(c for c in chars if c not in ambiguous)
    
    if not chars:
        chars = string.ascii_letters + string.digits
    
    return ''.join(secrets.choice(chars) for _ in range(length))

def check_password_strength(password):
    score = 0
    if len(password) >= 8:
        score += 1
    if len(password) >= 12:
        score += 1
    if any(c.isupper() for c in password):
        score += 1
    if any(c.islower() for c in password):
        score += 1
    if any(c.isdigit() for c in password):
        score += 1
    if any(c in string.punctuation for c in password):
        score += 1
    
    if score <= 2:
        return 'weak', 'red'
    elif score <= 3:
        return 'fair', 'orange'
    elif score <= 4:
        return 'strong', 'green'
    else:
        return 'very strong', 'darkgreen'

@generator_bp.route('/generator')
@login_required
def generator():
    return render_template('generate.html')

@generator_bp.route('/api/generate', methods=['POST'])
@login_required
@csrf.exempt
def api_generate():
    data = request.get_json()
    length = data.get('length', 16)
    use_upper = data.get('use_upper', True)
    use_lower = data.get('use_lower', True)
    use_digits = data.get('use_digits', True)
    use_symbols = data.get('use_symbols', True)
    exclude_ambiguous = data.get('exclude_ambiguous', False)
    
    password = generate_password(length, use_upper, use_lower, 
                                use_digits, use_symbols, exclude_ambiguous)
    strength, color = check_password_strength(password)
    
    return jsonify({
        'password': password,
        'strength': strength,
        'color': color
    })

