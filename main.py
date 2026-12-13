# ايلاريا
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date, timedelta
from logic import *

import os
# الالوان الي هنستخدمها
NAVY, BLUE, LIGHT = "#000000", "#1C69D4", "#0D0D0F"      # أسود / أزرق للتمييز / خلفية الصفحات
CARD, FG, MUTED = "#17171A", "#F2F2F2", "#9A9AA5"


# انشاء الصفحة الواجهة وتعيين الوان وصفات معينة عند انشاء اي حاجة جديدة بشكل تلقائي
root = tk.Tk()
root.title("Driven by Code - Car Rental Manager")
root.geometry("1000x620")
root.resizable(False, False)
style = ttk.Style()
style.theme_use("clam")
root.configure(bg="#000000")
style.configure("Treeview", background=CARD, fieldbackground=CARD, foreground=FG,
                rowheight=26, borderwidth=0, font=("Segoe UI", 10))
style.configure("Treeview.Heading", background="#26262B", foreground="white",
                relief="flat", font=("Segoe UI", 10, "bold"))
style.map("Treeview", background=[("selected", BLUE)], foreground=[("selected", "white")])
style.map("Treeview.Heading", background=[("active", "#33333A")])
style.configure("TCombobox", fieldbackground=CARD, background="#26262B", foreground=FG,
                arrowcolor="white", bordercolor="#33333A", lightcolor=CARD, darkcolor=CARD)
style.map("TCombobox", fieldbackground=[("readonly", CARD)], foreground=[("readonly", FG)],
          selectbackground=[("readonly", CARD)], selectforeground=[("readonly", FG)])
root.option_add("*Entry.background", CARD)               # كل حقول الإدخال داكنة
root.option_add("*Entry.foreground", FG)
root.option_add("*Entry.insertBackground", "white")
root.option_add("*Entry.relief", "flat")
root.option_add("*TCombobox*Listbox.background", CARD)
root.option_add("*TCombobox*Listbox.foreground", FG)
root.option_add("*TCombobox*Listbox.selectBackground", BLUE)
root.option_add("*TCombobox*Listbox.selectForeground", "white")

current_user = {}  # المستخدم اللي عامل Login: id / name / role
car_map = {}       # اسم العربية في القائمة → id
cust_map = {}      # اسم العميل في القائمة → id



# ايلاريه
# ---------- دوال مساعدة ----------
def make_table(parent, columns, height=10):
    table = ttk.Treeview(parent, columns=columns, show="headings", height=height)
    for c in columns:
        table.heading(c, text=c, anchor="center")          # عنوان العمود في النص
        table.column(c, width=120, anchor="center")        # الكلام في النص
    return table

# هنا عدلت تعديل بسيط علشان اخلي ال id يظهر بشكل مرتب في الجدول حتى بعد الحذف مع الجذر بعدم المساس بقاعدة البيانات
def fill_table(table, rows,auto_number=False):
    table.delete(*table.get_children())          # امسح القديم
    table.real_ids = {}
    for idx, r in enumerate(rows, start=1):
        if auto_number:
            display_row = (idx,) + tuple(r[1:])
            item_id = table.insert("", "end", values=display_row)
            table.real_ids[item_id] = r[0]
        else:
            item_id = table.insert("", "end", values=r)
            table.real_ids[item_id] = r[0]


def selected_id(table):
    """ترجع الـ ID الحقيقي للصف المختار من الداتابيز (أو None)"""
    sel = table.selection()
    if not sel:
        return None
    if hasattr(table, "real_ids") and sel[0] in table.real_ids:
        return int(table.real_ids[sel[0]])
    return int(table.item(sel[0])["values"][0])


def label(parent, text, size=11, bold=False, bg=LIGHT, fg=FG):
    return tk.Label(parent, text=text, bg=bg, fg=fg, font=("Segoe UI", size, "bold" if bold else "normal"))


def button(parent, text, command, color=BLUE):
    return tk.Button(parent, text=text, command=command, bg=color, fg="white",
                     font=("Segoe UI", 11, "bold"), relief="flat", padx=14, pady=6, cursor="hand2")


# ايلاريا
# ============================================================
#   شاشة الـ Login - الرسم بس
# ============================================================
login_frame = tk.Frame(root)
canvas = tk.Canvas(login_frame, width=1000, height=620, highlightthickness=0)
canvas.pack()

