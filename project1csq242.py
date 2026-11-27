import matplotlib.pyplot as plt
from datetime import datetime

class Order:
    def __init__(self, order_id, date, status, fulfilment,
                 sales_channel, ship_service_level, style, sku,
                 category, size, asin, courier_status, qty,
                 currency, amount, ship_city, ship_state,
                 ship_postal_code, ship_country, promotion_ids,
                 b2b, fulfilled_by):

        self.order_id = order_id
        self.date = date
        self.status = status
        self.fulfilment = fulfilment
        self.sales_channel = sales_channel
        self.ship_service_level = ship_service_level
        self.style = style
        self.sku = sku
        self.category = category
        self.size = size
        self.asin = asin
        self.courier_status = courier_status
        self.qty = qty
        self.currency = currency
        self.amount = amount
        self.ship_city = ship_city
        self.ship_state = ship_state
        self.ship_postal_code = ship_postal_code
        self.ship_country = ship_country
        self.promotion_ids = promotion_ids
        self.b2b = b2b
        self.fulfilled_by = fulfilled_by

    def __str__(self):
        return (
            f"Order ID: {self.order_id} | "
            f"Date: {self.date} | "
            f"Category: {self.category} | "
            f"SKU: {self.sku} | "
            f"Qty: {self.qty} | "
            f"Amount: {self.amount} | "
            f"Status: {self.status}"
        )
