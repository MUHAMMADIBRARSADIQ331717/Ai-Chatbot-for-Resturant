import random
from flask import Flask, render_template, request, jsonify, session

app = Flask(__name__)
app.secret_key = "sp_restaurant_secret_key" # Secret key zaroori hai

# ==========================================
# 1. DATA & CONFIG
# ==========================================
route_locations = [
    "Preparing in Kitchen... 🍳",
    "Rider picked up order. 🛵",
    "Rider is near FC Chowk. 📍",
    "Rider is crossing Saddar Road. 🚦",
    "Rider is near Deans Trade Center. 🏢",
    "Rider is at your doorstep! 🏠"
]

item_prices = {
    "zinger": 550, "chicken burger": 450,
    "small pizza": 800, "large pizza": 1400,
    "biryani": 300, "karahi": 1200
}

# ==========================================
# 2. FLASK ROUTES
# ==========================================

@app.route("/")
def home():
    session.clear()
    session['cart'] = []
    session['status'] = "No Order"
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    user_input = request.json.get("message", "").lower()
    response_text = "Sorry, I didn't understand."
    emotion = "confused"
    options = ["Menu", "Help", "Exit"] # Default options

    # Current Status check karein
    current_status = session.get('status', 'No Order')

    # ====================================================
    # 🚨 PRIORITY CHECK: CANCEL & EXIT (Sabse Pehle)
    # ====================================================
    if "exit" in user_input:
        session.clear()
        return jsonify({"reply": "Goodbye! Chat ended.", "emotion": "sad", "options": []})

    # Agar user "Cancel" bole, chahe wo Address maang raha ho ya Confirm ho chuka ho
    if "cancel" in user_input:
        session['cart'] = []
        session['status'] = "No Order"
        session.pop('address', None) # Address bhi hata do
        return jsonify({
            "reply": "🚫 Order Cancelled Successfully. Anything else?", 
            "emotion": "sad", 
            "options": ["Menu", "Exit"]
        })

    # ====================================================
    # 📍 STEP 1: ADDRESS INPUT (Logic Fix)
    # ====================================================
    # Agar Bot address ka intezar kar raha hai, aur user ne "Cancel" nahi bola
    if current_status == "WaitingForAddress":
        session['address'] = user_input.title() # Address save karo
        session['status'] = "Confirmed"
        
        return jsonify({
            "reply": f"✅ Order Confirmed for <b>{user_input.title()}</b>!\nRider will arrive in 30 mins.",
            "emotion": "excited",
            "options": ["Track Order", "Cancel Order", "Exit"] # Yahan dono options hain
        })

    # ====================================================
    # 🍔 STEP 2: MENU & ORDERING
    # ====================================================
    
    # --- Start / Hi ---
    if "hi" in user_input or "hello" in user_input:
        response_text = "Hello! Welcome to Sp Restaurant. What would you like to eat?"
        emotion = "happy"
        options = ["Menu", "Track Order"]

    # --- Menu Selection ---
    elif "menu" in user_input:
        response_text = "Select a category:"
        emotion = "happy"
        options = ["Burgers", "Pizza", "Desi Food"]

    # --- Show Items ---
    elif "burger" in user_input:
        response_text = "We have Zinger (Rs 550) & Chicken Burger (Rs 450)."
        options = ["Add Zinger", "Add Chicken Burger", "Back to Menu"]
    
    elif "pizza" in user_input:
        response_text = "We have Small (Rs 800) & Large (Rs 1400)."
        options = ["Add Small Pizza", "Add Large Pizza", "Back to Menu"]
        
    elif "desi" in user_input:
        response_text = "We have Biryani (Rs 300) & Karahi (Rs 1200)."
        options = ["Add Biryani", "Add Karahi", "Back to Menu"]

    # --- ADD TO CART ---
    elif "add" in user_input:
        item = ""
        if "zinger" in user_input: item = "zinger"
        elif "chicken burger" in user_input: item = "chicken burger"
        elif "small pizza" in user_input: item = "small pizza"
        elif "large pizza" in user_input: item = "large pizza"
        elif "biryani" in user_input: item = "biryani"
        elif "karahi" in user_input: item = "karahi"

        if item:
            cart = session.get('cart', [])
            cart.append(item)
            session['cart'] = cart
            session['status'] = "Ordering"
            
            response_text = f"😋 Added <b>{item.title()}</b> to cart."
            emotion = "excited"
            options = ["Checkout Bill", "Add More", "Cancel Order"]
        else:
            response_text = "Please choose a valid item."

    # --- CHECKOUT ---
    elif "checkout" in user_input or "bill" in user_input:
        cart = session.get('cart', [])
        if not cart:
            response_text = "Your cart is empty! Order something first."
            options = ["Menu"]
        else:
            total = sum([item_prices.get(i, 0) for i in cart])
            # Yahan hum Status change kar rahe hain taake agla message Address ho
            session['status'] = "WaitingForAddress"
            response_text = f"📝 You ordered: {', '.join(cart).title()}.\n💰 <b>Total: Rs {total}</b>\n\n📍 <b>Please type your Delivery Address:</b>"
            emotion = "happy"
            options = ["Cancel Order"] # Sirf Cancel ka option taake user address type kare

    # ====================================================
    # 🚚 STEP 3: TRACKING
    # ====================================================
    elif "track" in user_input:
        if current_status == "Confirmed":
            loc = random.choice(route_locations)
            address = session.get('address', 'your location')
            response_text = f"📦 <b>Status for {address}:</b>\n\n{loc}\nTime remaining: 15 mins."
            emotion = "excited"
            # Tracking ke waqt bhi Cancel ka option dikhao
            options = ["Refresh Status", "Cancel Order", "Exit"]
        elif current_status == "Ordering":
             response_text = "Please checkout first to track order."
             options = ["Checkout Bill"]
        else:
            response_text = "You have no active orders."
            emotion = "sad"
            options = ["Menu"]

    # --- HELP ---
    elif "help" in user_input:
        response_text = "You can order food, track delivery, or check prices."
        options = ["Menu", "Track Order"]

    return jsonify({"reply": response_text, "emotion": emotion, "options": options})

if __name__ == "__main__":
    app.run(debug=True)