HERO_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "hero.png")
try:
    hero_img = tk.PhotoImage(file=HERO_PATH)          # لازم نحتفظ بالمتغير وإلا الصورة تختفي
    canvas.create_image(0, 0, image=hero_img, anchor="nw")
except tk.TclError:
    canvas.configure(bg="#050505")                    # لو الصورة مش موجودة: خلفية سودا

canvas.create_text(40, 55, text="Driven", anchor="w", fill="white", font=("Segoe UI", 34, "bold italic"))
canvas.create_text(40 + 158, 55, text="by Code", anchor="w", fill="#4FB3FF", font=("Segoe UI", 34, "bold italic"))
canvas.create_text(42, 95, text="CAR RENTAL MANAGER", anchor="w", fill="#B5B5BE", font=("Segoe UI", 10))

canvas.create_rectangle(650, 150, 970, 560, fill="#0A0A0C", outline="#2A2A30", width=1)
canvas.create_line(650, 150, 970, 150, fill=BLUE, width=3)
canvas.create_text(810, 195, text="Welcome Back!", fill="white", font=("Segoe UI", 18, "bold"))
canvas.create_text(810, 223, text="Sign in to manage your rentals", fill="#9A9AA5", font=("Segoe UI", 10))

canvas.create_text(675, 265, text="Username", anchor="w", fill="white", font=("Segoe UI", 10))
ent_user = tk.Entry(login_frame, font=("Segoe UI", 13), width=22, bg="#17171A", fg="white",
                    insertbackground="white", relief="flat", highlightthickness=1,
                    highlightbackground="#33333A", highlightcolor=BLUE)
canvas.create_window(810, 292, window=ent_user)

canvas.create_text(675, 335, text="Password", anchor="w", fill="white", font=("Segoe UI", 10))
pass_box = tk.Frame(login_frame, bg="#17171A", highlightthickness=1, highlightbackground="#33333A")
ent_pass = tk.Entry(pass_box, font=("Segoe UI", 13), width=16, show="•", bg="#17171A", fg="white",
                    insertbackground="white", relief="flat", highlightthickness=0)
ent_pass.pack(side="left", padx=(2, 0))


def toggle_password():
    if ent_pass.cget("show") == "•":
        ent_pass.config(show="")
        btn_toggle.config(text="Hide")
    else:
        ent_pass.config(show="•")
        btn_toggle.config(text="Show")


btn_toggle = tk.Button(pass_box, text="Show", command=toggle_password, bg="#26262B", fg="#9A9AA5",
                       activebackground="#33333A", activeforeground="white",
                       font=("Segoe UI", 9, "bold"), relief="flat", width=5, cursor="hand2")
btn_toggle.pack(side="right", padx=2, pady=1)
canvas.create_window(810, 362, window=pass_box)

btn_login = tk.Button(login_frame, text="Login", font=("Segoe UI", 13, "bold"), bg=BLUE, fg="white",
                      activebackground="#3B82F6", activeforeground="white",
                      relief="flat", width=10, cursor="hand2", command=lambda: do_login())
canvas.create_window(810, 430, window=btn_login)
canvas.create_text(810, 590, text="Driven by Code © 2026", fill="#7A7A85", font=("Segoe UI", 9))




# ايلاريه
# ============================================================
#  التطبيق بعد الدخول
# ============================================================
main_frame = tk.Frame(root, bg=LIGHT)

sidebar = tk.Frame(main_frame, bg=NAVY, width=190)
sidebar.pack(side="left", fill="y")
sidebar.pack_propagate(False)

logo = tk.Canvas(sidebar, bg=NAVY, height = 60,width=190,highlightthickness=0, bd=0)
logo.pack(pady = 18)

logo.create_text(6 , 30 ,text="Driven",fill="white", anchor="w", font=("Segoe UI", 15, "bold italic"))
logo.create_text(6 + 165 , 30 , text="by Code", fill="#1C69D4", anchor="e" ,font=("Segoe UI", 15, "bold italic"))

