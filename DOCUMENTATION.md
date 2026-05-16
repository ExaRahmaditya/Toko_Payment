# Dokumentasi Proyek: Toko Payment API

## 1. Ikhtisar Proyek
Proyek ini adalah RESTful API untuk sistem toko online sederhana menggunakan Flask (Python) dan SQLite. API ini dirancang untuk menangani alur kerja e-commerce lengkap, mulai dari pendaftaran pengguna, manajemen produk oleh admin, keranjang belanja, hingga sistem transaksi (orders) dan simulasi pembayaran.

## 2. Tech Stack
- **Framework**: Flask
- **Database**: SQLite (ORM: Flask-SQLAlchemy)
- **Autentikasi**: Flask-JWT-Extended (Stateless dengan Blocklist)
- **Hashing Password**: Flask-Bcrypt
- **Environment**: python-dotenv

## 3. Fitur Keamanan Unggulan
Proyek ini mengimplementasikan beberapa standar keamanan industri:
1. **Password Hashing**: Menggunakan Bcrypt untuk menyimpan password dalam format terenkripsi.
2. **Stateless JWT with Blocklist**: Token logout disimpan dalam tabel `token_blocklist` untuk memastikan sesi benar-benar berakhir saat user menekan logout.
3. **Role-Based Access Control (RBAC)**: Membedakan hak akses antara `admin` dan `user` menggunakan decorator `@admin_required`.
4. **Race Condition Prevention**: Menggunakan database-level locking (`with_for_update()`) pada endpoint checkout untuk menjamin stok barang tidak akan pernah menjadi negatif jika ada transaksi bersamaan.
5. **Data Validation**: Menjamin tipe data yang masuk ke database (seperti jumlah barang) valid dan bernilai positif.

## 4. Skema Database (Models)
- **User**: Menyimpan kredensial dan role (admin/user).
- **Session**: Mencatat riwayat login (IP Address & User Agent).
- **Product**: Data barang, harga, stok, dan status.
- **Cart**: Keranjang belanja sementara milik user.
- **Order**: Data induk transaksi (Total, Status Pembayaran).
- **OrderItem**: Detail barang yang dibeli (mengunci harga saat checkout).
- **TokenBlocklist**: Daftar token yang sudah dicabut hak aksesnya.

## 5. Alur Bisnis (Workflow)
1. **Pendaftaran**: User mendaftar. (Role default: user).
2. **Manajemen Produk**: Admin menambahkan barang ke katalog.
3. **Belanja**: User melihat produk (pagination), menambahkannya ke keranjang.
4. **Checkout**: User memvalidasi stok dan membuat pesanan (`pending`).
5. **Pembayaran**: User melakukan pembayaran simulasi (`mock payment`) untuk mengubah status pesanan menjadi `paid`.

---
*Dokumentasi ini dibuat sebagai referensi teknis bagi pengembang dan pengajar.*