class OrderManager:
    def __init__(self):
        self.orders = []
        self.skipped_rows = []
        self.current_role = None

    def set_role(self, role):
        self.current_role = role

    def check_permission(self, allowed_roles):
        if self.current_role is None:
            raise PermissionError("User is not authenticated.")

        if self.current_role not in allowed_roles:
            raise PermissionError("Access denied. Insufficient permissions.")

    def add_order(self, order):
        self.check_permission(["Manager"])

        self.orders.append(order)
        print("Order added successfully!")

    def edit_order(self, order_id, field, new_value):
        self.check_permission(["Manager"])

        order = self.search_by_order_id(order_id)

        if order is None:
            print("Order not found.")
            return

        if hasattr(order, field):
            setattr(order, field, new_value)
            print("Order updated successfully!")
        else:
            print("Invalid field name.")

    def delete_order(self, order_id):
        self.check_permission(["Manager"])

        order = self.search_by_order_id(order_id)

        if order is None:
            print("Order not found.")
            return

        self.orders.remove(order)
        print("Order deleted successfully!")
    
    def read_csv_headers(self, file_path):
        try:
            with open(file_path, "r", encoding="utf-8") as file:
                header_line = file.readline()

                headers = parse_csv_line(header_line)

                headers = [header.strip() for header in headers]

                headers = [
                    header for header in headers
                    if header != "" and not header.startswith("Unnamed")
                ]

                return headers

        except FileNotFoundError:
            print("File not found. Please check the file path.")
            return []

    def read_csv_rows(self, file_path):
        try:
            with open(file_path, "r", encoding="utf-8") as file:
                file.readline()  # Skip header row

                rows = []

                for line in file:
                    parsed_row = parse_csv_line(line)
                    rows.append(parsed_row)

                return rows

        except FileNotFoundError:
            print("File not found. Please check the file path.")
            return []

    def get_row_dictionary(self, headers, row):
        row = row[:]

        while len(row) > len(headers) and row[-1].strip() == "":
            row.pop()

        if len(row) != len(headers):
            self.skipped_rows.append({
                "row": row,
                "reason": "Malformed row: column count mismatch"
            })
            return None

        row_data = {}

        for i in range(len(headers)):
            row_data[headers[i]] = row[i]

        return row_data

    def create_order(self, row_data):
        order = Order(
            row_data.get("Order ID", ""),
            row_data.get("Date", ""),
            row_data.get("Status", ""),
            row_data.get("Fulfilment", ""),
            row_data.get("Sales Channel", ""),
            row_data.get("ship-service-level", ""),
            row_data.get("Style", ""),
            row_data.get("SKU", ""),
            row_data.get("Category", ""),
            row_data.get("Size", ""),
            row_data.get("ASIN", ""),
            row_data.get("Courier Status", ""),
            row_data.get("Qty", ""),
            row_data.get("currency", ""),
            row_data.get("Amount", ""),
            row_data.get("ship-city", ""),
            row_data.get("ship-state", ""),
            row_data.get("ship-postal-code", ""),
            row_data.get("ship-country", ""),
            row_data.get("promotion-ids", ""),
            row_data.get("B2B", ""),
            row_data.get("fulfilled-by", "")
        )
        order.amount_missing = row_data.get("amount_missing", False)

        return order

    def validate_numeric_values(self, row_data):
        qty = row_data.get("Qty", "").strip()
        amount = row_data.get("Amount", "").strip()

        if qty == "":
            return False, "Missing Qty"

        try:
            qty = int(float(qty))

        except ValueError:
            return False, "Invalid Qty"

        if amount == "":
            amount = 0.0
            row_data["amount_missing"] = True

        else:
            try:
                amount = float(amount)
                row_data["amount_missing"] = False

            except ValueError:
                return False, "Invalid Amount"

        row_data["Qty"] = qty
        row_data["Amount"] = amount

        return True, "Valid"

    def validate_date(self, row_data):
        date_value = row_data.get("Date", "").strip()

        if date_value == "":
            return False, "Missing Date"

        formats = ["%m-%d-%y", "%Y-%m-%d", "%d-%m-%Y"]

        for fmt in formats:
            try:
                datetime.strptime(date_value, fmt)
                return True, "Valid Date"

            except ValueError:
                continue

        return False, "Invalid Date Format"

    def load_orders(self, file_path):
        
        headers = self.read_csv_headers(file_path)
        rows = self.read_csv_rows(file_path)

        self.orders = []
        self.skipped_rows = []

        for row in rows:
            row_data = self.get_row_dictionary(headers, row)
            if row_data is None:
                continue

            valid_numeric, numeric_message = self.validate_numeric_values(row_data)

            if not valid_numeric:
                self.skipped_rows.append({
                    "row": row,
                    "reason": numeric_message
                })
                continue

            valid_date, date_message = self.validate_date(row_data)

            if not valid_date:
                self.skipped_rows.append({
                    "row": row,
                    "reason": date_message
                })
                continue

            order = self.create_order(row_data)
            self.orders.append(order)

        print("Loading complete!")
        print("Valid orders:", len(self.orders))
        print("Skipped rows:", len(self.skipped_rows))

    def display_skipped_rows(self, limit=10):
        self.check_permission(["Manager"])
        print("\n--- Skipped Records Report ---")

        if len(self.skipped_rows) == 0:
            print("No skipped records found.")
            return

        for i in range(min(limit, len(self.skipped_rows))):
            record = self.skipped_rows[i]

            print("\nSkipped Record:", i + 1)
            print("Reason:", record["reason"])
            print("Raw Data:", record["row"])

        print("\nTotal skipped records:", len(self.skipped_rows))

    def search_by_order_id(self, order_id):
        self.check_permission(["Manager", "Junior Manager"])

        for order in self.orders:
            if order.order_id == str(order_id):
                return order
        return None

        
    def search_by_status(self, status):
        self.check_permission(["Manager", "Junior Manager"])

        results = []
        for order in self.orders:
            if order.status.lower() == status.lower():
                results.append(order)
        return results

        
    def search_by_category(self, category):
        self.check_permission(["Manager", "Junior Manager"])

        results = []
        for order in self.orders:
            if order.category.lower() == category.lower():
                results.append(order)
        return results
    def search_by_city(self, city):
        self.check_permission(["Manager", "Junior Manager"])

        results = []
        for order in self.orders:
            if order.ship_city.lower() == city.lower():
                results.append(order)
        return results

    def sort_by_date(self):
        self.check_permission(["Manager", "Junior Manager"])
        formats = ["%m-%d-%y", "%Y-%m-%d", "%d-%m-%Y"]

        def convert_date(date_value):
            for fmt in formats:
                try:
                    return datetime.strptime(date_value, fmt)
                except ValueError:
                    continue

        self.orders.sort(key=lambda order: convert_date(order.date))

    def sort_by_amount(self):
        self.check_permission(["Manager", "Junior Manager"])
        self.orders.sort(key=lambda order: order.amount)

    def sort_by_qty(self):
        self.check_permission(["Manager", "Junior Manager"])
        self.orders.sort(key=lambda order: order.qty)
        return self.orders
    def calculate_total_sales(self):
        total = 0

        for order in self.orders:
            total += order.amount

        return total
    def calculate_total_quantity(self):
        total_qty = 0

        for order in self.orders:
            total_qty += order.qty

        return total_qty

    def count_orders_by_status(self):
        status_counts = {}

        for order in self.orders:
            status = order.status

            if status in status_counts:
                status_counts[status] += 1
            else:
                status_counts[status] = 1

        return status_counts
    def sales_by_city(self):
        city_sales = {}

        for order in self.orders:
            city = order.ship_city

            if city == "":
                city = "Unknown"

            if city in city_sales:
                city_sales[city] += order.amount
            else:
                city_sales[city] = order.amount

        return city_sales

    def sales_by_state(self):
        state_sales = {}

        for order in self.orders:
            state = order.ship_state

            if state == "":
                state = "Unknown"

            if state in state_sales:
                state_sales[state] += order.amount
            else:
                state_sales[state] = order.amount

        return state_sales

    def sales_by_category(self):
        category_sales = {}

        for order in self.orders:
            category = order.category

            if category == "":
                category = "Unknown"

            if category in category_sales:
                category_sales[category] += order.amount
            else:
                category_sales[category] = order.amount

        return category_sales

    def quantity_by_category(self):
        category_qty = {}

        for order in self.orders:
            category = order.category

            if category == "":
                category = "Unknown"

            if category in category_qty:
                category_qty[category] += order.qty
            else:
                category_qty[category] = order.qty

        return category_qty

    def top_products_by_amount(self, n):
        self.check_permission(["Manager", "Junior Manager"])

        totals = {}

        for order in self.orders:
            if order.sku not in totals:
                totals[order.sku] = 0

            totals[order.sku] += order.amount

        products = list(totals.items())

        for i in range(len(products)):
            for j in range(i + 1, len(products)):
                if products[j][1] > products[i][1]:
                    products[i], products[j] = products[j], products[i]

        return products[:n]

    def top_products_by_qty(self, n):
        self.check_permission(["Manager", "Junior Manager"])

        totals = {}

        for order in self.orders:
            if order.sku not in totals:
                totals[order.sku] = 0

            totals[order.sku] += order.qty

        products = list(totals.items())

        for i in range(len(products)):
            for j in range(i + 1, len(products)):
                if products[j][1] > products[i][1]:
                    products[i], products[j] = products[j], products[i]

        return products[:n]

    def top_orders_by_amount(self, limit=10):
        sorted_orders = sorted(
            self.orders,
            key=lambda order: order.amount,
            reverse=True
        )

        return sorted_orders[:limit]

    def cancelled_orders_by_sku(self):
        cancelled_skus = {}

        for order in self.orders:
            if order.status.strip().lower() == "cancelled":
                sku = order.sku

                if sku == "":
                    sku = "Unknown"

                if sku in cancelled_skus:
                    cancelled_skus[sku] += 1
                else:
                    cancelled_skus[sku] = 1

        sorted_skus = sorted(
            cancelled_skus.items(),
            key=lambda item: item[1],
            reverse=True
        )

        return sorted_skus

    def total_amount_by_city(self, city):
        self.check_permission(["Manager", "Junior Manager"])

        total = 0

        for order in self.orders:
            if order.ship_city.lower() == city.lower():
                total += order.amount

        return total

    def total_amount_by_state(self, state):
        self.check_permission(["Manager", "Junior Manager"])

        total = 0

        for order in self.orders:
            if order.ship_state.lower() == state.lower():
                total += order.amount

        return total

    def count_orders_by_status(self):
        self.check_permission(["Manager", "Junior Manager"])

        status_counts = {}

        for order in self.orders:
            if order.status not in status_counts:
                status_counts[order.status] = 0

            status_counts[order.status] += 1

        return status_counts

    def average_order_amount(self):
        self.check_permission(["Manager", "Junior Manager"])

        if len(self.orders) == 0:
            return 0

        total = 0

        for order in self.orders:
            total += order.amount

        return total / len(self.orders)

    def cancellation_analysis(self):
        self.check_permission(["Manager", "Junior Manager"])

        cancelled_orders = []
        sku_counts = {}
        style_counts = {}

        for order in self.orders:
            status = order.status.lower()
            courier = order.courier_status.lower()

            if "cancel" in status or "cancel" in courier:
                cancelled_orders.append(order)

                sku_counts[order.sku] = sku_counts.get(order.sku, 0) + 1
                style_counts[order.style] = style_counts.get(order.style, 0) + 1

        return cancelled_orders, sku_counts, style_counts

    def category_analysis(self):
        self.check_permission(["Manager", "Junior Manager"])

        amount_totals = {}
        qty_totals = {}

        for order in self.orders:
            category = order.category

            amount_totals[category] = amount_totals.get(category, 0) + order.amount
            qty_totals[category] = qty_totals.get(category, 0) + order.qty

        return amount_totals, qty_totals

    def order_value_analysis(self, n):
        self.check_permission(["Manager", "Junior Manager"])

        totals = {}

        for order in self.orders:
            totals[order.order_id] = totals.get(order.order_id, 0) + order.amount

        order_values = list(totals.items())

        for i in range(len(order_values)):
            for j in range(i + 1, len(order_values)):
                if order_values[j][1] > order_values[i][1]:
                    order_values[i], order_values[j] = order_values[j], order_values[i]

        return order_values[:n]

    def seasonal_analysis(self):
        self.check_permission(["Manager", "Junior Manager"])

        monthly_qty = {}
        category_monthly_qty = {}
        style_monthly_qty = {}

        for order in self.orders:
            date_parts = order.date.split("-")
            month = date_parts[0]

            monthly_qty[month] = monthly_qty.get(month, 0) + order.qty

            category_key = (month, order.category)
            category_monthly_qty[category_key] = category_monthly_qty.get(category_key, 0) + order.qty

            style_key = (month, order.style)
            style_monthly_qty[style_key] = style_monthly_qty.get(style_key, 0) + order.qty

        return monthly_qty, category_monthly_qty, style_monthly_qty

    def inventory_turnover(self, assumed_stock_level):
        self.check_permission(["Manager", "Junior Manager"])

        sku_totals = {}

        for order in self.orders:
            sku_totals[order.sku] = sku_totals.get(order.sku, 0) + order.qty

        turnover = {}

        for sku, total_qty in sku_totals.items():
            if assumed_stock_level != 0:
                turnover[sku] = total_qty / assumed_stock_level
            else:
                turnover[sku] = 0

        return turnover

    def promotion_analysis(self):
        self.check_permission(["Manager", "Junior Manager"])

        promotion_data = {}

        for order in self.orders:
            if not order.promotion_ids:
                continue

            promotions = order.promotion_ids.split(",")

            for promotion in promotions:
                promotion = promotion.strip()

                if promotion not in promotion_data:
                    promotion_data[promotion] = {
                        "amount": 0,
                        "orders": set(),
                        "categories": set()
                    }

                promotion_data[promotion]["amount"] += order.amount
                promotion_data[promotion]["orders"].add(order.order_id)
                promotion_data[promotion]["categories"].add(order.category)

        results = {}

        for promotion, data in promotion_data.items():
            results[promotion] = {
                "total_amount": data["amount"],
                "order_count": len(data["orders"]),
                "categories_affected": len(data["categories"])
            }

        return results

    def find_cancelled_orders(self):
        self.check_permission(["Manager", "Junior Manager"])

        cancelled = []

        for order in self.orders:
            if order.status.lower() == "cancelled":
                cancelled.append(order)

        return cancelled

    def binary_search_by_amount(self, target):
        self.check_permission(["Manager", "Junior Manager"])

        sorted_orders = sorted(self.orders, key=lambda order: order.amount)

        low = 0
        high = len(sorted_orders) - 1

        results = []

        while low <= high:
            mid = (low + high) // 2

            if sorted_orders[mid].amount == target:
                results.append(sorted_orders[mid])

                left = mid - 1
                while left >= 0 and sorted_orders[left].amount == target:
                    results.append(sorted_orders[left])
                    left -= 1

                right = mid + 1
                while right < len(sorted_orders) and sorted_orders[right].amount == target:
                    results.append(sorted_orders[right])
                    right += 1

                return results

            elif sorted_orders[mid].amount < target:
                low = mid + 1
            else:
                high = mid - 1

        return results

    def sales_by_ship_state(self):
        totals = {}

        for order in self.orders:
            state = order.ship_state

            if state not in totals:
                totals[state] = 0

            totals[state] += order.amount

        return totals

    def plot_sales_by_state(self):
        totals = self.sales_by_ship_state()

        states = list(totals.keys())
        sales = list(totals.values())

        plt.bar(states, sales)
        plt.xlabel("Ship State")
        plt.ylabel("Total Sales")
        plt.title("Total Sales by Ship State")
        plt.xticks(rotation=90)
        plt.tight_layout()
        plt.show()

    def plot_status_distribution(self):
        totals = self.count_orders_by_status()

        statuses = list(totals.keys())
        counts = list(totals.values())

        plt.figure(figsize=(10, 7))

        plt.pie(
            counts,
            labels=statuses,
            autopct='%1.1f%%',
            startangle=90,
            labeldistance=1.15
        )

        plt.title("Distribution of Order Status")
        plt.tight_layout()
        plt.show()

    def plot_sales_by_category(self):
        totals = {}

        for order in self.orders:
            category = order.category

            if category not in totals:
                totals[category] = 0

            totals[category] += order.amount

        categories = list(totals.keys())
        sales = list(totals.values())

        plt.bar(categories, sales)
        plt.xlabel("Category")
        plt.ylabel("Total Sales")
        plt.title("Total Sales by Category")
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.show()

    def plot_sales_over_time(self):
        monthly_sales = {}

        for order in self.orders:
            month = order.date.split("-")[0]

            if month not in monthly_sales:
                monthly_sales[month] = 0

            monthly_sales[month] += order.amount

        months = list(monthly_sales.keys())
        sales = list(monthly_sales.values())

        plt.plot(months, sales, marker='o')
        plt.xlabel("Month")
        plt.ylabel("Total Sales")
        plt.title("Sales Over Time")
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.show()