right = tk.Frame(main_frame, bg=LIGHT)
right.pack(side="left", fill="both", expand=True)
top_bar = tk.Frame(right, bg="#111114", height=50)
top_bar.pack(fill="x")
lbl_title = tk.Label(top_bar, text="", bg="#111114", fg="white", font=("Segoe UI", 15, "bold"))
lbl_title.pack(side="left", padx=18, pady=10)
lbl_welcome = tk.Label(top_bar, text="", bg="#111114", fg=MUTED, font=("Segoe UI", 10))
lbl_welcome.pack(side="right", padx=18)

container = tk.Frame(right, bg=LIGHT)
container.pack(fill="both", expand=True)

pages = {}
for key in ["dash", "rent", "ret", "cust", "cars", "rep", "users"]:
    page = tk.Frame(container, bg=LIGHT, padx=20, pady=14)
    page.place(relwidth=1, relheight=1)               # كل الصفحات فوق بعض
    pages[key] = page



# ايلاريا
# ============================================================
#  3) Dashboard + صفحة Rent a Car
# ============================================================
# ---------- Dashboard ----------
p = pages["dash"]
stats_row = tk.Frame(p, bg=LIGHT)
stats_row.pack(fill="x", pady=(0, 12))


def make_stat_card(parent, title, accent):
    card = tk.Frame(parent, bg=CARD, padx=16, pady=10, highlightthickness=1, highlightbackground="#2A2A30")
    card.pack(side="left", expand=True, fill="x", padx=(0, 10))
    tk.Frame(card, bg=accent, height=3).pack(fill="x", pady=(0, 8))
    val = tk.Label(card, text="0", bg=CARD, fg=accent, font=("Segoe UI", 22, "bold"))
    val.pack(anchor="w")
    tk.Label(card, text=title, bg=CARD, fg=MUTED, font=("Segoe UI", 10)).pack(anchor="w")
    return val


lbl_free = make_stat_card(stats_row, "Available", "#4ADE80")     # أخضر
lbl_rented = make_stat_card(stats_row, "Rented", "#FACC15")      # أصفر
lbl_service = make_stat_card(stats_row, "Service", "#F87171")    # أحمر

tbl_fleet = make_table(p, ("Plate", "Model", "Rate/day", "Status"), 12)
tbl_fleet.pack(fill="x")

# ---------- Rent a Car ----------
p = pages["rent"]
label(p, "Select Customer").pack(anchor="w")
cb_cust = ttk.Combobox(p, state="readonly", width=45)
cb_cust.pack(anchor="w", pady=(0, 8))
label(p, "Select Car (free only)").pack(anchor="w")
cb_car = ttk.Combobox(p, state="readonly", width=45)
cb_car.pack(anchor="w", pady=(0, 8))
label(p, "Start date (YYYY-MM-DD)").pack(anchor="w")
ent_start = tk.Entry(p, width=20, font=("Segoe UI", 11))
ent_start.insert(0, str(date.today()))
ent_start.pack(anchor="w", pady=(0, 8))
label(p, "Due date (YYYY-MM-DD)").pack(anchor="w")
ent_due = tk.Entry(p, width=20, font=("Segoe UI", 11))
ent_due.insert(0, str(date.today() + timedelta(days=3)))
ent_due.pack(anchor="w", pady=(0, 12))


def do_estimate():
    car_id = car_map.get(cb_car.get())
    if not car_id:
        messagebox.showerror("Estimate", "Choose a car first")
        return
    try:
        s, d = to_date(ent_start.get()), to_date(ent_due.get())
    except ValidationError as e:
        messagebox.showerror("Estimate", str(e))
        return
    days = (d - s).days
    if days < 1 or days > MAX_DAYS:
        messagebox.showerror("Estimate", "Rental must be between 1 and %d days" % MAX_DAYS)
        return
    car = get_only_car(car_id)
    charge = days * car[3]
    deposit = round(charge * DEPOSIT_RATE, 2)
    lbl_rent.config(
        text="Estimate: %d days | Charge: %.0f | Deposit (30%%): %.1f | Total upfront: %.1f"
        % (days, charge, deposit, charge + deposit),
        fg="#60A5FA",
    )


def do_rent():
    try:
        result = rent_car(car_map.get(cb_car.get()), cust_map.get(cb_cust.get()),
                          ent_start.get(), ent_due.get())
    except ValidationError as e:                      # قاعدة اتكسرت → رسالة
        messagebox.showerror("Cannot rent", str(e))
        return
    lbl_rent.config(
        text="Rental created: %s -> %s\n%d days | charge %.0f | deposit %.1f" %
        (result["car"], result["customer"], result["days"], result["charge"], result["deposit"]),
        fg="#4ADE80",
    )
    refresh_all()


