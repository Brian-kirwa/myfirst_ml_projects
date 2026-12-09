from flask import Flask, request, jsonify
from flask_cors import CORS
import joblib
import pandas as pd
from pathlib import Path


from database import (
    initialize_database,
    save_prediction,
    get_all_predictions,
    get_prediction_stats
)
app = Flask(__name__)
CORS(app)

# Load trained model
MODEL_PATH = Path(__file__).parent / "laboratory_tat_model.pkl"
model = joblib.load(MODEL_PATH)

# Features used during model training
FEATURES = [
    "Day_of_Week",
    "Shift",
    "Department",
    "Test_Type",
    "Priority_Level",
    "Sample_Complexity_Score",
    "Transport_Time_Mins",
    "Available_Staff",
    "Staff_Experience_Avg_Yrs",
    "Sample_Workload_Queue",
    "Machine_Capabilities",
    "Machine_Throughput_Per_Hr",
    "Active_Machines_Count",
    "Machine_Downtime_Flag",
    "Repeat_Test_Flag",
    "Reagent_Stock_Status",
    "Collection_Hour",
    "Collection_Month"
]

# Create database table
initialize_database()


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "Laboratory TAT Prediction API is running!"
    })


@app.route("/predict", methods=["POST"])
def predict():

    try:
        data = request.get_json()

        if not data:
            return jsonify({"error": "No input data provided"}), 400

        missing = [feature for feature in FEATURES if feature not in data]

        if missing:
            return jsonify({
                "error": "Missing features",
                "missing_features": missing
            }), 400

        # Arrange input in training order
        input_data = pd.DataFrame(
            [[data[feature] for feature in FEATURES]],
            columns=FEATURES
        )

        # Predict
        prediction = float(model.predict(input_data)[0])

        # Save prediction in SQLite
        save_prediction(data, prediction)

        return jsonify({
            "predicted_tat_minutes": round(prediction, 2),
            "message": "Prediction successful and saved!"
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/history", methods=["GET"])
def history():

    try:
        predictions = get_all_predictions()

        return jsonify({
            "total_predictions": len(predictions),
            "history": predictions
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/stats", methods=["GET"])
def stats():
    return jsonify(get_prediction_stats())


if __name__ == "__main__":
    app.run(debug=True)