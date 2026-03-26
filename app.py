import os
import stripe
from datetime import datetime
from functools import wraps
from flask import (
    Flask, render_template, request, redirect, url_for,
    flash, session, jsonify, abort
)
from flask_bcrypt import Bcrypt
from flask_login import (
    LoginManager, UserMixin, login_user, logout_user,
    login_required, current_user
)
from pymongo import MongoClient
from bson.objectid import ObjectId
from werkzeug.utils import secure_filename

# ─── App Configuration ───────────────────────────────────────────────
app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'super-secret-key-change-in-production')
app.config['UPLOAD_FOLDER'] = os.path.join(app.static_folder, 'uploads')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16 MB max upload
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

# ─── Stripe Configuration ────────────────────────────────────────────
stripe.api_key = os.environ.get('STRIPE_SECRET_KEY', 'sk_test_your_stripe_secret_key')
STRIPE_PUBLISHABLE_KEY = os.environ.get('STRIPE_PUBLISHABLE_KEY', 'pk_test_your_stripe_publishable_key')

# ─── MongoDB Configuration ───────────────────────────────────────────
MONGO_URI = os.environ.get('MONGO_URI', 'mongodb://localhost:27017/')
client = MongoClient(MONGO_URI)
db = client['electronics_store']

# Collections
users_col = db['users']
products_col = db['products']
cart_col = db['cart']
orders_col = db['orders']
reviews_col = db['reviews']
wishlist_col = db['wishlist']

# ─── Create indexes ──────────────────────────────────────────────────
users_col.create_index('email', unique=True)
products_col.create_index('category')
products_col.create_index([('name', 'text'), ('description', 'text')])

# ─── Flask-Bcrypt & Flask-Login ──────────────────────────────────────
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message_category = 'info'


# ─── User Model ──────────────────────────────────────────────────────
class User(UserMixin):
    def __init__(self, user_data):
        self.id = str(user_data['_id'])
        self.name = user_data.get('name', '')
        self.email = user_data.get('email', '')
        self.role = user_data.get('role', 'user')
        self.phone = user_data.get('phone', '')
        self.blocked = user_data.get('blocked', False)

    def is_admin(self):
        return self.role == 'admin'


@login_manager.user_loader
def load_user(user_id):
    try:
        user_data = users_col.find_one({'_id': ObjectId(user_id)})
        if user_data:
            return User(user_data)
    except Exception:
        pass
    return None


# ─── Helper Functions ────────────────────────────────────────────────
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin():
            flash('Access denied. Admin privileges required.', 'danger')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


def get_cart_count():
    if current_user.is_authenticated:
        count = cart_col.count_documents({'user_id': current_user.id})
        return count
    return 0


@app.context_processor
def inject_cart_count():
    return dict(cart_count=get_cart_count())


@app.context_processor
def inject_user_profile():
    user_profile_image = None
    if current_user.is_authenticated:
        user_data = users_col.find_one({'_id': ObjectId(current_user.id)})
        if user_data:
            user_profile_image = user_data.get('profile_image')
    return dict(user_profile_image=user_profile_image)


CATEGORIES = [
    {'name': 'Mobiles', 'icon': 'fas fa-mobile-alt', 'slug': 'mobiles'},
    {'name': 'Laptops', 'icon': 'fas fa-laptop', 'slug': 'laptops'},
    {'name': 'Headphones', 'icon': 'fas fa-headphones', 'slug': 'headphones'},
    {'name': 'TVs', 'icon': 'fas fa-tv', 'slug': 'tvs'},
    {'name': 'Cameras', 'icon': 'fas fa-camera', 'slug': 'cameras'},
    {'name': 'Accessories', 'icon': 'fas fa-plug', 'slug': 'accessories'},
]


@app.context_processor
def inject_categories():
    return dict(categories=CATEGORIES)