rent_btns = tk.Frame(p, bg=LIGHT)
rent_btns.pack(anchor="w")
button(rent_btns, "Calculate Estimate", do_estimate, "#3A3A42").pack(side="left", padx=(0, 8))
button(rent_btns, "Confirm Rental", do_rent).pack(side="left")
lbl_rent = label(p, "", 11, True, fg="#4ADE80")
lbl_rent.pack(anchor="w", pady=12)

# (تحديث الكروت جوه refresh_all - سطر 336):
#     lbl_free.config(text=str(free))
#     lbl_rented.config(text=str(rented))
#     lbl_service.config(text=str(service))


# ايمان
p = pages["ret"]
tk.Label(p, text="Plate number (rented cars)").pack(anchor='w')
cb_plate = ttk.Combobox(p, state="readonly", width=25)
cb_plate.pack(anchor='w', pady=(0, 8))
Retun_date = tk.Label(p, text="Date (YYYY-MM-DD)").pack(anchor='w')
Entry_date = tk.Entry(p, width=20, font=("Segoe UI", 11))
Entry_date.insert(0, str(date.today()))
Entry_date.pack(anchor='w', pady=(0, 8))
Damage_cost = tk.Label(p, text="Damage cost").pack(anchor='w')
Entry_damage = tk.Entry(p, width=20, font=("Segoe UI", 11))
Entry_damage.insert(0, "0")
Entry_damage.pack(anchor='w', pady=(0, 8))
tk.Label(p, text="Odometer km (optional)").pack(anchor='w')
Entry_odometer = tk.Entry(p, width=20, font=("Segoe UI", 11))
Entry_odometer.pack(anchor='w', pady=(0, 8))
var_damage = tk.BooleanVar(value=False)
tk.Checkbutton(p, text="Damage report (car came back damaged)", variable=var_damage, bg=LIGHT, fg=FG,
               activebackground=LIGHT, activeforeground=FG, selectcolor=CARD).pack(anchor="w")
var_paid = tk.BooleanVar(value=True)
tk.Checkbutton(p, text="Customer paid the extra fees now", variable=var_paid, bg=LIGHT, fg=FG,
               activebackground=LIGHT, activeforeground=FG, selectcolor=CARD).pack(anchor="w")
tbl_bill = make_table(p, ("Item", "Amount"), 6)
tbl_bill.column("Item", width=260)


def do_bill():
    try:
        b = calc_bill(cb_plate.get(), Entry_date.get(), Entry_damage.get(), var_damage.get())
    except ValidationError as e:
        tk.messagebox.showerror("Return", str(e))
        return
    fill_table(tbl_bill, bill_rows(b))


def do_return():
    try:
        b = process_return(cb_plate.get(), Entry_date.get(), Entry_damage.get(), var_paid.get(),
                           var_damage.get(), Entry_odometer.get())
    except ValidationError as e:
        tk.messagebox.showerror("Return", str(e))
        return
    fill_table(tbl_bill, bill_rows(b))
    tk.messagebox.showinfo("Return", "Car returned. Total due: %.1f" % b["total"])
    if b["needs_service"]:
        tk.messagebox.showwarning("Maintenance", "Car needs service")
    refresh_all()


row = tk.Frame(p, bg=LIGHT)
row.pack(anchor="w", pady=10)
tk.Button(row, text="Show bill", command=do_bill, bg="#3A3A42").pack(side="left", padx=(0, 8))
tk.Button(row, text="Process Return", command=do_return, bg="#0078D7").pack(side="left")
tbl_bill.pack(anchor="w")



# لما
# جدول الزبائن في الصفحة من فوق
p = pages["cust"]
cust_columns = ("ID","Name", "License", "Phone", "Expiry", "Unpaid")
cust_tbl = make_table(p,cust_columns,7)
cust_tbl.column("ID", width=40)
cust_tbl.pack(fill="x")

