# ============================================================
#  database.py  -  DATA TIER (SQLite)
#  4 جداول: cars / customers / rentals / users
#  الدوال هنا بتنفذ SQL بس، من غير أي قواعد شغل (دي في logic.py).
# ============================================================
import sqlite3
from datetime import date, timedelta

DB = "driveeasy.db"          # اسم ملف الداتابيز (SQLite بيعمله لوحده)

ROLES = ("manager", "employee")


def run(sql, params=()):
    """بتنفذ أي أمر SQL. params = القيم اللي بتتحط مكان علامات الاستفهام ?"""
    con = sqlite3.connect(DB)
    con.execute("PRAGMA foreign_keys = ON;")
    cur = con.execute(sql, params)
    rows = cur.fetchall()
    con.commit()
    con.close()
    return rows


# ============================================================
#  جدول USERS - المستخدمين (Login + الصلاحيات)
#  role = manager (مدير)  /  employee (موظف)
# ============================================================
def create_users_table():
    old = run("PRAGMA table_info(users)")
    if old and "role" not in [col[1] for col in old]:
        # داتابيز قديمة (من غير role) → ننقل المستخدمين للشكل الجديد
        old_users = run("SELECT username, password, full_name FROM users")
        run("DROP TABLE users")
    else:
        old_users = []
    run("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            username TEXT UNIQUE,
            password TEXT,
            full_name TEXT,
            role TEXT
        )
    """)
    for u in old_users:
        role = "manager" if u[0] == "owner" else "employee"
        insert_user(u[0], u[1], u[2], role)


def insert_user(username, password, full_name, role):
    run(
        """
        INSERT INTO users (username, password, full_name, role)
        VALUES (?, ?, ?, ?)""",
        (username, password, full_name, role),
    )


def check_user(username, password):
    """بترجع (id, full_name, role) لو صح، وإلا None"""
    rows = run(
        """
        SELECT users.id, users.full_name, users.role
        FROM users
        WHERE users.username = ? AND users.password = ?
        """,
        (username, password),
    )
    if len(rows) == 0:
        return None
    return rows[0]


def get_all_users():
    """من غير الباسورد"""
    return run("SELECT id, username, full_name, role FROM users ORDER BY id")


def get_only_user(user_id):
    rows = run("SELECT id, username, full_name, role FROM users WHERE id = ?", (user_id,))
    return rows[0] if rows else None


def delete_user(user_id):
    run("DELETE FROM users WHERE id = ?", (user_id,))


# ============================================================
#  جدول CUSTOMERS - العملاء
# ============================================================
def create_table_customer():
    run("""
        CREATE TABLE IF NOT EXISTS customers
        (
            id INTEGER PRIMARY KEY,
            name TEXT,
            license_no TEXT UNIQUE,
            phone TEXT,
            license_expiry TEXT,
            unpaid_fees REAL DEFAULT 0
        ) """)

# لازم نضيف مكتبة re فوق
# للتأكد انها حروف ومسافات بس
import re
def valid_name(name):
    cleaned = name.strip()
    if not cleaned:
        return False
    return bool(re.fullmatch(r"[\u0600-\u06FFa-zA-Z\s]+", cleaned))

def validate_customer(name, license_no, phone, license_expiry):
    try:
        if not str(name).strip():
            raise ValueError("Name is required")
        if not valid_name(name):
            raise ValueError("Name is invalid")
        if not str(license_no).strip():
            raise ValueError("License number is required")
        if not str(phone).strip():
            raise ValueError("Phone is required")
        if not str(license_expiry).strip():
            raise ValueError("License expiry is required")
    except (TypeError, ValueError) as e:
        raise ValueError(str(e)) from e


def insert_customer(name, license_no, phone, license_expiry):
    validate_customer(name, license_no, phone, license_expiry)
    run(
        """
        INSERT INTO customers (name, license_no, phone, license_expiry)
        VALUES (?, ?, ?, ?)
        """,
        (name, license_no, phone, license_expiry),
    )


def get_all_customers():
    return run("""
        SELECT id, name, license_no, phone, license_expiry, unpaid_fees
        FROM customers
        ORDER BY id
    """)


def get_only_customer(c_id):
    rows = run(
        """
        SELECT id, name, license_no, phone, license_expiry, unpaid_fees
        FROM customers
        WHERE id = ?
        """,
        (c_id,),
    )
    return rows[0] if rows else None


def get_customer_by_license(license_no):
    rows = run(
        """
        SELECT id, name, license_no, phone, license_expiry, unpaid_fees
        FROM customers
        WHERE license_no = ?
        """,
        (license_no,),
    )
    return rows[0] if rows else None


def search_customer(keyword):
    word = f"%{keyword}%"
    return run(
        """
        SELECT id, name, license_no, phone, license_expiry, unpaid_fees
        FROM customers
        WHERE name LIKE ? OR license_no LIKE ? OR phone LIKE ?
        ORDER BY id
        """,
        (word, word, word),
    )


def get_customers_with_unpaid_fees():
    return run(
        """
        SELECT id, name, license_no, phone, license_expiry, unpaid_fees
        FROM customers
        WHERE unpaid_fees > 0
        ORDER BY unpaid_fees DESC
        """
    )


def has_unpaid_fees(c_id):
    rows = run("SELECT unpaid_fees FROM customers WHERE id = ?", (c_id,))
    if not rows:
        raise ValueError("Customer not found")
    return (rows[0][0] or 0) > 0


def update_customer(c_id, name, phone, license_expiry):
    run(
        """
        UPDATE customers
        SET name = ?, phone = ?, license_expiry = ?
        WHERE id = ?
        """,
        (name, phone, license_expiry, c_id),
    )


def add_unpaid_fee(c_id, amount):
    run("UPDATE customers SET unpaid_fees = unpaid_fees + ? WHERE id = ?", (amount, c_id))


def clear_unpaid_fees(c_id):
    run("UPDATE customers SET unpaid_fees = 0 WHERE id = ?", (c_id,))


def delete_customer(c_id):
    run("DELETE FROM customers WHERE id = ?", (c_id,))


# ============================================================
#  جدول CARS - العربيات
# ============================================================
def create_cars_table():
    run("""
        CREATE TABLE IF NOT EXISTS cars (
            id INTEGER PRIMARY KEY,
            plate TEXT UNIQUE,
            model TEXT,
            daily_rate REAL,
            status TEXT,
            km INTEGER DEFAULT 0,
            service_km INTEGER DEFAULT 0
        )
    """)
    cols = [col[1] for col in run("PRAGMA table_info(cars)")]     # داتابيز قديمة → نضيف الأعمدة
    if "km" not in cols:
        run("ALTER TABLE cars ADD COLUMN km INTEGER DEFAULT 0")
    if "service_km" not in cols:
        run("ALTER TABLE cars ADD COLUMN service_km INTEGER DEFAULT 0")


def validate_car(plate, model, daily_rate):
    try:
        if not str(plate).strip():
            raise ValueError("Plate is required")
        if not str(model).strip():
            raise ValueError("Model is required")
        if float(daily_rate) <= 0:
            raise ValueError("Daily rate must be more than 0")
    except (TypeError, ValueError) as e:
        raise ValueError(str(e)) from e


def insert_car(plate, model, daily_rate, status="Free"):
    validate_car(plate, model, daily_rate)
    run(
        "INSERT INTO cars (plate, model, daily_rate, status) VALUES (?, ?, ?, ?)",
        (plate, model, daily_rate, status),
    )


def get_all_cars():
    return run("SELECT id, plate, model, daily_rate, status FROM cars ORDER BY id")


def get_only_car(car_id):
    rows = run("SELECT id, plate, model, daily_rate, status FROM cars WHERE id=?", (car_id,))
    return rows[0] if rows else None


def get_available_cars():
    return run("SELECT id, plate, model, daily_rate, status FROM cars WHERE status = 'Free'")


def set_car_status(car_id, status):
    run("UPDATE cars SET status = ? WHERE id = ?", (status, car_id))


def get_car_km(car_id):
    """بترجع (km الحالي، km وقت آخر صيانة) للعربية"""
    rows = run("SELECT km, service_km FROM cars WHERE id = ?", (car_id,))
    return (rows[0][0] or 0, rows[0][1] or 0) if rows else (0, 0)


def set_car_km(car_id, km, service_km=None):
    """بتسجل العداد، ولو service_km اتبعت بتسجل كمان آخر صيانة"""
    if service_km is None:
        run("UPDATE cars SET km = ? WHERE id = ?", (km, car_id))
    else:
        run("UPDATE cars SET km = ?, service_km = ? WHERE id = ?", (km, service_km, car_id))


def update_car_rate(car_id, new_rate):
    run("UPDATE cars SET daily_rate = ? WHERE id = ?", (new_rate, car_id))


def search_cars(keyword):
    word = f"%{keyword}%"
    return run(
        "SELECT id, plate, model, daily_rate, status FROM cars WHERE plate LIKE ? OR model LIKE ?",
        (word, word),
    )


def delete_car(car_id):
    run("DELETE FROM cars WHERE id = ?", (car_id,))


def set_car_rented(car_id):
    """(كانت rent_car) بتغيّر الحالة لـ Rented بعد التأكد إنها Free"""
    rows = run("SELECT status FROM cars WHERE id = ?", (car_id,))
    if not rows:
        raise ValueError("Car not found")
    if rows[0][0] != "Free":
        raise ValueError("Car is not available for rent")
    run("UPDATE cars SET status = 'Rented' WHERE id = ?", (car_id,))


def return_car(car_id, status="Free"):
    if status not in ("Free", "Service", "Maintenance"):
        raise ValueError("Return status must be 'Free', 'Service', or 'Maintenance'")
    run("UPDATE cars SET status = ? WHERE id = ?", (status, car_id))


# ============================================================
#  جدول RENTALS - الإيجارات (بيربط العربية بالعميل)
# ============================================================
def create_rentals_table():
    run("""
        CREATE TABLE IF NOT EXISTS rentals (
            id INTEGER PRIMARY KEY,
            car_id INTEGER REFERENCES cars(id),
            customer_id INTEGER REFERENCES customers(id),
            start_date TEXT,
            due_date TEXT,
            returned TEXT,
            fee REAL,
            deposit REAL
        )
    """)


def insert_rental(car_id, customer_id, start_date, due_date, deposit):
    run(
        """
        INSERT INTO rentals (car_id, customer_id, start_date, due_date, deposit)
        VALUES (?, ?, ?, ?, ?)
        """,
        (car_id, customer_id, start_date, due_date, deposit),
    )


def open_rental(plate):
    """الإيجار المفتوح (اللي لسه ما رجعش) لعربية معينة، أو None"""
    rows = run(
        """
        SELECT rentals.id, rentals.car_id, rentals.customer_id, rentals.start_date,
               rentals.due_date, rentals.deposit, cars.daily_rate
        FROM rentals
        JOIN cars ON cars.id = rentals.car_id
        WHERE cars.plate = ? AND rentals.returned IS NULL
        """,
        (plate,),
    )
    if len(rows) == 0:
        return None
    return rows[0]


def close_rental(rental_id, return_date, fee):
    run("UPDATE rentals SET returned = ?, fee = ? WHERE id = ?", (return_date, fee, rental_id))


def get_all_rentals():
    return run("""
        SELECT rentals.id, cars.plate, customers.name, rentals.start_date,
               rentals.due_date, rentals.returned, rentals.fee
        FROM rentals
        JOIN cars ON cars.id = rentals.car_id
        JOIN customers ON customers.id = rentals.customer_id
        ORDER BY rentals.id DESC
    """)


def get_revenue_report():
    return run("""
        SELECT cars.plate, cars.model, COUNT(rentals.id), COALESCE(SUM(rentals.fee), 0)
        FROM cars
        LEFT JOIN rentals ON rentals.car_id = cars.id AND rentals.returned IS NOT NULL
        GROUP BY cars.id
        ORDER BY 4 DESC
    """)


# ============================================================
#  إنشاء كل الجداول + بيانات تجريبية
# ============================================================
def create_tables():
    create_cars_table()
    create_table_customer()
    create_rentals_table()        # بعد cars و customers عشان بيشاور عليهم
    create_users_table()
    if run("SELECT COUNT(*) FROM cars")[0][0] == 0:    # لو فاضي ضيف بيانات تجريبية
        insert_sample_data()
    if run("SELECT COUNT(*) FROM users")[0][0] == 0:   # مستخدمين افتراضيين لو مفيش
        insert_user("clerk", "1234", "Aya Emad", "employee")
        insert_user("owner", "1234", "Owner", "manager")


def insert_sample_data():
    cars = [("ABC 123", "Kia Rio", 40, "Free"), ("XYZ 987", "Hyundai i10", 35, "Rented"),
            ("QWE 456", "Toyota Yaris", 45, "Service"), ("DEF 321", "Nissan Sunny", 38, "Free"),
            ("GHI 654", "Honda Civic", 60, "Free"), ("JKL 111", "Chevrolet Aveo", 33, "Free"),
            ("MNO 222", "Skoda Octavia", 55, "Free"), ("PQR 333", "Fiat Tipo", 42, "Free")]
    for c in cars:
        insert_car(c[0], c[1], c[2], c[3])

    for car_id, km, service_km in [(1, 12000, 9000), (2, 20000, 16000), (3, 30000, 24000),
                                   (4, 8000, 5000), (5, 15000, 12000)]:
        set_car_km(car_id, km, service_km)                 # عدادات تجريبية

    today = date.today()
    insert_customer("Omar Khaled", "L-1001", "0100000001", str(today + timedelta(days=700)))
    insert_customer("Sara Mostafa", "L-1002", "0100000002", str(today + timedelta(days=500)))
    insert_customer("Ahmed Hany", "L-1003", "0100000003", str(today + timedelta(days=300)))
    insert_customer("Laila Fouad", "L-1004", "0100000004", str(today - timedelta(days=30)))  # رخصة منتهية
    insert_customer("Youssef Adel", "L-1005", "0100000005", str(today + timedelta(days=900)))
    add_unpaid_fee(3, 50)                                  # Ahmed عليه غرامة

    # إيجار مفتوح للعربية XYZ 987 (id=2) متأخر يومين
    insert_rental(2, 1, str(today - timedelta(days=5)), str(today - timedelta(days=2)), 31.5)
