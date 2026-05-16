import requests

BASE_URL = "http://127.0.0.1:5000/api"

def test_api():
    # 0. Register Admin & User
    print("--- Registering Admin & User ---")
    requests.post(f"{BASE_URL}/register", json={"email": "super_admin@admin.com", "password": "admin123"})
    requests.post(f"{BASE_URL}/register", json={"email": "pembeli@gmail.com", "password": "user123"})

    # 1. Login Admin
    print("\n--- Login Admin ---")
    r = requests.post(f"{BASE_URL}/login", json={"email": "super_admin@admin.com", "password": "admin123"})
    admin_token = r.json().get("access_token")
    admin_headers = {"Authorization": f"Bearer {admin_token}"}
    print("Admin logged in.")

    # 2. Admin adds a product
    print("\n--- Admin adds product ---")
    product_data = {"nama_product": "iPhone 15", "harga": 15000000, "stock": 5}
    r = requests.post(f"{BASE_URL}/admin/products", json=product_data, headers=admin_headers)
    print(f"Add product response: {r.json()}")
    product_id = r.json().get("product").get("id")

    # 3. Login User
    print("\n--- Login User ---")
    r = requests.post(f"{BASE_URL}/login", json={"email": "pembeli@gmail.com", "password": "user123"})
    user_token = r.json().get("access_token")
    user_headers = {"Authorization": f"Bearer {user_token}"}
    print("User logged in.")

    # 4. User lists products
    print("\n--- User lists products ---")
    r = requests.get(f"{BASE_URL}/products")
    print(f"Products available: {r.json()}")

    # 5. User adds to cart
    print("\n--- User adds to cart ---")
    cart_data = {"product_id": product_id, "quantity": 2}
    r = requests.post(f"{BASE_URL}/cart", json=cart_data, headers=user_headers)
    print(f"Add to cart response: {r.json()}")
    cart_id = r.json().get("cart_item").get("id")

    # 6. User checkout
    print("\n--- User checkout ---")
    r = requests.post(f"{BASE_URL}/checkout", headers=user_headers)
    print(f"Checkout response: {r.json()}")

    # 7. Admin checks stock after checkout
    print("\n--- Admin checks stock ---")
    r = requests.get(f"{BASE_URL}/products")
    print(f"Stock after checkout: {r.json()}")

if __name__ == "__main__":
    test_api()