# الشاشة الي بتظهر دائما وبيتم من خلالها اضافة زبون جديد
entries = {}
form = tk.Frame(p, bg=LIGHT)
form.pack(anchor="w", pady=10)
for i, name in enumerate(["Name", "License no.", "Phone", "Expiry (YYYY-MM-DD)"]):
    label(form, name, 9).grid(row=0, column=i, sticky="w", padx=4)
    e = tk.Entry(form, width=20)
    e.grid(row=1, column=i, padx=4)
    entries[name] = e

# اضافة زبون
def do_register():
    try:
        add_customer(entries["Name"].get(), entries["License no."].get(),
                     entries["Phone"].get(), entries["Expiry (YYYY-MM-DD)"].get())
    except ValidationError as e:
        messagebox.showerror("Customer", str(e))
        return
    for e in entries.values():
        e.delete(0, "end")
    messagebox.showinfo("Customer", "Customer registered")
    refresh_all()

# حذف الضريبة عن زبون من خلال اظهار combobox
def do_clear():
    try:
        clear_fees(cust_map.get(cb_unpaid.get()))
    except ValidationError as e:
        messagebox.showerror("Customer", str(e))
        return
    messagebox.showinfo("Customer", "Fees cleared")
    refresh_all()

# حذف زبون من خلال اختياره
def do_delete_customer():
    try:
        remove_customer(current_user["role"], selected_id(cust_tbl))
    except ValidationError as e:
        messagebox.showerror("Customer", str(e))
        return
    refresh_all()

# الجزء الي تحت من الشاشة فيها زرار الحذف والاضافة و حذف الضريبة عن زبون موجود
row_cust = tk.Frame(p, bg=LIGHT)
row_cust.pack(anchor="w")
button(row_cust, "Register customer", do_register).pack(side="left", padx=(0, 8))
btn_del_cust = button(row_cust, "Delete selected", do_delete_customer, "#B3261E")
label(p, "Customer with unpaid fees").pack(anchor="w", pady=(14, 0))
cb_unpaid = ttk.Combobox(p, state="readonly", width=40)
cb_unpaid.pack(anchor="w", pady=4)
button(p, "Mark fees as paid", do_clear, "#3A3A42").pack(anchor="w")




# ايات
# ---------- Reports ----------
p = pages["rep"]                                #بتمسك اطار خاص بالتقارير p من القاموس فوق
lbl_total = label(p, "", 16, True)
lbl_total.pack(anchor="w", pady=(0, 10))             #عرضه شمال بمسافه تحته
tbl_rep = make_table(p, ("Plate", "Model", "Rentals", "Revenue"), 6)        #عمل جدول التقارير
tbl_rep.pack(fill="x")              #عرض الجدول بعرض الشاشه
label(p, "All rentals", 12, True).pack(anchor="w", pady=(10, 4))           #عنوان فرعي للجدول
tbl_rentals = make_table(p, ("ID", "Plate", "Customer", "Start", "Due", "Returned", "Fee"), 6)           #جدول الايجارات
tbl_rentals.column("ID", width=40)           #تصغير عرض عمود
tbl_rentals.pack(fill="x")

# ---------- Cars (المدير بس) ----------
p = pages["cars"]                #اطار تاني للسيارات
tbl_cars = make_table(p, ("ID", "Plate", "Model", "Rate/day", "Status"), 9)
tbl_cars.column("ID", width=40)
tbl_cars.pack(fill="x")
form_car = tk.Frame(p, bg=LIGHT)          #frame احط عليه خانات الادخال
form_car.pack(anchor="w", pady=8)
car_entries = {}                       #قاموس فاضي نخزن فيه بيانات الادخال
for i, name in enumerate(["Plate", "Model", "Rate/day"]):
    label(form_car, name, 9).grid(row=0, column=i, sticky="w", padx=4)
    e = tk.Entry(form_car, width=18)
    e.grid(row=1, column=i, padx=4)
    car_entries[name] = e


def do_add_car():                          #بنادي اللوجيك و ابعتله...............
    try:
        add_car(current_user["role"], car_entries["Plate"].get(), car_entries["Model"].get(),
                car_entries["Rate/day"].get())
    except ValidationError as e:                     #لو حصل خطأ بنبعت رسالة
        messagebox.showerror("Cars", str(e))
        return                                       #لو نحج بنلف علي كل الخانات نضيفها
    for e in car_entries.values():
        e.delete(0, "end")
    refresh_all()