# ─── ROUTES: Authentication ──────────────────────────────────────────

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        phone = request.form.get('phone', '').strip()

        # Validation
        if not all([name, email, password, confirm_password]):
            flash('All fields are required.', 'danger')
            return redirect(url_for('register'))

        if password != confirm_password:
            flash('Passwords do not match.', 'danger')
            return redirect(url_for('register'))

        if len(password) < 6:
            flash('Password must be at least 6 characters.', 'danger')
            return redirect(url_for('register'))

        # Check if user exists
        if users_col.find_one({'email': email}):
            flash('Email already registered. Please login.', 'danger')
            return redirect(url_for('register'))

        # Create user
        hashed_pw = bcrypt.generate_password_hash(password).decode('utf-8')
        user_data = {
            'name': name,
            'email': email,
            'password': hashed_pw,
            'phone': phone,
            'profile_image': None,
            'role': 'user',
            'blocked': False,
            'created_at': datetime.utcnow()
        }
        users_col.insert_one(user_data)
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        user_data = users_col.find_one({'email': email})
        if user_data and bcrypt.check_password_hash(user_data['password'], password):
            if user_data.get('blocked', False):
                flash('Your account has been blocked. Contact support.', 'danger')
                return redirect(url_for('login'))

            user = User(user_data)
            login_user(user)
            flash(f'Welcome back, {user.name}!', 'success')

            next_page = request.args.get('next')
            if next_page:
                return redirect(next_page)
            if user.is_admin():
                return redirect(url_for('admin_dashboard'))
            return redirect(url_for('index'))
        else:
            flash('Invalid email or password.', 'danger')

    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))


# ─── ROUTES: Homepage & Products ─────────────────────────────────────

@app.route('/')
def index():
    featured = list(products_col.find().sort('created_at', -1).limit(8))
    deals = list(products_col.find({'discount': {'$gte': 10}}).sort('discount', -1).limit(4))
    return render_template('index.html', featured=featured, deals=deals)


