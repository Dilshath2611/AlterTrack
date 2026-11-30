import os
from datetime import datetime, date, timezone
from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify, abort
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from config import Config
from models import db, User, Order, OrderStatusLog, utc_now
from translations import TRANSLATIONS, get_text
from seed_data import seed_database

app = Flask(__name__)
app.config.from_object(Config)

# Initialize extensions
db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please sign in to access your atelier dashboard.'
login_manager.login_message_category = 'info'

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

# I18N context processor
@app.context_processor
def inject_i18n():
    current_lang = session.get('lang', 'en')
    if current_lang not in ('en', 'ta'):
        current_lang = 'en'
    
    def _t(key, default=''):
        return get_text(key, current_lang, default)

    return {
        'current_lang': current_lang,
        '_t': _t,
        'translations': TRANSLATIONS.get(current_lang, TRANSLATIONS['en']),
        'now': datetime.now(timezone.utc),
        'today': date.today()
    }

# Language switcher route
@app.route('/set-language/<lang>')
def set_language(lang):
    if lang in ('en', 'ta'):
        session['lang'] = lang
    # Redirect to referrer or home
    ref = request.referrer or url_for('landing')
    return redirect(ref)


# -------------------------------------------------------------
# PUBLIC ROUTES
# -------------------------------------------------------------

@app.route('/')
def landing():
    """Public landing page matching Stitch design."""
    # Fetch a few recent ready/live sample orders if any for live simulation preview
    sample_order = Order.query.filter_by(tracking_id="ALT-1042").first()
    return render_template('index.html', sample_order=sample_order)


@app.route('/track', methods=['GET', 'POST'])
def track():
    """Customer order tracking without account login.
    Requires Tracking ID and matching Phone number (or last 4 digits).
    Customer privacy is strictly preserved.
    """
    tracking_id = request.values.get('ticket', '').strip().upper()
    phone_input = request.values.get('phone', '').strip()
    order = None
    error_message = None

    if tracking_id and phone_input:
        # Search by tracking ID (case-insensitive)
        candidate = Order.query.filter(db.func.upper(Order.tracking_id) == tracking_id).first()
        
        if candidate:
            # Check phone match: either exact clean digits match, or last 4 digits match
            clean_input = ''.join(c for c in phone_input if c.isdigit())
            clean_db_phone = ''.join(c for c in candidate.customer_phone if c.isdigit())
            
            phone_matched = False
            if clean_input and (clean_input == clean_db_phone or clean_db_phone.endswith(clean_input) or clean_input.endswith(clean_db_phone[-4:] if len(clean_db_phone) >= 4 else clean_db_phone)):
                phone_matched = True
            
            if phone_matched:
                order = candidate
            else:
                error_message = get_text('tracking_not_found', session.get('lang', 'en'))
        else:
            error_message = get_text('tracking_not_found', session.get('lang', 'en'))

    return render_template('tracking/index.html', 
                           order=order, 
                           tracking_id=tracking_id, 
                           phone_input=phone_input, 
                           error_message=error_message)


@app.route('/api/track')
def api_track():
    """JSON API for live customer tracking."""
    tracking_id = request.args.get('ticket', '').strip().upper()
    phone_input = request.args.get('phone', '').strip()

    if not tracking_id or not phone_input:
        return jsonify({'success': False, 'message': 'Missing ticket ID or phone number'}), 400

    order = Order.query.filter(db.func.upper(Order.tracking_id) == tracking_id).first()
    if not order:
        return jsonify({'success': False, 'message': 'Garment not found'}), 404

    clean_input = ''.join(c for c in phone_input if c.isdigit())
    clean_db_phone = ''.join(c for c in order.customer_phone if c.isdigit())
    
    phone_matched = False
    if clean_input and (clean_input == clean_db_phone or clean_db_phone.endswith(clean_input) or clean_input.endswith(clean_db_phone[-4:] if len(clean_db_phone) >= 4 else clean_db_phone)):
        phone_matched = True

    if not phone_matched:
        return jsonify({'success': False, 'message': 'Garment not found with given phone'}), 404

    logs = [{
        'to_status': log.to_status,
        'note': log.note,
        'timestamp': log.timestamp.strftime('%b %d, %I:%M %p')
    } for log in order.status_logs]

    return jsonify({
        'success': True,
        'data': {
            'tracking_id': order.tracking_id,
            'masked_name': order.masked_customer_name,
            'category': order.article_category,
            'fabric': order.fabric_details,
            'status': order.status,
            'due_date': order.due_date.strftime('%b %d, %Y'),
            'atelier_name': order.tailor.shop_name,
            'atelier_address': order.tailor.address,
            'atelier_phone': order.tailor.phone,
            'timeline': logs
        }
    })


