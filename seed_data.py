from datetime import date, timedelta
from models import db, User, Order, OrderStatusLog, utc_now

def seed_database():
    """Seeds the database with realistic sample tailor shops, dockets, and timeline logs."""
    # Check if data already exists
    if User.query.first():
        print("Database already seeded.")
        return

    print("Seeding initial tailor accounts and orders...")

    # Tailor 1: Masterji Rajesh Sharma - Atelier Heritage
    tailor1 = User(
        email="rajesh@atelierheritage.com",
        shop_name="Atelier Heritage",
        tailor_name="Masterji Rajesh Sharma",
        phone="+91 98200 11223",
        address="42 Linking Road, Bandra West, Mumbai",
        currency_symbol="₹"
    )
    tailor1.set_password("tailor123")

    # Tailor 2: Karthik Pandian - Chennai Bespoke Crafts
    tailor2 = User(
        email="karthik@chennaibespoke.com",
        shop_name="Chennai Bespoke Crafts",
        tailor_name="Karthik Pandian",
        phone="+91 94440 98765",
        address="14 North Usman Road, T. Nagar, Chennai",
        currency_symbol="₹"
    )
    tailor2.set_password("tailor123")

    db.session.add_all([tailor1, tailor2])
    db.session.commit()

    today = date.today()

    # Sample orders for Tailor 1 (Rajesh Sharma)
    orders_data_1 = [
        {
            "tracking_id": "ALT-1042",
            "customer_name": "Vikram Malhotra",
            "customer_phone": "9820188412",
            "customer_email": "vikram.malhotra@zenith.in",
            "is_vip": True,
            "article_category": "Suit / Blazer",
            "fabric_details": "Scottish Tweed Bespoke - Dark Moss Green • Pure Shetland Wool",
            "location_bay": "Bay 3 • Hanger 12",
            "alteration_notes": "Jacket waist suppress 1.25\", shorten sleeve 0.5\" from crown, trouser cuff 1.75\" with heavy turn-up.",
            "measurements": "Chest: 40\", Waist: 34\", Shoulder: 18.5\", Sleeve: 25.5\", Trouser Inseam: 31\"",
            "status": "ready",
            "is_urgent": True,
            "due_date": today,
            "total_amount": 4500.0,
            "advance_amount": 4500.0,
            "payment_status": "paid",
            "created_at": utc_now() - timedelta(days=4),
            "stages": [
                ("intake", "Initial docket recorded at boutique counter"),
                ("cutting", "Chalk marks applied and seam allowances cut"),
                ("sewing", "Canvas stitched & sleeve head set"),
                ("pressing", "Steam shaped and under-pressed"),
                ("ready", "Hand-finished, quality inspected, hung in Bay 3")
            ]
        },
        {
            "tracking_id": "ALT-1046",
            "customer_name": "Aarav Mehta",
            "customer_phone": "9811052341",
            "customer_email": "aarav.mehta@bespoke.in",
            "is_vip": True,
            "article_category": "Suit / Blazer",
            "fabric_details": "Raymond Mill Super 150s Wool Twill",
            "location_bay": "Cedar Rack B • Slot 4",
            "alteration_notes": "Taper leg opening to 14.5\", jacket chest let out 0.75\", replace standard horn buttons with smoked mother of pearl.",
            "measurements": "Chest: 42\", Waist: 36\", Inseam: 32\"",
            "status": "sewing",
            "is_urgent": False,
            "due_date": today + timedelta(days=2),
            "total_amount": 3800.0,
            "advance_amount": 2000.0,
            "payment_status": "partial",
            "created_at": utc_now() - timedelta(days=3),
            "stages": [
                ("intake", "Checked in with VIP styling notes"),
                ("cutting", "Seams ripped and recut"),
                ("sewing", "Currently at workstation #2 for hand basting")
            ]
        },
        {
            "tracking_id": "ALT-9042",
            "customer_name": "Rohan Mehra",
            "customer_phone": "9876543210",
            "customer_email": "rohan.mehra@atelier.com",
            "is_vip": False,
            "article_category": "Bespoke Shirt",
            "fabric_details": "Deconstructed Silk Linen Blazer / Albini Giza 87 Cotton",
            "location_bay": "Bay 1 • Hanger 07",
            "alteration_notes": "Collar narrow spread modification, slim fit darting on lower back.",
            "measurements": "Neck: 16\", Chest: 39\", Sleeve: 33\"",
            "status": "cutting",
            "is_urgent": False,
            "due_date": today + timedelta(days=4),
            "total_amount": 1800.0,
            "advance_amount": 1800.0,
            "payment_status": "paid",
            "created_at": utc_now() - timedelta(days=1),
            "stages": [
                ("intake", "Garment received for collar restyling"),
                ("cutting", "Marked chalk lines for back darting")
            ]
        },
        {
            "tracking_id": "ALT-8842",
            "customer_name": "Ananya Singhania",
            "customer_phone": "9930012345",
            "customer_email": "ananya@singhania.org",
            "is_vip": True,
            "article_category": "Evening Gown",
            "fabric_details": "Italian Heavy Silk Georgette with Zari hand embroidery",
            "location_bay": "VIP Vault Rack A",
            "alteration_notes": "Take in bodice 1\", reinforce delicate beaded shoulder straps, invisible zipper replacement.",
            "measurements": "Bust: 34\", Underbust: 29\", Waist: 27\", Length: 58\"",
            "status": "pressing",
            "is_urgent": True,
            "due_date": today,
            "total_amount": 6200.0,
            "advance_amount": 3000.0,
            "payment_status": "partial",
            "created_at": utc_now() - timedelta(days=2),
            "stages": [
                ("intake", "Intake inspection completed"),
                ("cutting", "Zari border trimmed and reset"),
                ("sewing", "Bodice seams taken in"),
                ("pressing", "Delicate steam press on velvet board")
            ]
        },
        {
            "tracking_id": "ALT-7719",
            "customer_name": "Karan Kapoor",
            "customer_phone": "9820567890",
            "customer_email": "karan.k@kapoor.co",
            "is_vip": False,
            "article_category": "Trousers",
            "fabric_details": "Vitale Barberis Canonico Flannel 340g",
            "location_bay": "Rack 4 • Slot 19",
            "alteration_notes": "Hem shortening 1.5\", add internal braces buttons, let out waist 0.5\".",
            "measurements": "Waist: 33\", Outseam: 41\"",
            "status": "intake",
            "is_urgent": False,
            "due_date": today + timedelta(days=5),
            "total_amount": 1200.0,
            "advance_amount": 0.0,
            "payment_status": "pending",
            "created_at": utc_now(),
            "stages": [
                ("intake", "Counter check-in complete, awaiting master cutter")
            ]
        },
        {
            "tracking_id": "ALT-6520",
            "customer_name": "Deepak Verma",
            "customer_phone": "9819998877",
            "customer_email": "",
            "is_vip": False,
            "article_category": "Suit / Blazer",
            "fabric_details": "English Worsted Wool Navy 280g",
            "location_bay": "Bay 2 • Hanger 18",
            "alteration_notes": "Sleeve shortening with functional buttonholes relocated.",
            "measurements": "Chest: 38\", Sleeve: 24\"",
            "status": "sewing",
            "is_urgent": True,
            "due_date": today - timedelta(days=1), # Overdue sample!
            "total_amount": 2500.0,
            "advance_amount": 1000.0,
            "payment_status": "partial",
            "created_at": utc_now() - timedelta(days=5),
            "stages": [
                ("intake", "Received urgent alteration"),
                ("cutting", "Pattern aligned"),
                ("sewing", "Buttonholes being hand stitched")
            ]
        },
        {
            "tracking_id": "ALT-5412",
            "customer_name": "Siddharth Oberoi",
            "customer_phone": "9845012399",
            "customer_email": "siddharth@oberoi.net",
            "is_vip": True,
            "article_category": "Overcoat",
            "fabric_details": "Loro Piana Double-Face Cashmere Camel",
            "location_bay": "Delivered / Archive",
            "alteration_notes": "Reline internal pockets with silk, tighten back belt strap.",
            "measurements": "Chest: 44\", Length: 46\"",
            "status": "collected",
            "is_urgent": False,
            "due_date": today - timedelta(days=3),
            "total_amount": 7500.0,
            "advance_amount": 7500.0,
            "payment_status": "paid",
            "created_at": utc_now() - timedelta(days=10),
            "stages": [
                ("intake", "Intake recorded"),
                ("cutting", "Silk lining cut"),
                ("sewing", "Stitched with hand pick-stitching"),
                ("pressing", "Steam shaped"),
                ("ready", "Inspected and packed in garment bag"),
                ("collected", "Customer collected at boutique counter")
            ]
        }
    ]

    for od in orders_data_1:
        stages = od.pop("stages")
        order = Order(tailor_id=tailor1.id, **od)
        db.session.add(order)
        db.session.flush() # get order.id

        prev_st = None
        for st, note in stages:
            log = OrderStatusLog(order_id=order.id, from_status=prev_st, to_status=st, note=note)
            db.session.add(log)
            prev_st = st

    # Sample orders for Tailor 2 (Chennai Bespoke Crafts - Tamil Nadu)
    orders_data_2 = [
        {
            "tracking_id": "ALT-2021",
            "customer_name": "Priya Sundaram",
            "customer_phone": "9444123456",
            "customer_email": "priya.s@chennaicrafts.in",
            "is_vip": True,
            "article_category": "Saree Blouse",
            "fabric_details": "Kanchipuram Pure Silk with Temple Zari Border",
            "location_bay": "Rack C • Hanger 03",
            "alteration_notes": "Princess cut stitching, deep back neck with potli buttons, elbow-length sleeves with zari piping.",
            "measurements": "Bust: 36\", Waist: 30\", Front Neck: 7\", Back Neck: 9.5\", Sleeve Length: 11\"",
            "status": "ready",
            "is_urgent": True,
            "due_date": today,
            "total_amount": 2200.0,
            "advance_amount": 2200.0,
            "payment_status": "paid",
            "created_at": utc_now() - timedelta(days=2),
            "stages": [
                ("intake", "Blouse piece checked and measurements confirmed"),
                ("cutting", "Paper pattern cut and fabric tailored"),
                ("sewing", "Princess cut padded lining stitched"),
                ("pressing", "Careful dry press applied"),
                ("ready", "Ready for bridal handover")
            ]
        },
        {
            "tracking_id": "ALT-2022",
            "customer_name": "Murugan Swaminathan",
            "customer_phone": "9840234567",
            "customer_email": "murugan@swaminathan.com",
            "is_vip": False,
            "article_category": "Kurta / Sherwani",
            "fabric_details": "Raw Silk Cream Matka with Gold Zari threadwork",
            "location_bay": "Bay 1 • Hanger 09",
            "alteration_notes": "Chest taper 1\", side slits reinforcement, churidar waist fitting.",
            "measurements": "Chest: 41\", Length: 42\", Shoulder: 18\"",
            "status": "sewing",
            "is_urgent": False,
            "due_date": today + timedelta(days=3),
            "total_amount": 3500.0,
            "advance_amount": 1500.0,
            "payment_status": "partial",
            "created_at": utc_now() - timedelta(days=1),
            "stages": [
                ("intake", "Order placed for festival bespoke kurta"),
                ("cutting", "Marked and cut with precision"),
                ("sewing", "Currently sewing side seams and collar")
            ]
        }
    ]

    for od in orders_data_2:
        stages = od.pop("stages")
        order = Order(tailor_id=tailor2.id, **od)
        db.session.add(order)
        db.session.flush()

        prev_st = None
        for st, note in stages:
            log = OrderStatusLog(order_id=order.id, from_status=prev_st, to_status=st, note=note)
            db.session.add(log)
            prev_st = st

    db.session.commit()
    print("Database seeding completed successfully!")

if __name__ == "__main__":
    from app import app
    with app.app_context():
        db.create_all()
        seed_database()
