import json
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

@app.route("/seed-meals")
def seed_meals():
    connection = get_db_connection()
    cursor = connection.cursor()

    meals = [
        ("Chicken Bowl", "Chicken breast, brown rice, broccoli", "Meat", 65000, 520, 42, 14, 48, "https://www.familyfoodonthetable.com/wp-content/uploads/2019/01/Honey-garlic-chicken-rice-bowls-broccoli-4.jpg", ["High Protein"]),
        ("Salmon Salad", "Salmon, avocado, lettuce", "Seafood", 89000, 430, 38, 18, 22, "https://freshapron.com/wp-content/uploads/2022/06/Mango-Salmon-Salad-10.jpg", ["Diabetic"]),
        ("Protein Pancakes", "Oats, eggs, banana", "Breakfast", 55000, 390, 28, 10, 42, "https://pub-98a1285b876b4fe4a25eee057c4b232b.r2.dev/2018/01/banana-caramel-protein-pancake-recipe.jpg", ["High Protein"]),
        ("Greek Salad", "Feta, cucumber, tomatoes", "Salad", 45000, 290, 11, 16, 18, "https://www.primalkitchen.com/cdn/shop/articles/20240905221054-pk-greek-salad-0214-min.jpg?v=1725643684", ["Vegetarian"]),
        ("Lentil Soup", "Lentils, carrots, onions", "Soup", 42000, 280, 18, 5, 36, "https://www.eatingwell.com/thmb/Z0BEeziNOHha8XZVXMdIHdi1Y8Q=/1500x0/filters:no_upscale():max_bytes(150000)/7873236-vegan-lentil-soup-beauty-square-8ef4353751bf43718bc31c8b75ac1f37.jpg", ["Lactose Free"]),
        ("Turkey Steak", "Turkey steak, quinoa", "Meat", 76000, 520, 48, 12, 34, "https://www.healthyfood.com/wp-content/uploads/2016/09/Roasted-turkey-with-quinoa-and-celery-stuffing-1024x661.jpg", ["High Protein"]),
        ("Avocado Toast", "Bread, avocado, egg", "Breakfast", 39000, 350, 12, 15, 38, "https://cdn11.bigcommerce.com/s-lzvmcnu8ly/images/stencil/900x700/image-manager/avocado-eggs-toast.jpg?t=1718786933", ["Vegetarian"]),
        ("Fit Pasta", "Pasta, chicken, parmesan", "Meat", 68000, 480, 34, 11, 52, "https://preventionrd.com/wp-content/uploads/2023/10/One-Pot-Garlic-Parmesan-Chicken-Pasta-FI.jpg", ["High Protein"]),
        ("Tom Yum Soup", "Shrimp, mushrooms", "Soup", 85000, 340, 26, 14, 18, "https://zarskitchen.com/wp-content/uploads/2021/02/screenshot-2021-02-21-at-23.39.40.png", ["Seafood"]),
        ("Shrimp Rice", "Shrimp, rice, vegetables", "Seafood", 78000, 470, 36, 9, 44, "https://peasandcrayons.com/wp-content/uploads/2023/05/spicy-shrimp-rice-bowls-recipe-6.jpg", ["High Protein"]),
        ("Berry Oatmeal", "Oats, berries, banana", "Breakfast", 37000, 310, 10, 8, 45, "https://www.daisybeet.com/wp-content/uploads/2021/05/Berry-Banana-Stovetop-Oatmeal-8982.jpg", ["Vegetarian"]),
        ("Caesar Salad", "Chicken, lettuce, parmesan", "Salad", 62000, 470, 30, 22, 26, "https://www.budgetbytes.com/wp-content/uploads/2024/03/Caesar-Salad-Plated.jpg", ["High Protein"]),
        ("Beef Rice", "Beef, rice, vegetables", "Meat", 72000, 610, 45, 17, 58, "https://media.hellofresh.com/q_100,w_3840,f_auto,c_limit,fl_lossy/recipes/image/korean-beef-rice-bowl-d039a44c.jpg", ["High Protein"]),
        ("Mushroom Soup", "Mushrooms, cream", "Soup", 43000, 260, 9, 12, 22, "https://www.recipetineats.com/tachyon/2021/04/Mushroom-Soup-in-bowl-SQ.jpg", ["Vegetarian"]),
        ("Tuna Salad", "Tuna, lettuce, cucumber", "Salad", 57000, 350, 32, 12, 16, "https://www.servedfromscratch.com/wp-content/uploads/2022/03/Dill-Tuna-Salad-Cucumber-Boats-3.png", ["Diabetic"]),
        ("Egg Sandwich", "Eggs, cheese, bread", "Breakfast", 35000, 320, 15, 11, 30, "https://www.simplyrecipes.com/thmb/5KEzbHplXxqFntM-jqrI0QdExR4=/1500x0/filters:no_upscale():max_bytes(150000,000000)/Simply-Recipes-Easy-Egg-Salad-Sandwich-LEAD-22-8ecbb89abda34a84b649ff4c44bab525.JPG", ["Vegetarian"]),
        ("Chicken Soup", "Chicken, noodles, carrots", "Soup", 45000, 300, 24, 7, 28, "https://stateofdinner.com/wp-content/uploads/2022/01/spicy-chicken-soup-featured-1-500x500.jpg", ["High Protein"]),
        ("Falafel Bowl", "Falafel, hummus", "Vegetarian", 53000, 410, 17, 14, 46, "https://marleyspoon.com/media/recipes/181656/main_photos/large/premium_fast_kit_mediterranean_hummus_bowls-760a93d6210c123c5dd2254f5d7be73d.jpeg", ["Lactose Free"]),
        ("Tofu Rice", "Tofu, rice, broccoli", "Vegetarian", 49000, 390, 19, 10, 42, "https://www.forkintheroad.co/wp-content/uploads/2023/05/crispy-tofu-broccoli-rice-bowl-106.jpg", ["Diabetic"]),
        ("Steak Plate", "Beef steak, potatoes", "Meat", 98000, 650, 52, 28, 36, "https://www.southernliving.com/thmb/L4bpssyqv9G9KiJO0DsSUJ2OpaI=/1500x0/filters:no_upscale():max_bytes(150000,000000)/27940_SupT_Dinfortwo_624-1-4e5f07a499da4b64b6efb0beed7add01.jpg", ["High Protein"]),
        ("Fruit Bowl", "Banana, kiwi, berries", "Breakfast", 38000, 290, 8, 6, 40, "https://foodal.com/wp-content/uploads/2019/05/Bring-This-Summer-Fruit-Salad-to-Your-Next-Picnic.jpg", ["Vegetarian"]),
        ("Pumpkin Soup", "Pumpkin, coconut milk", "Soup", 41000, 240, 6, 9, 28, "https://img.delicious.com.au/LIBwreVE/del/2018/06/no-chop-pumpkin-soup-81782-2.jpg", ["Vegetarian"]),
        ("Chicken Wrap", "Chicken, tortilla", "Meat", 58000, 460, 33, 14, 38, "https://www.eatingwell.com/thmb/9PszKA-zQYe7fZLJi5WyYGkGCqM=/1500x0/filters:no_upscale():max_bytes(150000,000000)/GW-ChickenSpinachFetaWraps-3x2-Beauty-0316-2cedbabd06e24a399d7339dde0952f57.jpg", ["High Protein"]),
        ("Salmon Bowl", "Salmon, rice, avocado", "Seafood", 92000, 560, 41, 18, 44, "https://assets.bonappetit.com/photos/651196bd187c095996ca5ef1/1:1/w_2560%2Cc_limit/20230915-WEB-SEO-0905.jpg", ["High Protein"]),
        ("Veggie Pasta", "Pasta, zucchini", "Vegetarian", 52000, 430, 14, 9, 58, "https://playswellwithbutter.com/wp-content/uploads/2023/07/Lemon-Zucchini-Pasta-9-595x397.jpg", ["Lactose Free"]),
        ("Omelette", "Eggs, spinach, cheese", "Breakfast", 39000, 340, 22, 18, 10, "https://images.food52.com/wYGaz7jqhPT4SbenS3dsbSwe2JA=/dbe64feb-de85-42c4-96fc-3780690247e0--2020-0827_cream-cheese-omelet-everything-seasoning_3x2_ty-mecham_1-.jpg?w=3840&q=75", ["High Protein"]),
        ("Seafood Soup", "Shrimp, squid", "Soup", 87000, 360, 34, 11, 18, "https://static.vecteezy.com/system/resources/previews/071/541/042/large_2x/steaming-hot-bowl-of-spicy-thai-tom-yum-seafood-soup-garnished-with-fresh-lime-and-lemongrass-free-photo.jpg", ["Seafood"]),
        ("Quinoa Salad", "Quinoa, avocado", "Salad", 56000, 370, 13, 12, 42, "https://www.simplyquinoa.com/wp-content/uploads/2021/02/Cucumber-Avocado-Quinoa-Salad-25-500x500.jpg", ["Diabetic"]),
        ("Chicken Curry", "Chicken curry, rice", "Meat", 74000, 590, 39, 16, 54, "https://images.immediate.co.uk/production/volatile/sites/30/2020/08/easy-chicken-curry-aa22a0b.jpg", ["Lactose Free"]),
        ("Poke Bowl", "Tuna, rice, avocado", "Seafood", 96000, 520, 37, 15, 48, "https://californiaavocado.com/wp-content/uploads/2020/07/California-Avocado-Ahi-Poke-Bowl.jpeg", ["Diabetic"])
    ]

    website_names = [meal[0] for meal in meals]

    try:
        # Hide the two old sample meals not on the website.
        cursor.execute("""
            UPDATE meals
            SET is_available = FALSE
            WHERE meal_name IN ('Protein Wrap', 'Fruit Smoothie')
        """)

        for meal in meals:
            name, ingredients, category, price, kcal, protein, fat, carbs, image, tags = meal

            cursor.execute(
                "SELECT meal_id FROM meals WHERE meal_name = %s LIMIT 1",
                (name,)
            )
            existing = cursor.fetchone()

            values = (
                ingredients, category, price, kcal, protein,
                fat, carbs, image, json.dumps(tags)
            )

            if existing:
                cursor.execute("""
                    UPDATE meals
                    SET description=%s, category=%s, price=%s,
                        calories=%s, protein=%s, fat=%s, carbs=%s,
                        image=%s, tags=%s, is_available=TRUE
                    WHERE meal_id=%s
                """, values + (existing[0],))
            else:
                cursor.execute("""
                    INSERT INTO meals
                    (meal_name, description, category, price, calories,
                     protein, fat, carbs, image, tags, is_available)
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,TRUE)
                """, (name,) + values)

        connection.commit()

        return jsonify({
            "success": True,
            "website_meals": len(meals),
            "message": "Website meals synchronized."
        })

    except Exception as error:
        connection.rollback()
        return jsonify({"success": False, "error": str(error)}), 500

    finally:
        cursor.close()
        connection.close()