# -------------------------------------------------------------
# AUTHENTICATION ROUTES
# -------------------------------------------------------------

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            login_user(user, remember=True)
            flash(f"Welcome back, {user.tailor_name}!", 'success')
            next_page = request.args.get('next')
            return redirect(next_page or url_for('dashboard'))
        else:
            flash('Invalid email or password. Please try again.', 'error')

    return render_template('auth/login.html')


@app.route('/demo-login')
def demo_login():
    """Convenient demo sign in for testing tailor accounts."""
    email = request.args.get('email', 'rajesh@atelierheritage.com')
    user = User.query.filter_by(email=email).first()
    if not user:
        # Fallback to any user
        user = User.query.first()
    
    if user:
        login_user(user, remember=True)
        flash(f"Signed in as {user.tailor_name} ({user.shop_name})", 'success')
        return redirect(url_for('dashboard'))
    
    flash("No demo accounts found. Please initialize the database.", 'error')
    return redirect(url_for('login'))


@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        shop_name = request.form.get('shop_name', '').strip()
        tailor_name = request.form.get('tailor_name', '').strip()
        phone = request.form.get('phone', '').strip()
        address = request.form.get('address', '').strip()

        # Backend validations
        if not email or '@' not in email:
            flash('A valid email address is required.', 'error')
            return render_template('auth/register.html')

        if len(password) < 6:
            flash('Password must be at least 6 characters.', 'error')
            return render_template('auth/register.html')

        if not shop_name or not tailor_name:
            flash('Shop name and Tailor name are required.', 'error')
            return render_template('auth/register.html')

        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash('An atelier with this email is already registered. Please sign in.', 'error')
            return render_template('auth/register.html')

        new_user = User(
            email=email,
            shop_name=shop_name,
            tailor_name=tailor_name,
            phone=phone,
            address=address,
            currency_symbol='₹'
        )
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()

        login_user(new_user)
        flash('Atelier registered successfully! Welcome to AlterTrack.', 'success')
        return redirect(url_for('dashboard'))

    return render_template('auth/register.html')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been signed out.', 'info')
    return redirect(url_for('landing'))


# -------------------------------------------------------------
# TAILOR DASHBOARD & ORDER MANAGEMENT (Scoped by tailor_id)
# -------------------------------------------------------------

@app.route('/dashboard')
@login_required
def dashboard():
    """Tailor admin dashboard matching Stitch dashboard screen."""
    # Filter strictly for the logged-in tailor
    tailor_orders = Order.query.filter_by(tailor_id=current_user.id)

    # Search & filters from query params
    search_query = request.args.get('q', '').strip()
    status_filter = request.args.get('status', 'all').strip().lower()
    category_filter = request.args.get('category', '').strip()
    payment_filter = request.args.get('payment', '').strip()

    # Metrics calculation
    all_orders = tailor_orders.all()
    active_dockets_count = len([o for o in all_orders if o.status != 'collected'])
    in_progress_count = len([o for o in all_orders if o.status in ('cutting', 'sewing', 'pressing')])
    ready_count = len([o for o in all_orders if o.status == 'ready'])
    urgent_count = len([o for o in all_orders if (o.is_urgent or o.is_overdue or o.is_due_today) and o.status != 'collected'])
    
    # Financial metrics
    total_weekly_intake = sum(o.total_amount for o in all_orders)
    total_collected = sum(o.advance_amount for o in all_orders)
    total_pending = sum(o.balance_amount for o in all_orders)

    # Apply search filter
    query = tailor_orders
    if search_query:
        search_term = f"%{search_query}%"
        query = query.filter(
            db.or_(
                Order.customer_name.ilike(search_term),
                Order.customer_phone.ilike(search_term),
                Order.tracking_id.ilike(search_term),
                Order.fabric_details.ilike(search_term),
                Order.alteration_notes.ilike(search_term)
            )
        )

    # Apply tab/status filters
    if status_filter == 'ready':
        query = query.filter_by(status='ready')
    elif status_filter == 'urgent':
        today = date.today()
        query = query.filter(
            db.and_(
                Order.status != 'collected',
                db.or_(Order.is_urgent == True, Order.due_date <= today)
            )
        )
    elif status_filter == 'in_progress':
        query = query.filter(Order.status.in_(['cutting', 'sewing', 'pressing']))
    elif status_filter == 'collected':
        query = query.filter_by(status='collected')
    elif status_filter == 'intake':
        query = query.filter_by(status='intake')

    if category_filter:
        query = query.filter_by(article_category=category_filter)

    if payment_filter:
        query = query.filter_by(payment_status=payment_filter)

    orders = query.order_by(Order.is_urgent.desc(), Order.due_date.asc(), Order.created_at.desc()).all()

    # Get distinct categories for filter dropdown
    categories = sorted(list(set(o.article_category for o in all_orders if o.article_category)))

    return render_template(
        'dashboard/index.html',
        orders=orders,
        active_dockets_count=active_dockets_count,
        in_progress_count=in_progress_count,
        ready_count=ready_count,
        urgent_count=urgent_count,
        total_weekly_intake=total_weekly_intake,
        total_collected=total_collected,
        total_pending=total_pending,
        search_query=search_query,
        status_filter=status_filter,
        category_filter=category_filter,
        payment_filter=payment_filter,
        categories=categories
    )