def do_new_rate():
    try:
        change_rate(current_user["role"], selected_id(tbl_cars), ent_new_rate.get())
    except ValidationError as e:
        messagebox.showerror("Cars", str(e))
        return
    ent_new_rate.delete(0, "end")
    refresh_all()


def do_car_status(status):
    try:
        change_car_status(current_user["role"], selected_id(tbl_cars), status)
    except ValidationError as e:
        messagebox.showerror("Cars", str(e))
        return
    refresh_all()


def do_delete_car():
    try:
        remove_car(current_user["role"], selected_id(tbl_cars))
    except ValidationError as e:                            #لو العربية ليها تاريخ ايجارات اللوجيك بيرفض الحذف
        messagebox.showerror("Cars", str(e))
        return
    refresh_all()


button(p, "Add car", do_add_car).pack(anchor="w")
row_c2 = tk.Frame(p, bg=LIGHT)
row_c2.pack(anchor="w", pady=10)
label(row_c2, "New rate for selected car:", 10).pack(side="left", padx=(0, 6))
ent_new_rate = tk.Entry(row_c2, width=8)
ent_new_rate.pack(side="left", padx=(0, 8))
button(row_c2, "Update rate", do_new_rate, "#3A3A42").pack(side="left", padx=(0, 8))
button(row_c2, "Set Free", lambda: do_car_status("Free"), "#3A3A42").pack(side="left", padx=(0, 8))      #lambda علشان الزرار مش بياخد براميتر
button(row_c2, "Set Service", lambda: do_car_status("Service"), "#3A3A42").pack(side="left", padx=(0, 8))
button(row_c2, "Delete", do_delete_car, "#B3261E").pack(side="left")




# لما
p = pages["users"]

# انشاء جدول المستخدمين
users_tbl = make_table(p,("ID", "Username", "Full name", "Role"),8)
users_tbl.column("ID",width=40)
users_tbl.pack(fill="x")

# انشاء الجزء اسفل الجدول
form_user = tk.Frame(p,bg=LIGHT)
form_user.pack(anchor="w",pady=8)
user_entries = {}
for i,name in enumerate(["Username", "Password", "Full name"]):
    label(form_user, name,9).grid(row = 0,column = i, sticky="w", padx=4)
    e = tk.Entry(form_user, width=18 ,show = "•" if name == "Password" else "")
    e.grid(row = 1,column = i,padx=4)
    user_entries[name] = e

label(form_user, "Role", 9).grid(row=0, column=3, sticky="w", padx=4)
cb_role = ttk.Combobox(form_user,state = "readonly",width=12,values=["manager","employee"])
cb_role.set("employee")
cb_role.grid(row=1, column=3, padx=4)

# اضافة مستخدم جديد
def do_add_user():
    try:
        add_user(current_user["role"],user_entries["Username"].get(), user_entries["Password"].get()
                 ,user_entries["Full name"].get(),cb_role.get())
    except ValidationError as e:
        messagebox.showerror("Users", str(e))
        return
    for e in user_entries.values():
        e.delete(0,"end")
    refresh_all()


# حذف مستخدم
def do_delete_user():
    try:
        remove_user(current_user["role"],selected_id(users_tbl),current_user["id"])
    except ValidationError as e:
        messagebox.showerror("Users", str(e))
        return
    refresh_all()


# اظهر ازرار الاضافة والحذف
row_u = tk.Frame(p, bg=LIGHT)
row_u.pack(anchor="w", pady=4)
button(row_u, "Add user", do_add_user).pack(side="left", padx=(0, 8))
button(row_u, "Delete selected", do_delete_user, "#B3261E").pack(side="left")


# ايات
# ============================================================
#  تحديث الشاشات + التنقل
# ============================================================
def refresh_all():
    free, rented, service = get_stats()

    lbl_free.config(text=str(free))
    lbl_rented.config(text=str(rented))
    lbl_service.config(text=str(service))

    cars = get_all_cars()
    status_icon = {"Free": "🟢 Free", "Rented": "🟡 Rented", "Service": "🔴 Service"}            #تحديث الجدول بالايقونات
    fill_table(tbl_fleet, [(c[1], c[2], c[3], status_icon.get(c[4], c[4])) for c in cars])
    fill_table(tbl_cars, cars, auto_number=True)

    car_map.clear()
    for c in cars:
        if c[4] == "Free":
            car_map["%s %s (%.0f/day)" % (c[2], c[1], c[3])] = c[0]
    cb_car["values"] = list(car_map.keys())
    cb_car.set("")
    cb_plate["values"] = [c[1] for c in cars if c[4] == "Rented"]
    cb_plate.set("")

    customers = get_all_customers()
    cust_map.clear()
    for c in customers:
        cust_map["%s (%s)" % (c[1], c[2])] = c[0]
    cb_cust["values"] = list(cust_map.keys())
    cb_unpaid["values"] = list(cust_map.keys())
    cb_cust.set("")
    cb_unpaid.set("")
    fill_table(cust_tbl, customers, auto_number=True)

