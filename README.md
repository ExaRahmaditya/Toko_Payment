# Toko Payment API

Sistem RESTful API untuk Toko Online yang dibangun dengan Flask dan SQLite. Project ini dirancang dengan standar keamanan menengah, sangat cocok untuk materi pembelajaran portofolio mahasiswa.

## 🚀 Cara Menjalankan Project

### 1. Persiapan Environment
Pastikan Anda sudah menginstal Python. Buka terminal di folder project ini:

```bash
# Membuat Virtual Environment
python -m venv venv

# Mengaktifkan Virtual Environment (Windows)
venv\Scripts\activate

# Mengaktifkan Virtual Environment (macOS/Linux)
source venv/bin/activate
```

### 2. Instalasi Library
Instal seluruh dependencies yang dibutuhkan:

```bash
pip install Flask Flask-SQLAlchemy Flask-Bcrypt Flask-JWT-Extended python-dotenv Flask-Migrate
```

### 3. Konfigurasi Environment (.env)
Buat file bernama `.env` di root folder (sudah tersedia contohnya) dan sesuaikan:
```env
DATABASE_URI=sqlite:///toko_payment.db
FLASK_SECRET_KEY=ganti-dengan-kunci-bebas
JWT_SECRET_KEY=ganti-dengan-kunci-jwt-bebas
```

### 4. Menjalankan Server
```bash
python app.py
```
Server akan berjalan di `http://127.0.0.1:5000`.

---

## 🧪 Cara Melakukan Testing API

### A. Testing Otomatis (Unit Test)
Telah disediakan skrip unit test lengkap untuk menguji seluruh fitur secara otomatis:
```bash
python test_app.py
```

### B. Testing Manual (Postman / Thunder Client)
Urutan testing yang disarankan:

1. **Register**: `POST /api/register` dengan email dan password.
2. **Login**: `POST /api/login`. Copy `access_token` yang didapat.
3. **Set Auth**: Pada request selanjutnya, masukkan token ke Tab **Authorization -> Bearer Token**.
4. **Admin - Add Product**: `POST /api/admin/products` (Hanya jika user memiliki role admin).
5. **User - Get Products**: `GET /api/products?page=1&per_page=5`.
6. **User - Add to Cart**: `POST /api/cart` dengan `product_id` dan `quantity`.
7. **User - Checkout**: `POST /api/checkout`. Anda akan mendapatkan `order_id`.
8. **User - Payment**: `POST /api/payment/mock` dengan `order_id` dan `amount_paid`.

---

## 📂 Struktur Folder
- `app.py`: Entry point aplikasi & konfigurasi JWT.
- `models.py`: Definisi tabel database (ORM).
- `routes.py`: Logika bisnis dan endpoint API.
- `extensions.py`: Inisialisasi library Flask.
- `test_app.py`: Skrip pengujian otomatis.
- `DOCUMENTATION.md`: Penjelasan mendalam arsitektur project.