@app.route('/products')
def products():
    page = int(request.args.get('page', 1))
    per_page = 12
    category = request.args.get('category', '')
    search = request.args.get('search', '')
    sort_by = request.args.get('sort', 'newest')
    min_price = request.args.get('min_price', '')
    max_price = request.args.get('max_price', '')

    query = {}
    if category:
        query['category'] = category
    if search:
        query['$text'] = {'$search': search}
    if min_price:
        query.setdefault('price', {})['$gte'] = float(min_price)
    if max_price:
        query.setdefault('price', {})['$lte'] = float(max_price)

    # Sorting
    sort_options = {
        'newest': ('created_at', -1),
        'price_low': ('price', 1),
        'price_high': ('price', -1),
        'discount': ('discount', -1),
        'name': ('name', 1),
    }
    sort_field, sort_dir = sort_options.get(sort_by, ('created_at', -1))

    total = products_col.count_documents(query)
    total_pages = max(1, (total + per_page - 1) // per_page)
    page = max(1, min(page, total_pages))

    product_list = list(
        products_col.find(query)
        .sort(sort_field, sort_dir)
        .skip((page - 1) * per_page)
        .limit(per_page)
    )

    return render_template(
        'products.html',
        products=product_list,
        page=page,
        total_pages=total_pages,
        category=category,
        search=search,
        sort=sort_by,
        min_price=min_price,
        max_price=max_price
    )


@app.route('/product/<product_id>')
def product_detail(product_id):
    try:
        product = products_col.find_one({'_id': ObjectId(product_id)})
    except Exception:
        abort(404)

    if not product:
        abort(404)

    # Get reviews
    product_reviews = list(reviews_col.find({'product_id': product_id}).sort('created_at', -1))
    for review in product_reviews:
        user_data = users_col.find_one({'_id': ObjectId(review['user_id'])})
        review['user_name'] = user_data['name'] if user_data else 'Anonymous'

    # Related products
    related = list(
        products_col.find({
            'category': product['category'],
            '_id': {'$ne': product['_id']}
        }).limit(4)
    )

    # Check if in wishlist
    in_wishlist = False
    if current_user.is_authenticated:
        in_wishlist = wishlist_col.find_one({
            'user_id': current_user.id,
            'product_id': product_id
        }) is not None

    return render_template(
        'product_detail.html',
        product=product,
        reviews=product_reviews,
        related=related,
        in_wishlist=in_wishlist
    )


# ─── ROUTES: Cart ────────────────────────────────────────────────────

@app.route('/cart')
@login_required
def cart():
    cart_items = list(cart_col.find({'user_id': current_user.id}))
    items = []
    total = 0

    for item in cart_items:
        try:
            product = products_col.find_one({'_id': ObjectId(item['product_id'])})
        except Exception:
            continue
        if product:
            discounted_price = product['price'] * (1 - product.get('discount', 0) / 100)
            subtotal = discounted_price * item['quantity']
            items.append({
                'cart_id': str(item['_id']),
                'product': product,
                'quantity': item['quantity'],
                'discounted_price': round(discounted_price, 2),
                'subtotal': round(subtotal, 2)
            })
            total += subtotal

    return render_template('cart.html', items=items, total=round(total, 2))


@app.route('/cart/add', methods=['POST'])
@login_required
def add_to_cart():
    product_id = request.form.get('product_id')
    quantity = int(request.form.get('quantity', 1))

    if not product_id:
        flash('Invalid product.', 'danger')
        return redirect(url_for('products'))

    # Check if product exists
    product = products_col.find_one({'_id': ObjectId(product_id)})
    if not product:
        flash('Product not found.', 'danger')
        return redirect(url_for('products'))

    # Check stock
    if product.get('stock', 0) < quantity:
        flash('Insufficient stock.', 'warning')
        return redirect(url_for('product_detail', product_id=product_id))

    # Check if already in cart
    existing = cart_col.find_one({
        'user_id': current_user.id,
        'product_id': product_id
    })

    if existing:
        new_qty = existing['quantity'] + quantity
        if new_qty > product.get('stock', 0):
            flash('Cannot add more. Stock limit reached.', 'warning')
            return redirect(url_for('cart'))
        cart_col.update_one(
            {'_id': existing['_id']},
            {'$set': {'quantity': new_qty}}
        )
    else:
        cart_col.insert_one({
            'user_id': current_user.id,
            'product_id': product_id,
            'quantity': quantity
        })

    flash('Product added to cart!', 'success')

    # Return to referring page or cart
    next_url = request.form.get('next', url_for('cart'))
    return redirect(next_url)


@app.route('/cart/update', methods=['POST'])
@login_required
def update_cart():
    cart_id = request.form.get('cart_id')
    action = request.form.get('action')

    cart_item = cart_col.find_one({'_id': ObjectId(cart_id), 'user_id': current_user.id})
    if not cart_item:
        flash('Cart item not found.', 'danger')
        return redirect(url_for('cart'))

    product = products_col.find_one({'_id': ObjectId(cart_item['product_id'])})

    if action == 'increase':
        if cart_item['quantity'] < product.get('stock', 0):
            cart_col.update_one(
                {'_id': ObjectId(cart_id)},
                {'$inc': {'quantity': 1}}
            )
        else:
            flash('Stock limit reached.', 'warning')
    elif action == 'decrease':
        if cart_item['quantity'] > 1:
            cart_col.update_one(
                {'_id': ObjectId(cart_id)},
                {'$inc': {'quantity': -1}}
            )
        else:
            cart_col.delete_one({'_id': ObjectId(cart_id)})
            flash('Item removed from cart.', 'info')

    return redirect(url_for('cart'))


@app.route('/cart/remove', methods=['POST'])
@login_required
def remove_from_cart():
    cart_id = request.form.get('cart_id')
    cart_col.delete_one({'_id': ObjectId(cart_id), 'user_id': current_user.id})
    flash('Item removed from cart.', 'info')
    return redirect(url_for('cart'))


# ─── ROUTES: Checkout & Orders ───────────────────────────────────────

@app.route('/checkout', methods=['GET', 'POST'])
@login_required
def checkout():
    cart_items = list(cart_col.find({'user_id': current_user.id}))
    if not cart_items:
        flash('Your cart is empty.', 'warning')
        return redirect(url_for('cart'))

    items = []
    total = 0
    for item in cart_items:
        product = products_col.find_one({'_id': ObjectId(item['product_id'])})
        if product:
            discounted_price = product['price'] * (1 - product.get('discount', 0) / 100)
            subtotal = discounted_price * item['quantity']
            items.append({
                'product_id': str(product['_id']),
                'name': product['name'],
                'price': product['price'],
                'discounted_price': round(discounted_price, 2),
                'quantity': item['quantity'],
                'subtotal': round(subtotal, 2),
                'image': product.get('image', '')
            })
            total += subtotal

    total = round(total, 2)

    if request.method == 'POST':
        # Get address details
        address = {
            'full_name': request.form.get('full_name', ''),
            'address_line1': request.form.get('address_line1', ''),
            'address_line2': request.form.get('address_line2', ''),
            'city': request.form.get('city', ''),
            'state': request.form.get('state', ''),
            'pincode': request.form.get('pincode', ''),
            'phone': request.form.get('phone', '')
        }

        # Validate address
        required_fields = ['full_name', 'address_line1', 'city', 'state', 'pincode', 'phone']
        if not all(address.get(f) for f in required_fields):
            flash('Please fill in all required address fields.', 'danger')
            return render_template('checkout.html', items=items, total=total,
                                   stripe_key=STRIPE_PUBLISHABLE_KEY)

        payment_method = request.form.get('payment_method', 'cod')

        # Create order
        order_data = {
            'user_id': current_user.id,
            'products': items,
            'total_price': total,
            'address': address,
            'payment_method': payment_method,
            'payment_status': 'pending',
            'order_status': 'pending',
            'created_at': datetime.utcnow()
        }

        if payment_method == 'cod':
            order_data['payment_status'] = 'cod'
            order_id = orders_col.insert_one(order_data).inserted_id

            # Update stock
            for item in items:
                products_col.update_one(
                    {'_id': ObjectId(item['product_id'])},
                    {'$inc': {'stock': -item['quantity']}}
                )

            # Clear cart
            cart_col.delete_many({'user_id': current_user.id})

            flash('Order placed successfully!', 'success')
            return redirect(url_for('order_confirmation', order_id=str(order_id)))

        elif payment_method == 'stripe':
            # Calculate total with shipping and tax (same as checkout.html)
            shipping = 0 if total >= 999 else 99
            tax = total * 0.18
            grand_total = total + shipping + tax
            
            # Store the grand total in order data
            order_data['total_price'] = grand_total
            order_data['shipping_cost'] = shipping
            order_data['tax_amount'] = tax
            
            # Store order temporarily
            order_id = orders_col.insert_one(order_data).inserted_id

            try:
                checkout_session = stripe.checkout.Session.create(
                    payment_method_types=['card'],
                    line_items=[{
                        'price_data': {
                            'currency': 'inr',
                            'product_data': {
                                'name': f'Order #{str(order_id)[-6:]}',
                            },
                            'unit_amount': int(grand_total * 100),
                        },
                        'quantity': 1,
                    }],
                    mode='payment',
                    success_url=url_for('payment_success', order_id=str(order_id), _external=True),
                    cancel_url=url_for('payment_cancel', order_id=str(order_id), _external=True),
                )
                return redirect(checkout_session.url, code=303)
            except Exception as e:
                flash(f'Payment error: {str(e)}', 'danger')
                orders_col.delete_one({'_id': order_id})
                return redirect(url_for('checkout'))

    return render_template('checkout.html', items=items, total=total,
                           stripe_key=STRIPE_PUBLISHABLE_KEY)


@app.route('/payment/success/<order_id>')
@login_required
def payment_success(order_id):
    order = orders_col.find_one({'_id': ObjectId(order_id), 'user_id': current_user.id})
    if order:
        orders_col.update_one(
            {'_id': ObjectId(order_id)},
            {'$set': {'payment_status': 'paid'}}
        )
        # Update stock
        for item in order['products']:
            products_col.update_one(
                {'_id': ObjectId(item['product_id'])},
                {'$inc': {'stock': -item['quantity']}}
            )
        # Clear cart
        cart_col.delete_many({'user_id': current_user.id})
        flash('Payment successful! Order confirmed.', 'success')
    return redirect(url_for('order_confirmation', order_id=order_id))


@app.route('/payment/cancel/<order_id>')
@login_required
def payment_cancel(order_id):
    orders_col.delete_one({'_id': ObjectId(order_id), 'user_id': current_user.id})
    flash('Payment cancelled. Order not placed.', 'warning')
    return redirect(url_for('checkout'))


@app.route('/order/confirmation/<order_id>')
@login_required
def order_confirmation(order_id):
    order = orders_col.find_one({'_id': ObjectId(order_id), 'user_id': current_user.id})
    if not order:
        abort(404)
    return render_template('order_confirmation.html', order=order)


# ─── ROUTES: User Profile ────────────────────────────────────────────

@app.route('/profile')
@login_required
def profile():
    user_data = users_col.find_one({'_id': ObjectId(current_user.id)})
    orders = list(orders_col.find({'user_id': current_user.id}).sort('created_at', -1))
    return render_template('profile.html', user=user_data, orders=orders)


@app.route('/profile/edit', methods=['POST'])
@login_required
def edit_profile():
    name = request.form.get('name', '').strip()
    phone = request.form.get('phone', '').strip()
    
    # Handle profile image upload
    profile_image = None
    if 'profile_image' in request.files:
        file = request.files['profile_image']
        if file and file.filename != '':
            # Validate file type
            allowed_extensions = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
            ext = file.filename.rsplit('.', 1)[1].lower() if '.' in file.filename else ''
            
            if ext in allowed_extensions:
                # Generate unique filename
                filename = f"user_{current_user.id}_{int(datetime.now().timestamp())}.{ext}"
                upload_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static/uploads')
                os.makedirs(upload_path, exist_ok=True)
                file.save(os.path.join(upload_path, filename))
                profile_image = filename
            else:
                flash('Invalid file type. Please upload PNG, JPG, JPEG, GIF, or WEBP.', 'danger')
                return redirect(url_for('profile'))
    
    if name:
        update_data = {'name': name, 'phone': phone}
        if profile_image:
            update_data['profile_image'] = profile_image
        
        users_col.update_one(
            {'_id': ObjectId(current_user.id)},
            {'$set': update_data}
        )
        flash('Profile updated successfully!', 'success')
    else:
        flash('Name is required.', 'danger')

    return redirect(url_for('profile'))


@app.route('/profile/change-password', methods=['POST'])
@login_required
def change_password():
    current_pw = request.form.get('current_password', '')
    new_pw = request.form.get('new_password', '')
    confirm_pw = request.form.get('confirm_password', '')

    user_data = users_col.find_one({'_id': ObjectId(current_user.id)})

    if not bcrypt.check_password_hash(user_data['password'], current_pw):
        flash('Current password is incorrect.', 'danger')
        return redirect(url_for('profile'))

    if new_pw != confirm_pw:
        flash('New passwords do not match.', 'danger')
        return redirect(url_for('profile'))

    if len(new_pw) < 6:
        flash('Password must be at least 6 characters.', 'danger')
        return redirect(url_for('profile'))

    hashed = bcrypt.generate_password_hash(new_pw).decode('utf-8')
    users_col.update_one(
        {'_id': ObjectId(current_user.id)},
        {'$set': {'password': hashed}}
    )
    flash('Password changed successfully!', 'success')
    return redirect(url_for('profile'))


# ─── ROUTES: Wishlist ────────────────────────────────────────────────

@app.route('/wishlist')
@login_required
def wishlist():
    wish_items = list(wishlist_col.find({'user_id': current_user.id}))
    items = []
    for w in wish_items:
        product = products_col.find_one({'_id': ObjectId(w['product_id'])})
        if product:
            items.append(product)
    return render_template('wishlist.html', items=items)


@app.route('/wishlist/toggle', methods=['POST'])
@login_required
def toggle_wishlist():
    product_id = request.form.get('product_id')
    existing = wishlist_col.find_one({
        'user_id': current_user.id,
        'product_id': product_id
    })
    if existing:
        wishlist_col.delete_one({'_id': existing['_id']})
        flash('Removed from wishlist.', 'info')
    else:
        wishlist_col.insert_one({
            'user_id': current_user.id,
            'product_id': product_id,
            'created_at': datetime.utcnow()
        })
        flash('Added to wishlist!', 'success')

    return redirect(request.referrer or url_for('products'))


# ─── ROUTES: Reviews ─────────────────────────────────────────────────

@app.route('/review/add', methods=['POST'])
@login_required
def add_review():
    product_id = request.form.get('product_id')
    rating = int(request.form.get('rating', 5))
    comment = request.form.get('comment', '').strip()

    if not comment:
        flash('Please write a review.', 'danger')
        return redirect(url_for('product_detail', product_id=product_id))

    # Check if user already reviewed
    existing = reviews_col.find_one({
        'user_id': current_user.id,
        'product_id': product_id
    })
    if existing:
        reviews_col.update_one(
            {'_id': existing['_id']},
            {'$set': {'rating': rating, 'comment': comment, 'updated_at': datetime.utcnow()}}
        )
        flash('Review updated!', 'success')
    else:
        reviews_col.insert_one({
            'user_id': current_user.id,
            'product_id': product_id,
            'rating': rating,
            'comment': comment,
            'created_at': datetime.utcnow()
        })
        flash('Review added!', 'success')

    # Update product average rating
    pipeline = [
        {'$match': {'product_id': product_id}},
        {'$group': {'_id': None, 'avg_rating': {'$avg': '$rating'}, 'count': {'$sum': 1}}}
    ]
    result = list(reviews_col.aggregate(pipeline))
    if result:
        products_col.update_one(
            {'_id': ObjectId(product_id)},
            {'$set': {
                'avg_rating': round(result[0]['avg_rating'], 1),
                'review_count': result[0]['count']
            }}
        )

    return redirect(url_for('product_detail', product_id=product_id))


# ─── ROUTES: Search ──────────────────────────────────────────────────

@app.route('/search')
def search():
    query = request.args.get('q', '').strip()
    if not query:
        return redirect(url_for('products'))
    return redirect(url_for('products', search=query))


# ═══════════════════════════════════════════════════════════════════════
# ADMIN ROUTES
# ═══════════════════════════════════════════════════════════════════════

@app.route('/admin')
@login_required
@admin_required
def admin_dashboard():
    total_users = users_col.count_documents({'role': 'user'})
    total_products = products_col.count_documents({})
    total_orders = orders_col.count_documents({})

    # Revenue
    pipeline = [
        {'$match': {'payment_status': {'$in': ['paid', 'cod']}}},
        {'$group': {'_id': None, 'total': {'$sum': '$total_price'}}}
    ]
    revenue_result = list(orders_col.aggregate(pipeline))
    total_revenue = revenue_result[0]['total'] if revenue_result else 0

    # Recent orders
    recent_orders = list(orders_col.find().sort('created_at', -1).limit(10))
    for order in recent_orders:
        user = users_col.find_one({'_id': ObjectId(order['user_id'])})
        order['user_name'] = user['name'] if user else 'Unknown'

    # Order status counts
    pending_orders = orders_col.count_documents({'order_status': 'pending'})
    shipped_orders = orders_col.count_documents({'order_status': 'shipped'})
    delivered_orders = orders_col.count_documents({'order_status': 'delivered'})

    return render_template('admin/dashboard.html',
                           total_users=total_users,
                           total_products=total_products,
                           total_orders=total_orders,
                           total_revenue=round(total_revenue, 2),
                           recent_orders=recent_orders,
                           pending_orders=pending_orders,
                           shipped_orders=shipped_orders,
                           delivered_orders=delivered_orders)


@app.route('/admin/products')
@login_required
@admin_required
def admin_products():
    page = int(request.args.get('page', 1))
    per_page = 20
    total = products_col.count_documents({})
    total_pages = max(1, (total + per_page - 1) // per_page)

    product_list = list(
        products_col.find()
        .sort('created_at', -1)
        .skip((page - 1) * per_page)
        .limit(per_page)
    )
    return render_template('admin/manage_products.html',
                           products=product_list,
                           page=page,
                           total_pages=total_pages)


@app.route('/admin/product/add', methods=['GET', 'POST'])
@login_required
@admin_required
def admin_add_product():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        category = request.form.get('category', '').strip()
        price = float(request.form.get('price', 0))
        discount = float(request.form.get('discount', 0))
        description = request.form.get('description', '').strip()
        specifications = request.form.get('specifications', '').strip()
        stock = int(request.form.get('stock', 0))
        brand = request.form.get('brand', '').strip()

        # Handle image upload
        image_filename = ''
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                # Add timestamp to avoid conflicts
                filename = f"{int(datetime.utcnow().timestamp())}_{filename}"
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                image_filename = filename

        # Handle multiple images
        additional_images = []
        if 'additional_images' in request.files:
            files = request.files.getlist('additional_images')
            for f in files:
                if f and f.filename and allowed_file(f.filename):
                    fname = secure_filename(f.filename)
                    fname = f"{int(datetime.utcnow().timestamp())}_{fname}"
                    f.save(os.path.join(app.config['UPLOAD_FOLDER'], fname))
                    additional_images.append(fname)

        product_data = {
            'name': name,
            'category': category,
            'price': price,
            'discount': discount,
            'description': description,
            'specifications': specifications,
            'stock': stock,
            'brand': brand,
            'image': image_filename,
            'additional_images': additional_images,
            'avg_rating': 0,
            'review_count': 0,
            'created_at': datetime.utcnow()
        }

        products_col.insert_one(product_data)
        flash('Product added successfully!', 'success')
        return redirect(url_for('admin_products'))

    return render_template('admin/add_product.html')


@app.route('/admin/product/edit/<product_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def admin_edit_product(product_id):
    product = products_col.find_one({'_id': ObjectId(product_id)})
    if not product:
        abort(404)

    if request.method == 'POST':
        update_data = {
            'name': request.form.get('name', '').strip(),
            'category': request.form.get('category', '').strip(),
            'price': float(request.form.get('price', 0)),
            'discount': float(request.form.get('discount', 0)),
            'description': request.form.get('description', '').strip(),
            'specifications': request.form.get('specifications', '').strip(),
            'stock': int(request.form.get('stock', 0)),
            'brand': request.form.get('brand', '').strip(),
        }

        # Handle new image upload
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                filename = f"{int(datetime.utcnow().timestamp())}_{filename}"
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                update_data['image'] = filename

        products_col.update_one(
            {'_id': ObjectId(product_id)},
            {'$set': update_data}
        )
        flash('Product updated successfully!', 'success')
        return redirect(url_for('admin_products'))

    return render_template('admin/edit_product.html', product=product)


@app.route('/admin/product/delete/<product_id>', methods=['POST'])
@login_required
@admin_required
def admin_delete_product(product_id):
    product = products_col.find_one({'_id': ObjectId(product_id)})
    if product:
        # Delete image file
        if product.get('image'):
            img_path = os.path.join(app.config['UPLOAD_FOLDER'], product['image'])
            if os.path.exists(img_path):
                os.remove(img_path)
        products_col.delete_one({'_id': ObjectId(product_id)})
        # Clean up cart and wishlist
        cart_col.delete_many({'product_id': product_id})
        wishlist_col.delete_many({'product_id': product_id})
        flash('Product deleted successfully!', 'success')
    return redirect(url_for('admin_products'))


# ─── Admin: Order Management ─────────────────────────────────────────

@app.route('/admin/orders')
@login_required
@admin_required
def admin_orders():
    status_filter = request.args.get('status', '')
    query = {}
    if status_filter:
        query['order_status'] = status_filter

    orders = list(orders_col.find(query).sort('created_at', -1))
    for order in orders:
        user = users_col.find_one({'_id': ObjectId(order['user_id'])})
        order['user_name'] = user['name'] if user else 'Unknown'
        order['user_email'] = user['email'] if user else ''

    return render_template('admin/orders.html', orders=orders, status_filter=status_filter)


@app.route('/admin/order/update-status', methods=['POST'])
@login_required
@admin_required
def admin_update_order_status():
    order_id = request.form.get('order_id')
    new_status = request.form.get('status')

    if new_status in ['pending', 'confirmed', 'shipped', 'delivered', 'cancelled']:
        orders_col.update_one(
            {'_id': ObjectId(order_id)},
            {'$set': {'order_status': new_status}}
        )
        flash(f'Order status updated to {new_status}.', 'success')
    else:
        flash('Invalid status.', 'danger')

    return redirect(url_for('admin_orders'))


# ─── Admin: User Management ──────────────────────────────────────────

@app.route('/admin/users')
@login_required
@admin_required
def admin_users():
    user_list = list(users_col.find({'role': 'user'}).sort('created_at', -1))
    return render_template('admin/users.html', users=user_list)


@app.route('/admin/user/toggle-block/<user_id>', methods=['POST'])
@login_required
@admin_required
def admin_toggle_block(user_id):
    user = users_col.find_one({'_id': ObjectId(user_id)})
    if user:
        new_status = not user.get('blocked', False)
        users_col.update_one(
            {'_id': ObjectId(user_id)},
            {'$set': {'blocked': new_status}}
        )
        status_text = 'blocked' if new_status else 'unblocked'
        flash(f'User {status_text} successfully.', 'success')
    return redirect(url_for('admin_users'))


@app.route('/admin/user/delete/<user_id>', methods=['POST'])
@login_required
@admin_required
def admin_delete_user(user_id):
    users_col.delete_one({'_id': ObjectId(user_id), 'role': 'user'})
    cart_col.delete_many({'user_id': user_id})
    wishlist_col.delete_many({'user_id': user_id})
    flash('User deleted successfully.', 'success')
    return redirect(url_for('admin_users'))


# ─── Error Handlers ──────────────────────────────────────────────────

@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404


@app.errorhandler(500)
def internal_error(e):
    return render_template('500.html'), 500


# ─── Run Application ─────────────────────────────────────────────────

if __name__ == '__main__':
    # Ensure upload folder exists
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    # Create default admin if not exists
    admin = users_col.find_one({'role': 'admin'})
    if not admin:
        hashed_pw = bcrypt.generate_password_hash('admin123').decode('utf-8')
        users_col.insert_one({
            'name': 'Admin',
            'email': 'admin@electronics.com',
            'password': hashed_pw,
            'phone': '0000000000',
            'role': 'admin',
            'blocked': False,
            'created_at': datetime.utcnow()
        })
        print("✅ Default admin created: admin@electronics.com / admin123")

    app.run(debug=True, port=5000)
