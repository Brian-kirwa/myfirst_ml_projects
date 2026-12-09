from flask import Flask, request, jsonify
from flask_cors import CORS
import joblib
import pandas as pd
from pathlib import Path

app = Flask(__name__)
CORS(app)

# Load the trained machine-learning model
MODEL_PATH = Path(__file__).parent / "laboratory_tat_model.pkl"

model = joblib.load(MODEL_PATH)

# Features required by the model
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

        missing_features = [
            feature for feature in FEATURES if feature not in data
        ]

        if missing_features:
            return jsonify({
                "error": "Missing required features",
                "missing_features": missing_features
            }), 400

        # Arrange input in the exact order used during training
        input_data = pd.DataFrame(
            [[data[feature] for feature in FEATURES]],
            columns=FEATURES
        )

        prediction = model.predict(input_data)[0]

        return jsonify({
            "predicted_tat_minutes": round(float(prediction), 2),
            "message": "Prediction successful"
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True)