# ضفنا هنا بس خاصية الترقيم التلقائي علشان لما الارقام تتعرض مهما حذفنا بالترتيب الصحيح
    if current_user.get("role") == "manager":            # تقارير ومستخدمين للمدير بس
        rows = get_revenue_report()
        lbl_total.config(text="Total revenue: %.0f" % sum(r[3] for r in rows))
        fill_table(tbl_rep, rows)
        fill_table(tbl_rentals, [tuple("" if v is None else v for v in r) for r in get_all_rentals()], auto_number=True)
        fill_table(users_tbl, list_users("manager"), auto_number=True)


#Dictionary   Key بستخدمه: Value بيظهر
TITLES = {"dash": "Dashboard", "rent": "Rent a Car", "ret": "Return Desk",
          "cust": "Customers", "cars": "Manage Cars", "rep": "Reports",
          "users": "Manage Users"}


# ايلاريه
# ============================================================
#  Login / Logout
# ============================================================

def show_page(key):
    if not can_open(current_user.get("role"), key):      # الصلاحية بتتفحص هنا كمان
        messagebox.showerror("Access denied", "You don't have permission to open this page")
        return
    pages[key].tkraise()                 # ظهّر الصفحة دي فوق الباقي
    lbl_title.config(text=TITLES[key])
    refresh_all()


nav = tk.Frame(sidebar, bg=NAVY)
nav.pack(fill="x")


def build_nav(role):
    """بنعرض في القائمة الصفحات المسموحة للدور ده بس"""
    for w in nav.winfo_children():
        w.destroy()
    for key in PERMISSIONS[role]:
        # key=key: عشان كل زرار يفتكر الصفحة بتاعته
        tk.Button(nav, text=TITLES[key], command=lambda key=key: show_page(key), bg=NAVY, fg="white",
                  activebackground=BLUE, activeforeground="white", relief="flat", anchor="w",
                  font=("Segoe UI", 11), padx=16, pady=6, cursor="hand2").pack(fill="x", padx=6, pady=1)
    if role == "manager":
        btn_del_cust.pack(side="left")
    else:
        btn_del_cust.pack_forget()


# ============================================================
#  Login / Logout
# ============================================================
def do_login():
    user = login(ent_user.get(), ent_pass.get())
    if user is None:
        messagebox.showerror("Login", "Wrong username or password")
        return
    current_user.clear()
    current_user.update(user)
    build_nav(user["role"])
    lbl_welcome.config(text="Welcome, %s  (%s)" % (user["name"], user["role"].capitalize()))
    login_frame.pack_forget()
    main_frame.pack(fill="both", expand=True)
    show_page("dash")


def do_logout():
    current_user.clear()
    main_frame.pack_forget()
    ent_pass.delete(0, "end")
    login_frame.pack()


tk.Button(sidebar, text="Logout", command=do_logout, bg="#B3261E", fg="white", relief="flat",
          font=("Segoe UI", 11, "bold"), pady=8, cursor="hand2").pack(side="bottom", fill="x", padx=10, pady=14)


# ============================================================
#  MAIN  -  نقطة بداية البرنامج (من هنا بيبدأ التشغيل)
# ============================================================
def main():
    create_tables()                                      # 1) انشئ الداتابيز والجداول لو مش موجودة
    ent_pass.bind("<Return>", lambda event: do_login())  # 2) Enter يعمل Login
    login_frame.pack()                                   # 3) ابدأ بصفحة الـ Login
    root.mainloop()                                      # 4) خلّي النافذة شغالة


if __name__ == "__main__":      # يعني: لو الملف ده هو اللي اتشغّل مباشرة
    main()
