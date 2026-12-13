# ايلاريه
import sqlite3
from datetime import datetime
from database import *

LATE_RATE = 1.5       # غرامة التأخير = 150% من سعر اليوم
DEPOSIT_RATE = 0.30   # التأمين = 30% من الإيجار
MAX_DAYS = 14         # أقصى مدة إيجار
SERVICE_KM = 5000     # R7: بعد 5000 كم من آخر صيانة العربية تروح الصيانة

# ---------- الصلاحيات: كل دور يفتح أنهي صفحات ----------
PERMISSIONS = {
    "employee": ["dash", "rent", "ret", "cust"],
    "manager":  ["dash", "rent", "ret", "cust", "cars", "rep", "users"],
}


class ValidationError(Exception):
    """بنرفعه لما قاعدة من القواعد تتكسر"""
    pass


def can_open(role, page):
    return page in PERMISSIONS.get(role, [])


def require_manager(role):
    """أي عملية للمدير بس بتبدأ بالسطر ده (الحماية هنا مش في الواجهة بس)"""
    if role != "manager":
        raise ValidationError("Managers only")


# ايلاريا
def to_date(text):
    try:
        return datetime.strptime(text.strip(), "%Y-%m-%d").date()
    except (ValueError, AttributeError):
        raise ValidationError("Dates must look like 2026-11-28")


# ايلاريه
def login(username, password):
    """بترجع dict فيه id / name / role لو صح، أو None لو غلط"""
    found = check_user(username.strip(), password)
    if found is None:
        return None
    return dict(id=found[0], name=found[1], role=found[2])

# ايلاريا
def get_stats():
    """عدد العربيات: متاحة / مؤجرة / صيانة"""
    cars = get_all_cars()
    free = sum(1 for c in cars if c[4] == "Free")
    rented = sum(1 for c in cars if c[4] == "Rented")
    service = sum(1 for c in cars if c[4] == "Service")
    return free, rented, service


# ============================================================
#  عمليات الموظف والمدير
# ============================================================
def rent_car(car_id, customer_id, start, due):
    if not car_id or not customer_id:
        raise ValidationError("Choose a car and a customer")
    s, d = to_date(start), to_date(due)
    days = (d - s).days
    if days < 1:
        raise ValidationError("Due date must be after start date")
    if days > MAX_DAYS:
        raise ValidationError("Max 14 days")
    car, cust = get_only_car(car_id), get_only_customer(customer_id)
    if car is None or cust is None:
        raise ValidationError("Car or customer not found")
    if car[4] != "Free":
        raise ValidationError("Car is not available")
    if cust[4] < str(s):
        raise ValidationError("License expired")
    if cust[5] > 0:
        raise ValidationError(cust[1] + " has unpaid fees - blocked")
    charge = days * car[3]
    deposit = round(charge * DEPOSIT_RATE, 2)
    insert_rental(car_id, customer_id, str(s), str(d), deposit)
    set_car_status(car_id, "Rented")
    return dict(car=car[2] + " " + car[1], customer=cust[1], days=days, charge=charge, deposit=deposit)


# ايمان
"""import sqlite3
from datetime import datetime
from database import *
"""


def calc_bill(plate, return_date, damage, damaged=False):
    if not plate:
        raise ValidationError("Choose a car")
    r = open_rental(plate)
    if r is None:
        raise ValidationError("No open rental for this car")
    rental_id, car_id, cust_id, start, due, deposit, rate = r
    try:
        damage = float(damage or 0)
    except ValueError:
        raise ValidationError("Damage must be a number")
    if damage < 0:
        raise ValidationError("Damage can't be negative")
    if damaged and damage <= 0:
        raise ValidationError("Add damage cost first")
    days = (to_date(due) - to_date(start)).days
    late_days = max(0, (to_date(return_date) - to_date(due)).days)
    rental = days * rate
    late_fee = late_days * rate * LATE_RATE
    total = rental + late_fee + damage - deposit
    return dict(rental_id=rental_id, car_id=car_id, cust_id=cust_id, days=days,
                late_days=late_days, rental=rental, late_fee=late_fee,
                damage=damage, deposit=deposit, total=total)


def bill_rows(b):
    return [("Rental (" + str(b["days"]) + " days)", round(b["rental"], 1)),
            ("Late fee 150% (" + str(b["late_days"]) + " days late)", round(b["late_fee"], 1)),
            ("Damage", round(b["damage"], 1)),
            ("Deposit back", -b["deposit"]),
            ("TOTAL DUE", round(b["total"], 1))]


def check_service(car_id, odometer):
    if odometer is None or str(odometer).strip() == "":
        return None, False
    try:
        km = int(float(odometer))
    except ValueError:
        raise ValidationError("Odometer must be a number")
    old_km, service_km = get_car_km(car_id)
    if km < old_km:
        raise ValidationError("Odometer can't be less than " + str(old_km))
    return km, km - service_km >= SERVICE_KM


