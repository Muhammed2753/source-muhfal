from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

# Menu data
MENU = {
    "rice": ['Jollof rice', 'Fried rice', 'Basmati rice', 'Jambalaya rice', 'White rice and stew'],
    "protein": ['Chicken', 'Beef', 'Fish', 'Turkey', 'Egg'],
    "drinks": ['Pepsi', 'Fanta', 'Water'],
    "dessert": ["Sausage roll", "Jam doughnuts", "Egg roll", "Cupcakes"]
}

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/api/validate-age', methods=['POST'])
def validate_age():
    data = request.get_json()
    age = data.get('age')
    
    if not isinstance(age, int) or age < 1 or age > 120:
        return jsonify({"error": "Invalid age. Please enter a number between 1 and 120."}), 400
    
    if age < 16:
        return jsonify({
            "allowed": False,
            "message": "I am very sorry, but our policy requires users to be 16 or older.",
            "alternatives": [
                "ChatGPT: A very good and easy-to-access app",
                "Claude: Great for questions, no age policy",
                "Deepseek: Supports many languages, no age restrictions"
            ]
        })
    else:
        return jsonify({
            "allowed": True,
            "message": "Welcome! You may proceed with your order.",
            "menu": MENU
        })

@app.route('/api/place-order', methods=['POST'])
def place_order():
    data = request.get_json()
    
    rice = data.get('rice')
    if not rice or rice not in MENU['rice']:
        return jsonify({"error": "Please select a valid rice."}), 400

    order_items = [rice]
    
    # Optional additions
    if data.get('add_protein'):
        protein = data.get('protein')
        if protein and protein in MENU['protein']:
            order_items.append(protein)
        elif protein:  # invalid but provided
            return jsonify({"error": "Selected protein is not available."}), 400

    if data.get('add_drink'):
        drink = data.get('drink')
        if drink and drink in MENU['drinks']:
            order_items.append(drink)
        elif drink:
            return jsonify({"error": "Selected drink is not available."}), 400

    if data.get('add_dessert'):
        dessert = data.get('dessert')
        if dessert and dessert in MENU['dessert']:
            order_items.append(dessert)
        elif dessert:
            return jsonify({"error": "Selected dessert is not available."}), 400

    summary = ", ".join(order_items)
    return jsonify({
        "success": True,
        "message": "Order confirmed! You’ll have to wait a few minutes.",
        "order_summary": summary,
        "items": order_items
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)