def parse_csv_line(line):
    fields = []
    current = ""
    inside_quotes = False

    for char in line:
        if char == '"':
            inside_quotes = not inside_quotes

        elif char == ',' and not inside_quotes:
            fields.append(current.strip())
            current = ""

        else:
            current += char

    fields.append(current.strip())

    return fields

class UserManager:
    def __init__(self):
        self.users = {}

    def create_user(self, username, password, role):
        self.users[username] = {
            "password": password,
            "role": role
        }
        print("User created successfully!")

    def authenticate(self, username, password):
        if username in self.users:
            if self.users[username]["password"] == password:
                return self.users[username]["role"]

        return None


user_manager = UserManager()
manager = OrderManager()

user_manager.create_user("admin", "1234", "Manager")
user_manager.create_user("junior", "1234", "Junior Manager")

username = input("Enter username: ")
password = input("Enter password: ")

role = user_manager.authenticate(username, password)
if role is not None:
    manager.set_role(role)
    print("Login successful! Role:", role)
    manager.load_orders("amazon_sale_report.csv")
else:
    print("Invalid username or password.")

while True:
    print("\n===== ORDER MANAGEMENT SYSTEM =====")
    print("1. Search Order by ID")
    print("2. Search Orders by Status")
    print("3. Search Orders by Category")
    print("4. Search Orders by City")
    print("5. Sort Orders by Date")
    print("6. Sort Orders by Amount")
    print("7. Sort Orders by Qty")
    print("8. Exit")
    print("9. Top Products by Sales")
    print("10. Top Products by Qty")
    print("11. Sales by City")
    print("12. Sales by State")
    print("13. Order Status Analysis")
    print("14. Category Performance")
    print("15. Order Value Analysis")
    print("16. Cancellation Analysis")
    print("17. Seasonal Analysis")
    print("18. Inventory Turnover")
    print("19. Promotion Analysis")
    if manager.current_role == "Manager":
        print("20. Add Order")
        print("21. Edit Order")
        print("22. Delete Order")

    choice = input("Enter your choice: ")

    if choice == "8":
        print("Exiting system.")
        break

    if choice == "1":
        order_id = input("Enter Order ID: ")
        result = manager.search_by_order_id(order_id)

        if result:
            print(result)
        else:
            print("Order not found.")

    elif choice == "2":
        status = input("Enter Status: ")
        result = manager.search_by_status(status)

        if result:
            for order in result:
                print(order)
        else:
            print("No orders found.")

    elif choice == "3":
        category = input("Enter Category: ")
        result = manager.search_by_category(category)

        if result:
            for order in result:
                print(order)
        else:
            print("No orders found.")

    elif choice == "4":
        city = input("Enter Ship City: ")
        result = manager.search_by_city(city)

        if result:
            for order in result:
                print(order)
        else:
            print("No orders found.")

    elif choice == "5":
        result = manager.sort_by_date()

        for order in result:
            print(order)
    elif choice == "6":
        result = manager.sort_by_amount()

        for order in result:
            print(order)

    elif choice == "7":
        result = manager.sort_by_qty()

        for order in result:
            print(order)

    elif choice == "9":
        result = manager.top_products_by_amount(5)

        for item in result:
            print(item)

    elif choice == "10":
        result = manager.top_products_by_qty(5)

        for item in result:
            print(item)

    elif choice == "11":
        city = input("Enter Ship City: ")
        result = manager.total_amount_by_city(city)
        print("Total Sales:", result)

    elif choice == "12":
        state = input("Enter Ship State: ")
        result = manager.total_amount_by_state(state)
        print("Total Sales:", result)

    elif choice == "13":
        result = manager.count_orders_by_status()

        for status, count in result.items():
            print(status, ":", count)

    elif choice == "14":
        result = manager.category_performance()

        for category, values in result.items():
            print(category, ":", values)

    elif choice == "15":
        result = manager.order_value_analysis()

        for item in result:
            print(item)

    elif choice == "16":
        result = manager.cancellation_analysis()

        for item in result:
            print(item)

    elif choice == "17":
        result = manager.seasonal_analysis()

        for item in result:
            print(item)

    elif choice == "18":
        result = manager.inventory_turnover()

        for item in result:
            print(item)

    elif choice == "19":
        result = manager.promotion_analysis()

        for item in result:
            print(item)

    elif choice == "20":
        manager.add_order()

    elif choice == "21":
        manager.edit_order()

    elif choice == "22":
        manager.delete_order()

    else:
        print("Invalid choice. Please try again.")
    

# manager.plot_sales_by_state()
# manager.plot_status_distribution()
# manager.plot_sales_by_category()
manager.plot_sales_over_time()