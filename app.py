from flask import Flask, render_template, request, jsonify
import matplotlib.pyplot as plt
import io
import base64
from datetime import datetime

app = Flask(__name__)

# Categories with keywords
categories = {
    "Food 🍔": ["food", "pizza", "burger", "restaurant", "meal", "snacks"],
    "Shopping 🛍️": ["shopping", "clothes", "dress", "shoes", "mall", "buy", "bought"],
    "Travel 🚌": ["bus", "train", "flight", "taxi", "uber", "ola", "travel"],
    "Entertainment 🎬": ["movie", "netflix", "concert", "game", "music"],
    "Education 📚": ["book", "tuition", "course", "school", "college", "exam"],
    "Bills 💡": ["electricity", "water", "internet", "recharge", "bill", "phone"],
    "Health 🏥": ["medicine", "doctor", "hospital", "pharmacy", "health"]
}

# Store expenses in memory
expenses = []

def categorize_expense(text):
    """Match keywords to category"""
    for category, keywords in categories.items():
        for keyword in keywords:
            if keyword.lower() in text.lower():
                return category
    return "Other 💰"

# ---------------- Routes ---------------- #

# Home page -> index.html
@app.route("/")
def home():
    return render_template("index.html")

# Chatbot page -> chat.html
@app.route("/chart")
def chat():
    return render_template("chart.html")

# Handle chatbot messages
@app.route("/get", methods=["POST"])
def get_bot_response():
    user_msg = request.json.get("message", "")
    response = ""

    if user_msg:
        words = user_msg.lower().split()
        amount = None
        item = None

        # Case 1: "spent 500 on pizza"
        if "spent" in words and "on" in words:
            try:
                idx_spent = words.index("spent")
                amount = int(words[idx_spent + 1])
                idx_on = words.index("on")
                item = " ".join(words[idx_on + 1:])
            except:
                pass

        # Case 2: "paid electricity bill 1000"
        elif "paid" in words or "pay" in words:
            try:
                # last number in the text = amount
                amount = int([w for w in words if w.isdigit()][-1])
                # item = everything except the number
                item = " ".join([w for w in words if not w.isdigit()])
            except:
                pass

        # Case 3: "bought dress 1200"
        elif "buy" in words or "bought" in words:
            try:
                amount = int([w for w in words if w.isdigit()][-1])
                item = " ".join([w for w in words if not w.isdigit()])
            except:
                pass

        if amount and item:
            category = categorize_expense(item)
            expenses.append({
                "amount": amount,
                "item": item,
                "category": category,
                "date": datetime.now().strftime("%Y-%m-%d")
            })
            response = f"Added expense: ₹{amount} for {item} ({category}) ✅"
        else:
            response = "Please enter expense like: 'spent 500 on pizza' or 'paid electricity bill 1000'"

    return jsonify({"response": response})

# Dashboard (old pie chart) – keep for compatibility
@app.route("/dashboard")
def dashboard():
    if not expenses:
        return render_template("dashboard.html", chart=None)

    # Summarize expenses by category
    category_totals = {}
    for exp in expenses:
        category_totals[exp["category"]] = category_totals.get(exp["category"], 0) + exp["amount"]

    labels = list(category_totals.keys())
    values = list(category_totals.values())

    # Pie chart
    fig, ax = plt.subplots(figsize=(6, 6))
    ax.pie(values, labels=labels, autopct="%1.1f%%", startangle=140)
    ax.set_title("Expense Distribution", fontsize=14)

    # Save chart to base64
    img = io.BytesIO()
    plt.savefig(img, format="png")
    img.seek(0)
    chart_url = base64.b64encode(img.getvalue()).decode()
    plt.close()

    return render_template("dashboard.html", chart=chart_url)

# New: return expenses in JSON for modern dashboard
@app.route("/expenses")
def get_expenses():
    return jsonify(expenses)

if __name__ == "__main__":
    app.run(debug=True)