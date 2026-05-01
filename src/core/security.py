import bcrypt
import base64
from functools import wraps
from flask import request, jsonify
from models.user import User

def hash_password(password: str) -> str:
    """Parolni bcrypt yordamida heshlash"""
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')

def check_password(hashed_password: str, plain_password: str) -> bool:
    """Kiritilgan parolni heshlangan parol bilan solishtirish"""
    return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))

def auth_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get('Authorization')
        if not auth_header:
            return jsonify({'message': 'Avtorizatsiya talab qilinadi!'}), 401
        
        try:
            # Kutish formati: "Basic base64(login:password)"
            if not auth_header.startswith("Basic "):
                raise ValueError("Note valid token")
                
            token = auth_header.split(" ")[1]
            decoded_data = base64.b64decode(token).decode('utf-8')
            username, password = decoded_data.split(':', 1)
            
            user = User.query.filter_by(login=username).first()
            if not user or not check_password(user.password, password):
                raise Exception("User not found or password incorrect")
        except Exception:
            return jsonify({'message': 'Login yoki parol xato!'}), 401

        return f(current_user=user, *args, **kwargs)
    return decorated