@app.route('/orders/new', methods=['GET', 'POST'])
@login_required
def new_order():
    """Create a new alteration or bespoke docket matching Stitch add_order design."""
    if request.method == 'POST':
        customer_name = request.form.get('customer_name', '').strip()
        customer_phone = request.form.get('customer_phone', '').strip()
        customer_email = request.form.get('customer_email', '').strip()
        is_vip = bool(request.form.get('is_vip'))

        article_category = request.form.get('article_category', 'Suit / Blazer').strip()
        fabric_details = request.form.get('fabric_details', '').strip()
        location_bay = request.form.get('location_bay', 'Bay 1 • Rack A').strip()
        alteration_notes = request.form.get('alteration_notes', '').strip()
        measurements = request.form.get('measurements', '').strip()

        status = request.form.get('status', 'intake').strip()
        is_urgent = bool(request.form.get('is_urgent'))
        
        due_date_str = request.form.get('due_date', '').strip()
        try:
            due_date = datetime.strptime(due_date_str, '%Y-%m-%d').date() if due_date_str else date.today()
        except ValueError:
            due_date = date.today()

        try:
            total_amount = float(request.form.get('total_amount', 0.0))
        except ValueError:
            total_amount = 0.0

        try:
            advance_amount = float(request.form.get('advance_amount', 0.0))
        except ValueError:
            advance_amount = 0.0

        # Backend validations
        if not customer_name:
            flash('Customer name is required.', 'error')
            return render_template('dashboard/order_form.html', order=None)

        if not customer_phone:
            flash('Customer mobile phone is required for tracking verification.', 'error')
            return render_template('dashboard/order_form.html', order=None)

        tracking_id = Order.generate_tracking_id()

        order = Order(
            tailor_id=current_user.id,
            tracking_id=tracking_id,
            customer_name=customer_name,
            customer_phone=customer_phone,
            customer_email=customer_email,
            is_vip=is_vip,
            article_category=article_category,
            fabric_details=fabric_details,
            location_bay=location_bay,
            alteration_notes=alteration_notes,
            measurements=measurements,
            status=status,
            is_urgent=is_urgent,
            due_date=due_date,
            total_amount=total_amount,
            advance_amount=advance_amount
        )
        order.update_payment_status()
        db.session.add(order)
        db.session.flush()

        # Log creation
        log = OrderStatusLog(
            order_id=order.id,
            from_status=None,
            to_status=status,
            note="Order docket registered at boutique counter."
        )
        db.session.add(log)
        db.session.commit()

        flash(f"Docket #{order.tracking_id} successfully created for {order.customer_name}!", 'success')
        return redirect(url_for('order_detail', order_id=order.id))

    # Pre-generate candidate tracking ID for preview
    candidate_id = Order.generate_tracking_id()
    return render_template('dashboard/order_form.html', order=None, candidate_id=candidate_id)


@app.route('/orders/<int:order_id>')
@login_required
def order_detail(order_id):
    """View details of a specific order docket matching Stitch order_details screen."""
    order = Order.query.filter_by(id=order_id, tailor_id=current_user.id).first_or_404()
    logs = order.status_logs.all()
    return render_template('dashboard/order_detail.html', order=order, logs=logs)


