from flask import Blueprint, request, jsonify
from extensions import db, bcrypt
from models import User, Session, Product, Cart, TokenBlocklist, Order, OrderItem
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity, get_jwt
from functools import wraps

api_bp = Blueprint('api', __name__)

@api_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    
    if not data or not data.get('email') or not data.get('password'):
        return jsonify({'message': 'Email and password are required'}), 400
        
    email = data['email'].lower()
    password = data['password']
    
    # Cek apakah email sudah terdaftar
    if User.query.filter_by(email=email).first():
        return jsonify({'message': 'Email already exists'}), 409
        
    # Semua pendaftar baru default-nya adalah user
    role = 'user'
    
    # Hash password
    hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
    
    # Buat user baru
    new_user = User(
        email=email,
        password_hash=hashed_password,
        role=role
    )
    
    db.session.add(new_user)
    db.session.commit()
    
    return jsonify({
        'message': 'User registered successfully',
        'user': new_user.to_dict()
    }), 201

@api_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    
    if not data or not data.get('email') or not data.get('password'):
        return jsonify({'message': 'Email and password are required'}), 400
        
    email = data['email'].lower()
    password = data['password']
    
    # Cari user berdasarkan email
    user = User.query.filter_by(email=email).first()
    
    # Verifikasi password
    if not user or not bcrypt.check_password_hash(user.password_hash, password):
        return jsonify({'message': 'Invalid email or password'}), 401
        
    # Identity yang disimpan di token adalah ID user sebagai string
    access_token = create_access_token(identity=str(user.id))
    
    # Ambil IP address dan User Agent untuk history
    ip_address = request.remote_addr
    user_agent = request.headers.get('User-Agent')
    
    # Simpan history login ke tabel session
    new_session = Session(
        user_id=user.id,
        ip_address=ip_address,
        user_agent=user_agent
    )
    db.session.add(new_session)
    db.session.commit()
    
    return jsonify({
        'message': 'Login successful',
        'access_token': access_token,
        'user': user.to_dict()
    }), 200

# Contoh endpoint yang membutuhkan login (Token JWT)
@api_bp.route('/profile', methods=['GET'])
@jwt_required()
def profile():
    # Mengambil identity dari JWT token (berupa ID user dalam string)
    user_id = get_jwt_identity()
    
    user = User.query.get(user_id)
    if not user:
        return jsonify({'message': 'User not found'}), 404
        
    return jsonify({'user': user.to_dict()}), 200

@api_bp.route('/users/<int:user_id>/password', methods=['PUT'])
@jwt_required()
def edit_password(user_id):
    data = request.get_json()
    
    if not data or not data.get('old_password') or not data.get('new_password'):
        return jsonify({'message': 'Old and new passwords are required'}), 400
        
    old_password = data['old_password']
    new_password = data['new_password']
    
    # Cari user berdasarkan ID
    user = User.query.get(user_id)
    if not user:
        return jsonify({'message': 'User not found'}), 404
        
    # Verifikasi password lama
    if not bcrypt.check_password_hash(user.password_hash, old_password):
        return jsonify({'message': 'Invalid old password'}), 401
        
    # Update password baru
    user.password_hash = bcrypt.generate_password_hash(new_password).decode('utf-8')
    db.session.commit()
    
    return jsonify({
        'message': 'Password updated successfully',
        'user': user.to_dict()
    }), 200

@api_bp.route('/logout', methods=['POST'])
@jwt_required()
def logout():
    jti = get_jwt()["jti"]
    db.session.add(TokenBlocklist(jti=jti))
    db.session.commit()
    return jsonify({"message": "OK"}), 200

# Helper: Admin Required Decorator
def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        if not user or user.role != 'admin':
            return jsonify({'message': 'Admins only!'}), 403
        return fn(*args, **kwargs)
    return wrapper

# --- FITUR ADMIN: MANAJEMEN PRODUK ---

@api_bp.route('/admin/products', methods=['POST'])
@jwt_required()
@admin_required
def add_product():
    data = request.get_json()
    if not data or not data.get('nama_product') or data.get('harga') is None or data.get('stock') is None:
        return jsonify({'message': 'Missing data'}), 400
        
    stock = data['stock']
    status = 'tersedia' if stock > 0 else 'kosong'
    
    new_product = Product(
        nama_product=data['nama_product'],
        harga=data['harga'],
        stock=stock,
        status=status
    )
    db.session.add(new_product)
    db.session.commit()
    return jsonify({'message': 'Product added successfully', 'product': new_product.to_dict()}), 201

@api_bp.route('/admin/products/<int:product_id>', methods=['PUT'])
@jwt_required()
@admin_required
def edit_product(product_id):
    product = Product.query.get(product_id)
    if not product:
        return jsonify({'message': 'Product not found'}), 404
        
    data = request.get_json()
    if 'nama_product' in data: product.nama_product = data['nama_product']
    if 'harga' in data: product.harga = data['harga']
    if 'stock' in data:
        product.stock = data['stock']
        product.status = 'tersedia' if product.stock > 0 else 'kosong'
        
    db.session.commit()
    return jsonify({'message': 'Product updated successfully', 'product': product.to_dict()}), 200

@api_bp.route('/admin/products/<int:product_id>', methods=['DELETE'])
@jwt_required()
@admin_required
def delete_product(product_id):
    product = Product.query.get(product_id)
    if not product:
        return jsonify({'message': 'Product not found'}), 404
    db.session.delete(product)
    db.session.commit()
    return jsonify({'message': 'Product deleted successfully'}), 200

