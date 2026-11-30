import os
import unittest
from datetime import date, timedelta
from app import app
from models import db, User, Order, OrderStatusLog

class AlterTrackTestCase(unittest.TestCase):
    def setUp(self):
        app.config['TESTING'] = True
        app.config['WTF_CSRF_ENABLED'] = False
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.app = app.test_client()

        with app.app_context():
            db.create_all()
            # Create two separate tailor accounts
            tailor1 = User(
                email="tailor1@test.com",
                shop_name="Atelier Alpha",
                tailor_name="Master Tailor One",
                phone="9820000001",
                address="Alpha St"
            )
            tailor1.set_password("pass123")

            tailor2 = User(
                email="tailor2@test.com",
                shop_name="Atelier Beta",
                tailor_name="Master Tailor Two",
                phone="9820000002",
                address="Beta St"
            )
            tailor2.set_password("pass123")

            db.session.add_all([tailor1, tailor2])
            db.session.commit()

            # Create sample order for Tailor 1
            order1 = Order(
                tailor_id=tailor1.id,
                tracking_id="ALT-1001",
                customer_name="John Doe",
                customer_phone="9876543210",
                customer_email="john@example.com",
                article_category="Suit / Blazer",
                fabric_details="English Wool",
                location_bay="Bay 1",
                alteration_notes="Hem pants 1 inch",
                status="intake",
                is_urgent=False,
                due_date=date.today() + timedelta(days=2),
                total_amount=3000.0,
                advance_amount=1000.0
            )
            order1.update_payment_status()

            # Create sample order for Tailor 2
            order2 = Order(
                tailor_id=tailor2.id,
                tracking_id="ALT-2001",
                customer_name="Jane Smith",
                customer_phone="9812345678",
                customer_email="jane@example.com",
                article_category="Evening Gown",
                fabric_details="Silk Satin",
                location_bay="Bay 2",
                status="ready",
                is_urgent=True,
                due_date=date.today(),
                total_amount=5000.0,
                advance_amount=5000.0
            )
            order2.update_payment_status()

            db.session.add_all([order1, order2])
            db.session.commit()

            # Add status log
            log1 = OrderStatusLog(order_id=order1.id, from_status=None, to_status="intake", note="Registered")
            db.session.add(log1)
            db.session.commit()

    def tearDown(self):
        with app.app_context():
            db.session.remove()
            db.drop_all()

    def login_tailor(self, email="tailor1@test.com", password="pass123"):
        return self.app.post('/login', data={'email': email, 'password': password}, follow_redirects=True)

    def test_landing_page(self):
        """1. Verify public landing page renders successfully."""
        response = self.app.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'AlterTrack', response.data)
        self.assertIn(b'Bespoke', response.data)

    def test_tailor_registration_and_login(self):
        """2. Verify tailor registration, login, and session."""
        reg_response = self.app.post('/register', data={
            'email': 'newtailor@test.com',
            'password': 'password123',
            'shop_name': 'New Modern Atelier',
            'tailor_name': 'New Master',
            'phone': '9998887776',
            'address': 'New Atelier St'
        }, follow_redirects=True)
        self.assertEqual(reg_response.status_code, 200)
        self.assertIn(b'New Modern Atelier', reg_response.data)

        # Logout
        logout_response = self.app.get('/logout', follow_redirects=True)
        self.assertEqual(logout_response.status_code, 200)

        # Login again
        login_response = self.login_tailor('newtailor@test.com', 'password123')
        self.assertEqual(login_response.status_code, 200)
        self.assertIn(b'New Master', login_response.data)

    def test_multi_tenant_data_isolation(self):
        """3. Maintain separate data for each tailor account."""
        # Login as Tailor 1
        self.login_tailor('tailor1@test.com', 'pass123')
        resp1 = self.app.get('/dashboard')
        self.assertIn(b'ALT-1001', resp1.data)
        self.assertIn(b'John Doe', resp1.data)
        # Tailor 1 must NOT see Tailor 2's orders
        self.assertNotIn(b'ALT-2001', resp1.data)
        self.assertNotIn(b'Jane Smith', resp1.data)

        # Try to access Tailor 2's order directly -> 404
        direct_resp = self.app.get('/orders/2')
        self.assertEqual(direct_resp.status_code, 404)

        # Login as Tailor 2
        self.app.get('/logout')
        self.login_tailor('tailor2@test.com', 'pass123')
        resp2 = self.app.get('/dashboard')
        self.assertIn(b'ALT-2001', resp2.data)
        self.assertIn(b'Jane Smith', resp2.data)
        self.assertNotIn(b'ALT-1001', resp2.data)
        self.assertNotIn(b'John Doe', resp2.data)

    def test_order_crud_operations(self):
        """4. Tailors can create, edit, and delete orders."""
        self.login_tailor('tailor1@test.com', 'pass123')

        # Create Order
        create_resp = self.app.post('/orders/new', data={
            'customer_name': 'Robert Downey',
            'customer_phone': '9820555555',
            'customer_email': 'robert@test.com',
            'is_vip': '1',
            'article_category': 'Suit / Blazer',
            'fabric_details': 'Italian Cashmere Blend',
            'location_bay': 'Bay 4 • Slot 10',
            'alteration_notes': 'Slim fit suppress waist',
            'measurements': 'Chest 42',
            'status': 'cutting',
            'is_urgent': '1',
            'due_date': (date.today() + timedelta(days=1)).strftime('%Y-%m-%d'),
            'total_amount': '6000.00',
            'advance_amount': '3000.00'
        }, follow_redirects=True)
        self.assertEqual(create_resp.status_code, 200)
        self.assertIn(b'Robert Downey', create_resp.data)

        with app.app_context():
            new_ord = Order.query.filter_by(customer_name='Robert Downey').first()
            self.assertIsNotNone(new_ord)
            self.assertTrue(new_ord.tracking_id.startswith('ALT-'))
            self.assertEqual(new_ord.payment_status, 'partial')
            order_id = new_ord.id

        # Edit Order
        edit_resp = self.app.post(f'/orders/{order_id}/edit', data={
            'customer_name': 'Robert Downey Jr.',
            'customer_phone': '9820555555',
            'article_category': 'Suit / Blazer',
            'status': 'sewing',
            'due_date': (date.today() + timedelta(days=1)).strftime('%Y-%m-%d'),
            'total_amount': '6500.00',
            'advance_amount': '6500.00'
        }, follow_redirects=True)
        self.assertEqual(edit_resp.status_code, 200)
        self.assertIn(b'Robert Downey Jr.', edit_resp.data)

        with app.app_context():
            updated_ord = Order.query.get(order_id)
            self.assertEqual(updated_ord.status, 'sewing')
            self.assertEqual(updated_ord.payment_status, 'paid')

        # Delete Order
        del_resp = self.app.post(f'/orders/{order_id}/delete', follow_redirects=True)
        self.assertEqual(del_resp.status_code, 200)
        with app.app_context():
            deleted_ord = Order.query.get(order_id)
            self.assertIsNone(deleted_ord)

    def test_order_status_updates(self):
        """5. Order status updates and timeline logging."""
        self.login_tailor('tailor1@test.com', 'pass123')
        status_resp = self.app.post('/orders/1/status', data={
            'status': 'pressing',
            'note': 'Pressing with steam iron'
        }, follow_redirects=True)
        self.assertEqual(status_resp.status_code, 200)

        with app.app_context():
            ord1 = Order.query.get(1)
            self.assertEqual(ord1.status, 'pressing')
            logs = ord1.status_logs.all()
            self.assertTrue(any(l.to_status == 'pressing' for l in logs))

    def test_customer_public_tracking_and_privacy(self):
        """6. Customer tracking with ticket ID & phone, preserving privacy."""
        # 6a. Valid tracking by last 4 digits of phone
        track_resp = self.app.get('/track?ticket=ALT-1001&phone=3210')
        self.assertEqual(track_resp.status_code, 200)
        self.assertIn(b'ALT-1001', track_resp.data)
        self.assertIn(b'English Wool', track_resp.data)
        # Privacy check: Customer name must be masked (e.g. "John D." not full identity)
        self.assertIn(b'John D.', track_resp.data)
        # Privacy check: Customer full phone (9876543210) must NEVER be exposed publicly
        self.assertNotIn(b'9876543210', track_resp.data)

        # 6b. Invalid phone mismatch -> Must fail
        bad_phone_resp = self.app.get('/track?ticket=ALT-1001&phone=9999')
        self.assertEqual(bad_phone_resp.status_code, 200)
        self.assertIn(b'Garment Not Found', bad_phone_resp.data)

        # 6c. Invalid ticket -> Must fail
        bad_ticket_resp = self.app.get('/track?ticket=ALT-9999&phone=3210')
        self.assertEqual(bad_ticket_resp.status_code, 200)
        self.assertIn(b'Garment Not Found', bad_ticket_resp.data)

    def test_search_and_filters(self):
        """7. Dashboard search and filtering."""
        self.login_tailor('tailor1@test.com', 'pass123')

        # Search by customer name
        search_resp = self.app.get('/dashboard?q=John')
        self.assertIn(b'ALT-1001', search_resp.data)

        # Filter by ready status (tailor 1 has no ready orders yet)
        filter_ready = self.app.get('/dashboard?status=ready')
        self.assertNotIn(b'ALT-1001', filter_ready.data)

    def test_language_toggle(self):
        """8. Tamil/English language toggle."""
        # Set to Tamil
        ta_resp = self.app.get('/set-language/ta', follow_redirects=True)
        self.assertEqual(ta_resp.status_code, 200)
        # Verify Tamil content appears
        self.assertIn('ஆல்டர்ட்ராக்'.encode('utf-8'), ta_resp.data)

        # Switch back to English
        en_resp = self.app.get('/set-language/en', follow_redirects=True)
        self.assertEqual(en_resp.status_code, 200)
        self.assertIn(b'AlterTrack', en_resp.data)

if __name__ == '__main__':
    unittest.main()
