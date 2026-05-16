import unittest
import json
from app import create_app
from extensions import db
from models import User, Product, Cart

class FlaskApiTestCase(unittest.TestCase):
    def setUp(self):
        # Gunakan database in-memory untuk testing
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.client = self.app.test_client()
        
        with self.app.app_context():
            db.create_all()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def test_register_and_login_user(self):
        # Register User
        res = self.client.post('/api/register', json={'email': 'test@gmail.com', 'password': 'password'})
        self.assertEqual(res.status_code, 201)
        
        # Login User
        res = self.client.post('/api/login', json={'email': 'test@gmail.com', 'password': 'password'})
        self.assertEqual(res.status_code, 200)
        self.assertIn('access_token', res.json)

    def test_admin_registration_policy(self):
        # Register Admin (Sekarang seharusnya jadi 'user' karena aturan keamanan baru)
        res = self.client.post('/api/register', json={'email': 'boss@admin.com', 'password': 'password'})
        self.assertEqual(res.status_code, 201)
        self.assertEqual(res.json['user']['role'], 'user')

    def test_product_management_by_admin(self):
        # Register User
        self.client.post('/api/register', json={'email': 'admin@admin.com', 'password': 'pass'})
        
        # Manually make them admin in the DB for testing
        with self.app.app_context():
            user = User.query.filter_by(email='admin@admin.com').first()
            user.role = 'admin'
            db.session.commit()
            
        res = self.client.post('/api/login', json={'email': 'admin@admin.com', 'password': 'pass'})
        token = res.json['access_token']
        headers = {'Authorization': f'Bearer {token}'}

        # Add Product
        res = self.client.post('/api/admin/products', json={'nama_product': 'Laptop', 'harga': 5000, 'stock': 10}, headers=headers)
        self.assertEqual(res.status_code, 201)
        product_id = res.json['product']['id']

        # Edit Product
        res = self.client.put(f'/api/admin/products/{product_id}', json={'stock': 0}, headers=headers)
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json['product']['status'], 'kosong')

    def test_cart_and_checkout(self):
        # Admin adds product
        self.client.post('/api/register', json={'email': 'admin2@admin.com', 'password': 'pass'})
        with self.app.app_context():
            user = User.query.filter_by(email='admin2@admin.com').first()
            user.role = 'admin'
            db.session.commit()
            
        res = self.client.post('/api/login', json={'email': 'admin2@admin.com', 'password': 'pass'})
        admin_headers = {'Authorization': f"Bearer {res.json['access_token']}"}
        res = self.client.post('/api/admin/products', json={'nama_product': 'Mouse', 'harga': 100, 'stock': 5}, headers=admin_headers)
        product_id = res.json['product']['id']

        # User registers & logins
        self.client.post('/api/register', json={'email': 'user@user.com', 'password': 'pass'})
        res = self.client.post('/api/login', json={'email': 'user@user.com', 'password': 'pass'})
        user_headers = {'Authorization': f"Bearer {res.json['access_token']}"}

        # Add to cart
        res = self.client.post('/api/cart', json={'product_id': product_id, 'quantity': 2}, headers=user_headers)
        self.assertEqual(res.status_code, 201)

        # Checkout
        res = self.client.post('/api/checkout', headers=user_headers)
        self.assertEqual(res.status_code, 201)
        self.assertIn('order', res.json)
        order_id = res.json['order']['id']
        self.assertEqual(res.json['order']['total_price'], 200)

        # Verify stock decreased
        with self.app.app_context():
            p = Product.query.get(product_id)
            self.assertEqual(p.stock, 3)

        # List Orders
        res = self.client.get('/api/orders', headers=user_headers)
        self.assertEqual(res.status_code, 200)
        self.assertEqual(len(res.json['orders']), 1)

        # Mock Payment (Insufficient)
        res = self.client.post('/api/payment/mock', json={'order_id': order_id, 'amount_paid': 100}, headers=user_headers)
        self.assertEqual(res.status_code, 400)

        # Mock Payment (Success)
        res = self.client.post('/api/payment/mock', json={'order_id': order_id, 'amount_paid': 200}, headers=user_headers)
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json['order']['status'], 'paid')

if __name__ == '__main__':
    unittest.main()
