import os
from flask import Flask
from dotenv import load_dotenv

from extensions import db, bcrypt, jwt
from models import TokenBlocklist
from routes import api_bp

# Load environment variables dari file .env
load_dotenv()

def create_app():
    app = Flask(__name__)
    
    # Konfigurasi aplikasi
    app.config['SECRET_KEY'] = os.environ.get('FLASK_SECRET_KEY', 'default-secret-key')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URI', 'sqlite:///app.db') # Fallback ke sqlite jika env gagal
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['JWT_SECRET_KEY'] = os.environ.get('JWT_SECRET_KEY', 'default-jwt-secret-key')
    
    # Inisialisasi extensions dengan app
    db.init_app(app)
    bcrypt.init_app(app)
    jwt.init_app(app)
    
    # Registrasi blueprint untuk routing
    app.register_blueprint(api_bp, url_prefix='/api')
    
    # Callback untuk mengecek blocklist
    @jwt.token_in_blocklist_loader
    def check_if_token_revoked(jwt_header, jwt_payload: dict) -> bool:
        jti = jwt_payload["jti"]
        token = db.session.query(TokenBlocklist.id).filter_by(jti=jti).scalar()
        return token is not None
    
    # Membuat tabel di database otomatis jika belum ada
    with app.app_context():
        db.create_all()
        
    @app.route('/')
    def index():
        return "Welcome to Toko Payment API"
        
    return app

if __name__ == '__main__':
    app = create_app()
    # Jalankan server di host 0.0.0.0 agar bisa diakses, port 5000
    app.run(host='0.0.0.0', port=5000, debug=True)
