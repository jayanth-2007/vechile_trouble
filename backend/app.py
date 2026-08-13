import os
from flask import Flask, jsonify
from flask_cors import CORS
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import blueprints
from blueprints.auth import auth_bp
from blueprints.bookings import bookings_bp
from blueprints.payments import payments_bp
from blueprints.admin import admin_bp
from blueprints.mechanic import mechanic_bp
from blueprints.vehicles import vehicles_bp
from blueprints.reviews import reviews_bp
from blueprints.notifications import notifications_bp
from blueprints.subscriptions import subscriptions_bp

app = Flask(__name__)

# Configure CORS
CORS(app)

# Register Blueprints
app.register_blueprint(auth_bp)
app.register_blueprint(bookings_bp)
app.register_blueprint(payments_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(mechanic_bp)
app.register_blueprint(vehicles_bp)
app.register_blueprint(reviews_bp)
app.register_blueprint(notifications_bp)
app.register_blueprint(subscriptions_bp)

@app.route("/")
def home():
    return "Vehicle Trouble API is running smoothly!"

@app.errorhandler(404)
def not_found(error):
    return jsonify({"success": False, "message": "Resource not found"}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({"success": False, "message": "An internal server error occurred"}), 500

if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)