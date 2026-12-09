import requests

url = "http://127.0.0.1:5000/predict"

data = {
    "Day_of_Week": "Monday",
    "Shift": "Morning",
    "Department": "Hematology",
    "Test_Type": "CBC",
    "Priority_Level": "Routine",
    "Sample_Complexity_Score": 2,
    "Transport_Time_Mins": 10,
    "Available_Staff": 5,
    "Staff_Experience_Avg_Yrs": 4,
    "Sample_Workload_Queue": 10,
    "Machine_Capabilities": "Hematology",
    "Machine_Throughput_Per_Hr": 30,
    "Active_Machines_Count": 2,
    "Machine_Downtime_Flag": 0,
    "Repeat_Test_Flag": 0,
    "Reagent_Stock_Status": "Available",
    "Collection_Hour": 9,
    "Collection_Month": 12
}

response = requests.post(url, json=data)

print(response.status_code)
print(response.json())