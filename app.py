import streamlit as st
import sqlite3
import pandas as pd
import hashlib
from datetime import datetime

# =====================================
# HEALTHYBITE FOOD DELIVERY SYSTEM
# =====================================

st.set_page_config(
    page_title="HealthyBite",
    page_icon="🥗",
    layout="wide"
)

# =====================================
# DATABASE CONNECTION
# =====================================

def get_connection():
    return sqlite3.connect(
        "healthybite.db",
        check_same_thread=False
    )

conn = get_connection()
cursor = conn.cursor()

# =====================================
# CREATE DATABASE TABLES
# =====================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT,
    email TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS foods (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    category TEXT,
    description TEXT,
    price REAL,
    calories INTEGER,
    protein INTEGER,
    image TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    food_name TEXT,
    quantity INTEGER,
    total REAL,
    address TEXT,
    status TEXT,
    order_date TEXT
)
""")

conn.commit()

# =====================================
# DEFAULT FOOD DATA
# =====================================

def add_default_foods():

    cursor.execute("SELECT COUNT(*) FROM foods")
    count = cursor.fetchone()[0]

    if count == 0:

        foods = [

            (
                "Homemade Thali",
                "Gharghuti Jevan",
                "Chapati, Bhaji, Dal and Rice",
                120,
                450,
                12,
                "🍱"
            ),

            (
                "Maharashtrian Pithla Bhakri",
                "Gharghuti Jevan",
                "Traditional homemade food",
                100,
                380,
                10,
                "🍛"
            ),

            (
                "Dal Rice",
                "Gharghuti Jevan",
                "Simple homemade meal",
                80,
                320,
                9,
                "🍚"
            ),

            (
                "Protein Paneer Bowl",
                "Fitness Food",
                "Paneer with vegetables",
                180,
                420,
                25,
                "🥗"
            ),

            (
                "Grilled Chicken Bowl",
                "Fitness Food",
                "Protein-rich chicken meal",
                220,
                500,
                35,
                "🍗"
            ),

            (
                "Oats Breakfast",
                "Fitness Food",
                "Healthy oats breakfast",
                90,
                250,
                12,
                "🥣"
            ),

            (
                "Green Salad",
                "Diet Food",
                "Fresh vegetables salad",
                100,
                150,
                5,
                "🥬"
            ),

            (
                "Sprouts Salad",
                "Diet Food",
                "Healthy sprouts and vegetables",
                80,
                180,
                10,
                "🥗"
            ),

            (
                "Fruit Bowl",
                "Diet Food",
                "Fresh seasonal fruits",
                90,
                200,
                3,
                "🍎"
            ),

            (
                "Roasted Makhana",
                "Healthy Snacks",
                "Light and crunchy snack",
                60,
                120,
                4,
                "🥜"
            ),

            (
                "Vegetable Sandwich",
                "Healthy Snacks",
                "Fresh vegetable sandwich",
                70,
                220,
                7,
                "🥪"
            )

        ]

        cursor.executemany("""
        INSERT INTO foods
        (name, category, description, price,
        calories, protein, image)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """, foods)

        conn.commit()


add_default_foods()

# =====================================
# SESSION STATE
# =====================================

if "cart" not in st.session_state:
    st.session_state.cart = {}

if "username" not in st.session_state:
    st.session_state.username = None

if "page" not in st.session_state:
    st.session_state.page = "Home"

# =====================================
# PASSWORD HASHING
# =====================================

def hash_password(password):

    return hashlib.sha256(
        password.encode()
    ).hexdigest()


# =====================================
# GET FOOD DATA
# =====================================

def get_foods():

    return pd.read_sql_query(
        "SELECT * FROM foods",
        conn
    )


# =====================================
# ADD TO CART
# =====================================

def add_to_cart(food_id):

    food_id = str(food_id)

    if food_id in st.session_state.cart:

        st.session_state.cart[food_id] += 1

    else:

        st.session_state.cart[food_id] = 1


# =====================================
# HOME PAGE
# =====================================

def home_page():

    st.title("🥗 Welcome to HealthyBite")

    st.subheader(
        "Homemade Food • Fitness Food • Diet Food"
    )

    st.write(
        "घरगुती आणि आरोग्यदायी जेवण "
        "आता तुमच्या घरापर्यंत!"
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Food Categories",
            "4"
        )

    with col2:

        st.metric(
            "Healthy Meals",
            "11+"
        )

    with col3:

        st.metric(
            "Delivery",
            "Available"
        )

    st.divider()

    st.subheader("🍽️ Popular Food")

    foods = get_foods()

    for index, food in foods.head(4).iterrows():

        with st.container(border=True):

            st.subheader(
                f"{food['image']} {food['name']}"
            )

            st.write(food["description"])

            st.write(
                f"Price: ₹{food['price']}"
            )

            if st.button(
                "Add to Cart",
                key=f"home_{food['id']}"
            ):

                add_to_cart(food["id"])

                st.success("Added to cart!")


# =====================================
# FOOD MENU PAGE
# =====================================

def food_menu_page():

    st.title("🍱 Food Menu")

    category = st.selectbox(
        "Select Food Category",
        [
            "All",
            "Gharghuti Jevan",
            "Fitness Food",
            "Diet Food",
            "Healthy Snacks"
        ]
    )

    search = st.text_input(
        "🔍 Search Food"
    )

    foods = get_foods()

    if category != "All":

        foods = foods[
            foods["category"] == category
        ]

    if search:

        foods = foods[
            foods["name"].str.contains(
                search,
                case=False,
                na=False
            )
        ]

    if foods.empty:

        st.warning("No food found.")

    for index, food in foods.iterrows():

        with st.container(border=True):

            col1, col2 = st.columns([1, 3])

            with col1:

                st.title(food["image"])

            with col2:

                st.subheader(food["name"])

                st.write(
                    food["description"]
                )

                st.write(
                    f"🔥 Calories: {food['calories']} kcal"
                )

                st.write(
                    f"💪 Protein: {food['protein']} g"
                )

                st.write(
                    f"💰 Price: ₹{food['price']}"
                )

                if st.button(
                    "Add to Cart",
                    key=f"food_{food['id']}"
                ):

                    add_to_cart(food["id"])

                    st.success(
                        "Food added to cart!"
                    )


# =====================================
# CART PAGE
# =====================================

def cart_page():

    st.title("🛒 My Shopping Cart")

    cart = st.session_state.cart

    if not cart:

        st.info("Your cart is empty.")

        return

    foods = get_foods()

    total = 0

    for food_id, quantity in list(cart.items()):

        food = foods[
            foods["id"] == int(food_id)
        ]

        if food.empty:
            continue

        food = food.iloc[0]

        price = float(food["price"])

        item_total = price * quantity

        total += item_total

        with st.container(border=True):

            st.subheader(food["name"])

            st.write(
                f"Price: ₹{price}"
            )

            st.write(
                f"Quantity: {quantity}"
            )

            st.write(
                f"Total: ₹{item_total}"
            )

            col1, col2 = st.columns(2)

            with col1:

                if st.button(
                    "+",
                    key=f"plus_{food_id}"
                ):

                    cart[food_id] += 1

                    st.rerun()

            with col2:

                if st.button(
                    "Remove",
                    key=f"remove_{food_id}"
                ):

                    del cart[food_id]

                    st.rerun()

    st.divider()

    st.subheader(
        f"Grand Total: ₹{total}"
    )

    if st.button("Clear Cart"):

        st.session_state.cart = {}

        st.rerun()


# =====================================
# BMI CALCULATOR
# =====================================

def bmi_page():

    st.title("⚖️ BMI Calculator")

    st.write(
        "Calculate your Body Mass Index"
    )

    height = st.number_input(
        "Height in cm",
        min_value=50.0,
        max_value=250.0,
        value=160.0
    )

    weight = st.number_input(
        "Weight in kg",
        min_value=10.0,
        max_value=300.0,
        value=55.0
    )

    if st.button("Calculate BMI"):

        height_m = height / 100

        bmi = weight / (
            height_m * height_m
        )

        st.success(
            f"Your BMI is {bmi:.2f}"
        )

        if bmi < 18.5:

            st.info(
                "BMI category: Underweight"
            )

        elif bmi < 25:

            st.info(
                "BMI category: Normal range"
            )

        elif bmi < 30:

            st.info(
                "BMI category: Overweight"
            )

        else:

            st.info(
                "BMI category: Obesity range"
            )

        st.caption(
            "BMI is a general screening measure, "
            "not a medical diagnosis."
        )


# =====================================
# LOGIN PAGE
# =====================================

def login_page():

    st.title("🔐 User Login")

    username = st.text_input(
        "Username"
    )

    password = st.text_input(
        "Password",
        type="password"
    )

    if st.button("Login"):

        hashed = hash_password(password)

        cursor.execute("""
        SELECT * FROM users
        WHERE username = ?
        AND password = ?
        """, (username, hashed))

        user = cursor.fetchone()

        if user:

            st.session_state.username = username

            st.success(
                "Login successful!"
            )

            st.rerun()

        else:

            st.error(
                "Invalid username or password"
            )


# =====================================
# REGISTER PAGE
# =====================================

def register_page():

    st.title("📝 Create Account")

    username = st.text_input(
        "Create Username"
    )

    email = st.text_input(
        "Email Address"
    )

    password = st.text_input(
        "Create Password",
        type="password"
    )

    if st.button("Register"):

        if not username or not password:

            st.error(
                "Please fill all required fields"
            )

        else:

            try:

                cursor.execute("""
                INSERT INTO users
                (username, password, email)
                VALUES (?, ?, ?)
                """, (
                    username,
                    hash_password(password),
                    email
                ))

                conn.commit()

                st.success(
                    "Registration successful!"
                )

            except sqlite3.IntegrityError:

                st.error(
                    "Username already exists"
                )


# =====================================
# ORDER PAGE
# =====================================

def order_page():

    st.title("📦 My Orders")

    if not st.session_state.username:

        st.warning(
            "Please login to view orders"
        )

        return

    cursor.execute("""
    SELECT * FROM orders
    WHERE username = ?
    ORDER BY id DESC
    """, (
        st.session_state.username,
    ))

    orders = cursor.fetchall()

    if not orders:

        st.info(
            "No orders found"
        )

    for order in orders:

        with st.container(border=True):

            st.subheader(
                f"Order #{order[0]}"
            )

            st.write(
                f"Food: {order[2]}"
            )

            st.write(
                f"Quantity: {order[3]}"
            )

            st.write(
                f"Total: ₹{order[4]}"
            )

            st.write(
                f"Status: {order[6]}"
            )


# =====================================
# CHECKOUT PAGE
# =====================================

def checkout_page():

    st.title("🚚 Checkout")

    if not st.session_state.username:

        st.warning(
            "Please login before placing order"
        )

        return

    cart = st.session_state.cart

    if not cart:

        st.warning(
            "Your cart is empty"
        )

        return

    address = st.text_area(
        "Delivery Address"
    )

    phone = st.text_input(
        "Mobile Number"
    )

    if st.button("Place Order"):

        if not address or not phone:

            st.error(
                "Please enter address and phone"
            )

            return

        foods = get_foods()

        for food_id, quantity in cart.items():

            food = foods[
                foods["id"] == int(food_id)
            ]

            if food.empty:
                continue

            food = food.iloc[0]

            total = (
                float(food["price"]) * quantity
            )

            cursor.execute("""
            INSERT INTO orders
            (username, food_name, quantity,
            total, address, status, order_date)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                st.session_state.username,
                food["name"],
                quantity,
                total,
                address,
                "Order Placed",
                datetime.now().strftime(
                    "%d-%m-%Y %H:%M"
                )
            ))

        conn.commit()

        st.session_state.cart = {}

        st.success(
            "Your order has been placed!"
        )

        st.balloons()


# =====================================
# MAIN NAVIGATION
# =====================================

st.sidebar.title("🥗 HealthyBite")

page = st.sidebar.radio(
    "Navigation",
    [
        "Home",
        "Food Menu",
        "My Cart",
        "Checkout",
        "BMI Calculator",
        "Login",
        "Register",
        "My Orders"
    ]
)

st.sidebar.write("---")

if st.session_state.username:

    st.sidebar.success(
        f"Welcome {st.session_state.username}"
    )

    if st.sidebar.button("Logout"):

        st.session_state.username = None

        st.rerun()

# =====================================
# PAGE ROUTING
# =====================================

if page == "Home":

    home_page()

elif page == "Food Menu":

    food_menu_page()

elif page == "My Cart":

    cart_page()

elif page == "Checkout":

    checkout_page()

elif page == "BMI Calculator":

    bmi_page()

elif page == "Login":

    login_page()

elif page == "Register":

    register_page()

elif page == "My Orders":

    order_page()

# =====================================
# FOOTER
# =====================================

st.divider()

st.caption(
    "© 2026 HealthyBite | "
    "Online Food Delivery System"
)
