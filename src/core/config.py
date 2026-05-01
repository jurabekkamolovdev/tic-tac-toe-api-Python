import os

class Config:
    # Ma'lumotlar bazasi URL. Avval DATABASE_URL ni qidiradi, bo'lmasa SQLite ga tushadi.
    # Bu hamma muhitda (Windows/Linux) muammosiz ishlashini ta'minlaydi.
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'sqlite:///tictactoe.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Kelajakda JWT yoki session ishlatsak kerak bo'lishi mumkin
    SECRET_KEY = os.getenv('SECRET_KEY', 'default_super_secret_key_123')
