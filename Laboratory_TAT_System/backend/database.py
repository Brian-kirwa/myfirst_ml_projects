import sqlite3
import json
from pathlib import Path
from datetime import datetime


DATABASE_PATH = Path(__file__).parent / "laboratory_predictions.db"


def get_connection():
    return sqlite3.connect(DATABASE_PATH)


def initialize_database():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sample_data TEXT NOT NULL,
            predicted_tat REAL NOT NULL,
            prediction_date TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()


def save_prediction(sample_data, predicted_tat):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO predictions (
            sample_data,
            predicted_tat,
            prediction_date
        )
        VALUES (?, ?, ?)
    """, (
        json.dumps(sample_data),
        predicted_tat,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))

    connection.commit()
    connection.close()


def get_all_predictions():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, sample_data, predicted_tat, prediction_date
        FROM predictions
        ORDER BY id DESC
    """)

    records = cursor.fetchall()
    connection.close()

    predictions = []

    for record in records:
        predictions.append({
            "id": record[0],
            "sample_data": json.loads(record[1]),
            "predicted_tat": record[2],
            "prediction_date": record[3]
        })

    return predictions
def get_prediction_stats():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            COUNT(*),
            AVG(predicted_tat),
            MIN(predicted_tat),
            MAX(predicted_tat)
        FROM predictions
    """)

    result = cursor.fetchone()
    connection.close()

    return {
        "total_predictions": result[0],
        "average_tat": round(result[1], 2) if result[1] is not None else 0,
        "fastest_tat": round(result[2], 2) if result[2] is not None else 0,
        "slowest_tat": round(result[3], 2) if result[3] is not None else 0
    }