def process_return(plate, return_date, damage, paid, damaged=False, odometer=None):
    b = calc_bill(plate, return_date, damage, damaged)
    km, needs_service = check_service(b["car_id"], odometer)
    close_rental(b["rental_id"], return_date, b["rental"] + b["late_fee"] + b["damage"])
    if km is not None:
        set_car_km(b["car_id"], km)
    set_car_status(b["car_id"], "Service" if needs_service else "Free")  # R7
    b["needs_service"] = needs_service
    extra = b["late_fee"] + b["damage"]
    if extra > 0 and not paid:
        add_unpaid_fee(b["cust_id"], extra)
    return b



# لما
def add_customer(name, lic, phone, expiry):
    if not name or not lic:
        raise ValidationError("Name and license number are required")
    to_date(expiry)
    try:
        insert_customer(name, lic, phone, expiry)
    except sqlite3.IntegrityError:
        raise ValidationError("License number already exists")
    except ValueError as e:
        raise ValidationError(str(e))

def clear_fees(cust_id):
    if not cust_id:
        raise ValidationError("Choose a customer")
    clear_unpaid_fees(cust_id)

def remove_customer(role, cust_id):
    require_manager(role)
    if not cust_id:
        raise ValidationError("Select a customer from the table")
    try:
        delete_customer(cust_id)
    except sqlite3.IntegrityError:
        raise ValidationError("Customer has rental history - can't delete")



# ايات
#============================================================
#  عمليات المدير بس (role لازم يكون manager)
# ============================================================
def add_car(role, plate, model, rate):
    require_manager(role)
    try:
        insert_car(plate.strip(), model.strip(), float(rate))
    except sqlite3.IntegrityError:
        raise ValidationError("Plate already exists")
    except ValueError as e:
        raise ValidationError(str(e) if "required" in str(e) or "Daily" in str(e)
                              else "Daily rate must be a number")


def change_rate(role, car_id, rate):
    require_manager(role)
    if not car_id:
        raise ValidationError("Select a car from the table")
    try:
        rate = float(rate)
    except ValueError:
        raise ValidationError("Daily rate must be a number")
    if rate <= 0:
        raise ValidationError("Daily rate must be more than 0")
    update_car_rate(car_id, rate)


def change_car_status(role, car_id, status):
    require_manager(role)
    if not car_id:
        raise ValidationError("Select a car from the table")
    car = get_only_car(car_id)
    if car is None:
        raise ValidationError("Car not found")
    if car[4] == "Rented":
        raise ValidationError("Car is rented - process the return first")
    if status not in ("Free", "Service"):
        raise ValidationError("Status must be Free or Service")
    set_car_status(car_id, status)
    if status == "Free" and car[4] == "Service":      # خرجت من الصيانة → العداد الحالي بقى آخر صيانة
        km = get_car_km(car_id)[0]
        set_car_km(car_id, km, km)


def remove_car(role, car_id):
    require_manager(role)
    if not car_id:
        raise ValidationError("Select a car from the table")
    try:
        delete_car(car_id)
    except sqlite3.IntegrityError:
        raise ValidationError("Car has rental history - can't delete")


# لما

# بيتم ربطها في ال data base علشان اعرض البيانات الي بداخل جدول المستخدمين
def list_users(role):
    require_manager(role)
    return get_all_users()

# اضافة مستخدم جديد
def add_user(role, username, password, full_name, new_role):
    require_manager(role)
    if not username.strip() or not password or not full_name.strip():
        raise ValidationError("Username, password and full name are required")
    if not valid_name(full_name):
        raise ValidationError("Full Name is invalid")
    if new_role not in ROLES:
        raise ValidationError("Role must be manager or employee")
    try:
        insert_user(username.strip(), password, full_name.strip(), new_role)
    except sqlite3.IntegrityError:
        raise ValidationError("Username already exists")


# ازالة مستخدم
def remove_user(role, user_id, current_user_id):
    require_manager(role)
    if not user_id:
        raise ValidationError("Select a user from the table")
    if user_id == current_user_id:
        raise ValidationError("You can't delete your own account")
    target = get_only_user(user_id)
    if target is None:
        raise ValidationError("User not found")
    if target[3] == "manager" and sum(1 for u in get_all_users() if u[3] == "manager") <= 1:
        raise ValidationError("Can't delete the last manager")
    delete_user(user_id)
# الحالات الي لا يمكن حذف فيها مستخدم
# انه المستخدم الحالي مش manager
# المستخدم المراد حذفه هو نفسه المستخدم الحالي
# حذف اخر مدير