# --- FITUR USER: BELANJA & KERANJANG ---

@api_bp.route('/products', methods=['GET'])
def list_products():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    
    paginated_products = Product.query.filter(Product.stock > 0).paginate(page=page, per_page=per_page, error_out=False)
    
    return jsonify({
        'page': paginated_products.page,
        'per_page': paginated_products.per_page,
        'total_pages': paginated_products.pages,
        'total_items': paginated_products.total,
        'products': [p.to_dict() for p in paginated_products.items]
    }), 200

@api_bp.route('/cart', methods=['POST'])
@jwt_required()
def add_to_cart():
    user_id = get_jwt_identity()
    data = request.get_json()
    product_id = data.get('product_id')
    quantity = data.get('quantity', 1)
    
    if not isinstance(quantity, int) or quantity <= 0:
        return jsonify({'message': 'Quantity must be a positive integer'}), 400
        
    product = Product.query.get(product_id)
    if not product:
        return jsonify({'message': 'Product not found'}), 404
        
    # Check if item already in cart
    cart_item = Cart.query.filter_by(user_id=user_id, product_id=product_id).first()
    
    current_quantity = cart_item.quantity if cart_item else 0
    if product.stock < (current_quantity + quantity):
        return jsonify({'message': 'Insufficient stock'}), 400

    if cart_item:
        cart_item.quantity += quantity
    else:
        cart_item = Cart(user_id=user_id, product_id=product_id, quantity=quantity)
        db.session.add(cart_item)
        
    db.session.commit()
    return jsonify({'message': 'Item added to cart', 'cart_item': cart_item.to_dict()}), 201

@api_bp.route('/cart/<int:cart_id>', methods=['PUT'])
@jwt_required()
def edit_cart(cart_id):
    user_id = get_jwt_identity()
    cart_item = Cart.query.filter_by(id=cart_id, user_id=user_id).first()
    if not cart_item:
        return jsonify({'message': 'Cart item not found'}), 404
        
    data = request.get_json()
    new_qty = data.get('quantity')
    
    if new_qty is not None:
        if not isinstance(new_qty, int):
            return jsonify({'message': 'Quantity must be an integer'}), 400
            
        if new_qty <= 0:
            db.session.delete(cart_item)
        else:
            cart_item.quantity = new_qty
            
    db.session.commit()
    return jsonify({'message': 'Cart updated', 'cart_item': cart_item.to_dict() if new_qty > 0 else None}), 200

@api_bp.route('/cart/<int:cart_id>', methods=['DELETE'])
@jwt_required()
def delete_cart_item(cart_id):
    user_id = get_jwt_identity()
    cart_item = Cart.query.filter_by(id=cart_id, user_id=user_id).first()
    if not cart_item:
        return jsonify({'message': 'Cart item not found'}), 404
    db.session.delete(cart_item)
    db.session.commit()
    return jsonify({'message': 'Item removed from cart'}), 200

@api_bp.route('/checkout', methods=['POST'])
@jwt_required()
def checkout():
    user_id = get_jwt_identity()
    cart_items = Cart.query.filter_by(user_id=user_id).all()
    if not cart_items:
        return jsonify({'message': 'Cart is empty'}), 400
        
    total_price = 0
    order_items_to_add = []
    
    for item in cart_items:
        product = Product.query.filter_by(id=item.product_id).with_for_update().first()
        if not product or product.stock < item.quantity:
            db.session.rollback()
            return jsonify({'message': f'Insufficient stock for {product.nama_product if product else "Unknown"}'}), 400
        
        product.stock -= item.quantity
        if product.stock == 0:
            product.status = 'kosong'
            
        item_total = product.harga * item.quantity
        total_price += item_total
        
        order_item = OrderItem(
            product_id=product.id,
            quantity=item.quantity,
            price_at_checkout=product.harga
        )
        order_items_to_add.append(order_item)
        
        db.session.delete(item)
        
    # Buat Order baru
    new_order = Order(
        user_id=user_id,
        total_price=total_price,
        status='pending'
    )
    db.session.add(new_order)
    db.session.flush() # Mendapatkan ID untuk new_order
    
    for oi in order_items_to_add:
        oi.order_id = new_order.id
        db.session.add(oi)
        
    db.session.commit()
    return jsonify({
        'message': 'Checkout successful. Please proceed to payment.',
        'order': new_order.to_dict()
    }), 201

@api_bp.route('/orders', methods=['GET'])
@jwt_required()
def get_orders():
    user_id = get_jwt_identity()
    orders = Order.query.filter_by(user_id=user_id).all()
    return jsonify({'orders': [o.to_dict() for o in orders]}), 200

@api_bp.route('/payment/mock', methods=['POST'])
@jwt_required()
def mock_payment():
    user_id = get_jwt_identity()
    data = request.get_json()
    order_id = data.get('order_id')
    amount_paid = data.get('amount_paid')
    
    if not order_id or amount_paid is None:
        return jsonify({'message': 'order_id and amount_paid are required'}), 400
        
    order = Order.query.filter_by(id=order_id, user_id=user_id).first()
    if not order:
        return jsonify({'message': 'Order not found'}), 404
        
    if order.status != 'pending':
        return jsonify({'message': f'Order is already {order.status}'}), 400
        
    if amount_paid < order.total_price:
        return jsonify({'message': f'Insufficient payment amount. Total required is {order.total_price}'}), 400
        
    order.status = 'paid'
    db.session.commit()
    
    return jsonify({
        'message': 'Payment successful',
        'order': order.to_dict()
    }), 200
