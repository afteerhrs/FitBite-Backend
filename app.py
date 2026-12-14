from flask import request
import os
import mysql.connector
from flask import Flask, jsonify

app = Flask(__name__)

def get_db_connection():
    return mysql.connector.connect(
        host=os.environ.get("DB_HOST"),
        port=int(os.environ.get("DB_PORT", 3306)),
        user=os.environ.get("DB_USER"),
        password=os.environ.get("DB_PASSWORD"),
        database=os.environ.get("DB_NAME"),
        ssl_disabled=False
    )


def initialize_database():
    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS customers (
        customer_id INT AUTO_INCREMENT PRIMARY KEY,
        full_name VARCHAR(100) NOT NULL,
        email VARCHAR(100) UNIQUE,
        phone VARCHAR(20),
        address TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS meals (
        meal_id INT AUTO_INCREMENT PRIMARY KEY,
        meal_name VARCHAR(100) NOT NULL,
        description TEXT,
        category VARCHAR(50),
        price DECIMAL(10,2),
        calories INT,
        protein DECIMAL(6,2),
        fat DECIMAL(6,2),
        carbs DECIMAL(6,2),
        image TEXT,
        tags TEXT,
        is_available BOOLEAN DEFAULT TRUE
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS meal_plans (
        plan_id INT AUTO_INCREMENT PRIMARY KEY,
        plan_name VARCHAR(100),
        duration_days INT,
        price DECIMAL(10,2),
        description TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS orders (
        order_id INT AUTO_INCREMENT PRIMARY KEY,
        customer_id INT,
        order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        delivery_address TEXT,
        delivery_date DATE,
        payment_method VARCHAR(30),
        total_amount DECIMAL(10,2),
        order_status VARCHAR(30) DEFAULT 'Pending',
        FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS order_items (
        order_item_id INT AUTO_INCREMENT PRIMARY KEY,
        order_id INT,
        meal_id INT,
        quantity INT,
        unit_price DECIMAL(10,2),
        FOREIGN KEY (order_id) REFERENCES orders(order_id),
        FOREIGN KEY (meal_id) REFERENCES meals(meal_id)
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS subscriptions (
        subscription_id INT AUTO_INCREMENT PRIMARY KEY,
        customer_id INT,
        plan_id INT,
        start_date DATE,
        end_date DATE,
        subscription_status VARCHAR(30),
        FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
        FOREIGN KEY (plan_id) REFERENCES meal_plans(plan_id)
    )
    """)

    # Add missing columns to existing tables
    additions = {
        "meals": {
            "fat": "DECIMAL(6,2)",
            "carbs": "DECIMAL(6,2)",
            "image": "TEXT",
            "tags": "TEXT"
        },
        "orders": {
            "delivery_date": "DATE",
            "payment_method": "VARCHAR(30)"
        }
    }

    for table, columns in additions.items():
        cursor.execute(f"SHOW COLUMNS FROM {table}")
        existing = [column[0] for column in cursor.fetchall()]

        for column, definition in columns.items():
            if column not in existing:
                cursor.execute(
                    f"ALTER TABLE {table} ADD COLUMN {column} {definition}"
                )

    connection.commit()
    cursor.close()
    connection.close()

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS customers (
        customer_id INT AUTO_INCREMENT PRIMARY KEY,
        full_name VARCHAR(100) NOT NULL,
        email VARCHAR(100) UNIQUE,
        phone VARCHAR(20),
        address TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS meals (
        meal_id INT AUTO_INCREMENT PRIMARY KEY,
        meal_name VARCHAR(100) NOT NULL,
        description TEXT,
        category VARCHAR(50),
        price DECIMAL(10,2),
        calories INT,
        protein DECIMAL(6,2),
        is_available BOOLEAN DEFAULT TRUE
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS meal_plans (
        plan_id INT AUTO_INCREMENT PRIMARY KEY,
        plan_name VARCHAR(100),
        duration_days INT,
        price DECIMAL(10,2),
        description TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS orders (
        order_id INT AUTO_INCREMENT PRIMARY KEY,
        customer_id INT,
        order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        delivery_address TEXT,
        total_amount DECIMAL(10,2),
        order_status VARCHAR(30) DEFAULT 'Pending',
        FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS order_items (
        order_item_id INT AUTO_INCREMENT PRIMARY KEY,
        order_id INT,
        meal_id INT,
        quantity INT,
        unit_price DECIMAL(10,2),
        FOREIGN KEY (order_id) REFERENCES orders(order_id),
        FOREIGN KEY (meal_id) REFERENCES meals(meal_id)
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS subscriptions (
        subscription_id INT AUTO_INCREMENT PRIMARY KEY,
        customer_id INT,
        plan_id INT,
        start_date DATE,
        end_date DATE,
        subscription_status VARCHAR(30),
        FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
        FOREIGN KEY (plan_id) REFERENCES meal_plans(plan_id)
    )
    """)

    connection.commit()
    cursor.close()
    connection.close()

@app.route("/")
def home():
    return jsonify({
        "message": "Welcome to FitBite Backend!",
        "status": "Running"
    })

@app.route("/test-db")
def test_db():
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute("SHOW TABLES")
        tables = [table[0] for table in cursor.fetchall()]
        cursor.close()
        connection.close()
        return jsonify({"connected": True, "tables": tables})
    except Exception as error:
        return jsonify({"connected": False, "error": str(error)}), 500
@app.route("/api/meals")
def get_meals():
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT * FROM meals
            WHERE is_available = TRUE
        """)

        meals = cursor.fetchall()

        cursor.close()
        connection.close()

        return jsonify(meals)

    except Exception as error:
        return jsonify({"error": str(error)}), 500
@app.route("/api/customers", methods=["POST"])
def add_customer():
    try:
        data = request.get_json()

        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO customers (full_name, email, phone, address)
            VALUES (%s, %s, %s, %s)
        """, (
            data["full_name"],
            data["email"],
            data.get("phone"),
            data.get("address")
        ))

        connection.commit()
        customer_id = cursor.lastrowid

        cursor.close()
        connection.close()

        return jsonify({
            "success": True,
            "customer_id": customer_id
        }), 201

    except Exception as error:
        return jsonify({"error": str(error)}), 500

@app.route("/api/orders", methods=["POST"])
def add_order():
    try:
        data = request.get_json()

        connection = get_db_connection()
        cursor = connection.cursor()

        total = 0
        items = data["items"]

        for item in items:
            cursor.execute(
                "SELECT price FROM meals WHERE meal_id = %s",
                (item["meal_id"],)
            )
            meal = cursor.fetchone()

            if not meal:
                raise Exception("Meal not found")

            total += float(meal[0]) * int(item["quantity"])

        cursor.execute("""
            INSERT INTO orders
            (customer_id, delivery_address, total_amount)
            VALUES (%s, %s, %s)
        """, (
            data["customer_id"],
            data["delivery_address"],
            total
        ))

        order_id = cursor.lastrowid

        for item in items:
            cursor.execute(
                "SELECT price FROM meals WHERE meal_id = %s",
                (item["meal_id"],)
            )
            price = cursor.fetchone()[0]

            cursor.execute("""
                INSERT INTO order_items
                (order_id, meal_id, quantity, unit_price)
                VALUES (%s, %s, %s, %s)
            """, (
                order_id,
                item["meal_id"],
                item["quantity"],
                price
            ))

        connection.commit()
        cursor.close()
        connection.close()

        return jsonify({
            "success": True,
            "order_id": order_id,
            "total": total
        }), 201

    except Exception as error:
        connection.rollback()
        cursor.close()
        connection.close()
        return jsonify({"error": str(error)}), 500

@app.route("/setup-db")
def setup_db():
    try:
        initialize_database()
        return jsonify({"success": True, "message": "Six tables created."})
    except Exception as error:
        return jsonify({"success": False, "error": str(error)}), 500

@app.route("/seed-meals")
def seed_meals():
    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT COUNT(*) FROM meals")
    count = cursor.fetchone()[0]

    if count == 0:
        meals = [
            ("Chicken Bowl", "Grilled chicken with rice and vegetables", "Lunch", 45000, 520, 35, True),
            ("Salmon Salad", "Fresh salmon with mixed greens", "Healthy", 65000, 410, 30, True),
            ("Protein Wrap", "Chicken wrap with fresh vegetables", "Lunch", 38000, 390, 28, True),
            ("Fruit Smoothie", "Banana and berry smoothie", "Drinks", 25000, 220, 8, True),
            ("Avocado Toast", "Wholegrain toast with avocado", "Breakfast", 32000, 310, 12, True)
        ]

        cursor.executemany("""
            INSERT INTO meals
            (meal_name, description, category, price, calories, protein, is_available)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, meals)

        connection.commit()

    cursor.close()
    connection.close()

    return jsonify({"success": True, "message": "Sample meals added."})
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