@app.route('/orders/<int:order_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_order(order_id):
    """Edit order details and specifications."""
    order = Order.query.filter_by(id=order_id, tailor_id=current_user.id).first_or_404()

    if request.method == 'POST':
        order.customer_name = request.form.get('customer_name', '').strip()
        order.customer_phone = request.form.get('customer_phone', '').strip()
        order.customer_email = request.form.get('customer_email', '').strip()
        order.is_vip = bool(request.form.get('is_vip'))

        order.article_category = request.form.get('article_category', 'Suit / Blazer').strip()
        order.fabric_details = request.form.get('fabric_details', '').strip()
        order.location_bay = request.form.get('location_bay', '').strip()
        order.alteration_notes = request.form.get('alteration_notes', '').strip()
        order.measurements = request.form.get('measurements', '').strip()

        new_status = request.form.get('status', order.status).strip()
        if new_status != order.status:
            log = OrderStatusLog(
                order_id=order.id,
                from_status=order.status,
                to_status=new_status,
                note=f"Status updated via docket editor to {new_status}."
            )
            db.session.add(log)
            order.status = new_status

        order.is_urgent = bool(request.form.get('is_urgent'))

        due_date_str = request.form.get('due_date', '').strip()
        try:
            order.due_date = datetime.strptime(due_date_str, '%Y-%m-%d').date() if due_date_str else order.due_date
        except ValueError:
            pass

        try:
            order.total_amount = float(request.form.get('total_amount', 0.0))
        except ValueError:
            pass

        try:
            order.advance_amount = float(request.form.get('advance_amount', 0.0))
        except ValueError:
            pass

        order.update_payment_status()
        order.updated_at = utc_now()
        db.session.commit()

        flash(f"Docket #{order.tracking_id} updated successfully.", 'success')
        return redirect(url_for('order_detail', order_id=order.id))

    return render_template('dashboard/order_form.html', order=order)


@app.route('/orders/<int:order_id>/status', methods=['POST'])
@login_required
def update_status(order_id):
    """Directly update workflow status stage (Intake, Cutting, Sewing, Pressing, Ready, Collected)."""
    order = Order.query.filter_by(id=order_id, tailor_id=current_user.id).first_or_404()
    next_status = request.form.get('status')
    note = request.form.get('note', '').strip()

    valid_statuses = ['intake', 'cutting', 'sewing', 'pressing', 'ready', 'collected']
    if next_status in valid_statuses and next_status != order.status:
        old_status = order.status
        order.status = next_status
        order.updated_at = utc_now()

        log = OrderStatusLog(
            order_id=order.id,
            from_status=old_status,
            to_status=next_status,
            note=note or f"Stage transitioned from {old_status} to {next_status}."
        )
        db.session.add(log)
        db.session.commit()
        flash(f"Docket #{order.tracking_id} stage changed to {next_status.upper()}!", 'success')
    else:
        flash("Invalid status update.", 'error')

    return redirect(request.referrer or url_for('order_detail', order_id=order.id))


@app.route('/orders/<int:order_id>/payment', methods=['POST'])
@login_required
def update_payment(order_id):
    """Update payment amount collected."""
    order = Order.query.filter_by(id=order_id, tailor_id=current_user.id).first_or_404()
    action = request.form.get('action')

    if action == 'mark_full':
        order.advance_amount = order.total_amount
    elif action == 'add_amount':
        try:
            additional = float(request.form.get('additional_amount', 0))
            order.advance_amount = min(order.total_amount, order.advance_amount + additional)
        except ValueError:
            pass

    order.update_payment_status()
    order.updated_at = utc_now()
    db.session.commit()

    flash(f"Payment updated for #{order.tracking_id}. Status: {order.payment_status.upper()}", 'success')
    return redirect(request.referrer or url_for('order_detail', order_id=order.id))


@app.route('/orders/<int:order_id>/delete', methods=['POST'])
@login_required
def delete_order(order_id):
    """Delete an order docket."""
    order = Order.query.filter_by(id=order_id, tailor_id=current_user.id).first_or_404()
    tracking_id = order.tracking_id
    db.session.delete(order)
    db.session.commit()

    flash(f"Order #{tracking_id} has been deleted.", 'info')
    return redirect(url_for('dashboard'))


# -------------------------------------------------------------
# APPLICATION INITIALIZATION
# -------------------------------------------------------------

def init_app():
    with app.app_context():
        db.create_all()
        seed_database()

init_app()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
