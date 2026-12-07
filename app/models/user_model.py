from app.models.product_model import db
from werkzeug.security import generate_password_hash, check_password_hash
import datetime


class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(30), nullable=False, unique=True)
    email = db.Column(db.String(120), nullable=False, unique=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='user')  # 'user' atau 'admin'
    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.datetime.now(datetime.timezone.utc)
    )

    def set_password(self, raw_password):
        # Hashing satu arah PBKDF2-HMAC-SHA256 + salt unik (metode ditulis eksplisit; bawaan Werkzeug 3 adalah scrypt).
        # Password asli tidak pernah disimpan. check_password_hash tetap bisa memverifikasi hash lama (mis. scrypt).
        self.password_hash = generate_password_hash(raw_password, method="pbkdf2:sha256")

    def check_password(self, raw_password):
        return check_password_hash(self.password_hash, raw_password)

    def to_dict(self):
        # password_hash sengaja TIDAK disertakan
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "role": self.role
        }