@app.route("/seed-meals")
def seed_meals():
    connection = get_db_connection()
    cursor = connection.cursor()

    meals = [
        ("Chicken Bowl", "Chicken breast, brown rice, broccoli", "Meat", 65000, 520, 42, 14, 48, "https://www.familyfoodonthetable.com/wp-content/uploads/2019/01/Honey-garlic-chicken-rice-bowls-broccoli-4.jpg", ["High Protein"]),
        ("Salmon Salad", "Salmon, avocado, lettuce", "Seafood", 89000, 430, 38, 18, 22, "https://freshapron.com/wp-content/uploads/2022/06/Mango-Salmon-Salad-10.jpg", ["Diabetic"]),
        ("Protein Pancakes", "Oats, eggs, banana", "Breakfast", 55000, 390, 28, 10, 42, "https://pub-98a1285b876b4fe4a25eee057c4b232b.r2.dev/2018/01/banana-caramel-protein-pancake-recipe.jpg", ["High Protein"]),
        ("Greek Salad", "Feta, cucumber, tomatoes", "Salad", 45000, 290, 11, 16, 18, "https://www.primalkitchen.com/cdn/shop/articles/20240905221054-pk-greek-salad-0214-min.jpg?v=1725643684", ["Vegetarian"]),
        ("Lentil Soup", "Lentils, carrots, onions", "Soup", 42000, 280, 18, 5, 36, "https://www.eatingwell.com/thmb/Z0BEeziNOHha8XZVXMdIHdi1Y8Q=/1500x0/filters:no_upscale():max_bytes(150000)/7873236-vegan-lentil-soup-beauty-square-8ef4353751bf43718bc31c8b75ac1f37.jpg", ["Lactose Free"]),
        ("Turkey Steak", "Turkey steak, quinoa", "Meat", 76000, 520, 48, 12, 34, "https://www.healthyfood.com/wp-content/uploads/2016/09/Roasted-turkey-with-quinoa-and-celery-stuffing-1024x661.jpg", ["High Protein"]),
        ("Avocado Toast", "Bread, avocado, egg", "Breakfast", 39000, 350, 12, 15, 38, "https://cdn11.bigcommerce.com/s-lzvmcnu8ly/images/stencil/900x700/image-manager/avocado-eggs-toast.jpg?t=1718786933", ["Vegetarian"]),
        ("Fit Pasta", "Pasta, chicken, parmesan", "Meat", 68000, 480, 34, 11, 52, "https://preventionrd.com/wp-content/uploads/2023/10/One-Pot-Garlic-Parmesan-Chicken-Pasta-FI.jpg", ["High Protein"]),
        ("Tom Yum Soup", "Shrimp, mushrooms", "Soup", 85000, 340, 26, 14, 18, "https://zarskitchen.com/wp-content/uploads/2021/02/screenshot-2021-02-21-at-23.39.40.png", ["Seafood"]),
        ("Shrimp Rice", "Shrimp, rice, vegetables", "Seafood", 78000, 470, 36, 9, 44, "https://peasandcrayons.com/wp-content/uploads/2023/05/spicy-shrimp-rice-bowls-recipe-6.jpg", ["High Protein"]),
        ("Berry Oatmeal", "Oats, berries, banana", "Breakfast", 37000, 310, 10, 8, 45, "https://www.daisybeet.com/wp-content/uploads/2021/05/Berry-Banana-Stovetop-Oatmeal-8982.jpg", ["Vegetarian"]),
        ("Caesar Salad", "Chicken, lettuce, parmesan", "Salad", 62000, 470, 30, 22, 26, "https://www.budgetbytes.com/wp-content/uploads/2024/03/Caesar-Salad-Plated.jpg", ["High Protein"]),
        ("Beef Rice", "Beef, rice, vegetables", "Meat", 72000, 610, 45, 17, 58, "https://media.hellofresh.com/q_100,w_3840,f_auto,c_limit,fl_lossy/recipes/image/korean-beef-rice-bowl-d039a44c.jpg", ["High Protein"]),
        ("Mushroom Soup", "Mushrooms, cream", "Soup", 43000, 260, 9, 12, 22, "https://www.recipetineats.com/tachyon/2021/04/Mushroom-Soup-in-bowl-SQ.jpg", ["Vegetarian"]),
        ("Tuna Salad", "Tuna, lettuce, cucumber", "Salad", 57000, 350, 32, 12, 16, "https://www.servedfromscratch.com/wp-content/uploads/2022/03/Dill-Tuna-Salad-Cucumber-Boats-3.png", ["Diabetic"]),
        ("Egg Sandwich", "Eggs, cheese, bread", "Breakfast", 35000, 320, 15, 11, 30, "https://www.simplyrecipes.com/thmb/5KEzbHplXxqFntM-jqrI0QdExR4=/1500x0/filters:no_upscale():max_bytes(150000,000000)/Simply-Recipes-Easy-Egg-Salad-Sandwich-LEAD-22-8ecbb89abda34a84b649ff4c44bab525.JPG", ["Vegetarian"]),
        ("Chicken Soup", "Chicken, noodles, carrots", "Soup", 45000, 300, 24, 7, 28, "https://stateofdinner.com/wp-content/uploads/2022/01/spicy-chicken-soup-featured-1-500x500.jpg", ["High Protein"]),
        ("Falafel Bowl", "Falafel, hummus", "Vegetarian", 53000, 410, 17, 14, 46, "https://marleyspoon.com/media/recipes/181656/main_photos/large/premium_fast_kit_mediterranean_hummus_bowls-760a93d6210c123c5dd2254f5d7be73d.jpeg", ["Lactose Free"]),
        ("Tofu Rice", "Tofu, rice, broccoli", "Vegetarian", 49000, 390, 19, 10, 42, "https://www.forkintheroad.co/wp-content/uploads/2023/05/crispy-tofu-broccoli-rice-bowl-106.jpg", ["Diabetic"]),
        ("Steak Plate", "Beef steak, potatoes", "Meat", 98000, 650, 52, 28, 36, "https://www.southernliving.com/thmb/L4bpssyqv9G9KiJO0DsSUJ2OpaI=/1500x0/filters:no_upscale():max_bytes(150000,000000)/27940_SupT_Dinfortwo_624-1-4e5f07a499da4b64b6efb0beed7add01.jpg", ["High Protein"]),
        ("Fruit Bowl", "Banana, kiwi, berries", "Breakfast", 38000, 290, 8, 6, 40, "https://foodal.com/wp-content/uploads/2019/05/Bring-This-Summer-Fruit-Salad-to-Your-Next-Picnic.jpg", ["Vegetarian"]),
        ("Pumpkin Soup", "Pumpkin, coconut milk", "Soup", 41000, 240, 6, 9, 28, "https://img.delicious.com.au/LIBwreVE/del/2018/06/no-chop-pumpkin-soup-81782-2.jpg", ["Vegetarian"]),
        ("Chicken Wrap", "Chicken, tortilla", "Meat", 58000, 460, 33, 14, 38, "https://www.eatingwell.com/thmb/9PszKA-zQYe7fZLJi5WyYGkGCqM=/1500x0/filters:no_upscale():max_bytes(150000,000000)/GW-ChickenSpinachFetaWraps-3x2-Beauty-0316-2cedbabd06e24a399d7339dde0952f57.jpg", ["High Protein"]),
        ("Salmon Bowl", "Salmon, rice, avocado", "Seafood", 92000, 560, 41, 18, 44, "https://assets.bonappetit.com/photos/651196bd187c095996ca5ef1/1:1/w_2560%2Cc_limit/20230915-WEB-SEO-0905.jpg", ["High Protein"]),
        ("Veggie Pasta", "Pasta, zucchini", "Vegetarian", 52000, 430, 14, 9, 58, "https://playswellwithbutter.com/wp-content/uploads/2023/07/Lemon-Zucchini-Pasta-9-595x397.jpg", ["Lactose Free"]),
        ("Omelette", "Eggs, spinach, cheese", "Breakfast", 39000, 340, 22, 18, 10, "https://images.food52.com/wYGaz7jqhPT4SbenS3dsbSwe2JA=/dbe64feb-de85-42c4-96fc-3780690247e0--2020-0827_cream-cheese-omelet-everything-seasoning_3x2_ty-mecham_1-.jpg?w=3840&q=75", ["High Protein"]),
        ("Seafood Soup", "Shrimp, squid", "Soup", 87000, 360, 34, 11, 18, "https://static.vecteezy.com/system/resources/previews/071/541/042/large_2x/steaming-hot-bowl-of-spicy-thai-tom-yum-seafood-soup-garnished-with-fresh-lime-and-lemongrass-free-photo.jpg", ["Seafood"]),
        ("Quinoa Salad", "Quinoa, avocado", "Salad", 56000, 370, 13, 12, 42, "https://www.simplyquinoa.com/wp-content/uploads/2021/02/Cucumber-Avocado-Quinoa-Salad-25-500x500.jpg", ["Diabetic"]),
        ("Chicken Curry", "Chicken curry, rice", "Meat", 74000, 590, 39, 16, 54, "https://images.immediate.co.uk/production/volatile/sites/30/2020/08/easy-chicken-curry-aa22a0b.jpg", ["Lactose Free"]),
        ("Poke Bowl", "Tuna, rice, avocado", "Seafood", 96000, 520, 37, 15, 48, "https://californiaavocado.com/wp-content/uploads/2020/07/California-Avocado-Ahi-Poke-Bowl.jpeg", ["Diabetic"])
    ]

    website_names = [meal[0] for meal in meals]

    try:
        # Hide the two old sample meals not on the website.
        cursor.execute("""
            UPDATE meals
            SET is_available = FALSE
            WHERE meal_name IN ('Protein Wrap', 'Fruit Smoothie')
        """)

        for meal in meals:
            name, ingredients, category, price, kcal, protein, fat, carbs, image, tags = meal

            cursor.execute(
                "SELECT meal_id FROM meals WHERE meal_name = %s LIMIT 1",
                (name,)
            )
            existing = cursor.fetchone()

            values = (
                ingredients, category, price, kcal, protein,
                fat, carbs, image, json.dumps(tags)
            )

            if existing:
                cursor.execute("""
                    UPDATE meals
                    SET description=%s, category=%s, price=%s,
                        calories=%s, protein=%s, fat=%s, carbs=%s,
                        image=%s, tags=%s, is_available=TRUE
                    WHERE meal_id=%s
                """, values + (existing[0],))
            else:
                cursor.execute("""
                    INSERT INTO meals
                    (meal_name, description, category, price, calories,
                     protein, fat, carbs, image, tags, is_available)
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,TRUE)
                """, (name,) + values)

        connection.commit()

        return jsonify({
            "success": True,
            "website_meals": len(meals),
            "message": "Website meals synchronized."
        })

    except Exception as error:
        connection.rollback()
        return jsonify({"success": False, "error": str(error)}), 500

    finally:
        cursor.close()
        connection.close()
