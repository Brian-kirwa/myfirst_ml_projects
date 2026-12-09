const form = document.getElementById("predictionForm");
const result = document.getElementById("result");

const numericalFields = [
    "Sample_Complexity_Score",
    "Transport_Time_Mins",
    "Available_Staff",
    "Staff_Experience_Avg_Yrs",
    "Sample_Workload_Queue",
    "Machine_Throughput_Per_Hr",
    "Active_Machines_Count",
    "Machine_Downtime_Flag",
    "Repeat_Test_Flag",
    "Collection_Hour",
    "Collection_Month"
];

const featureOrder = [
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
];

form.addEventListener("submit", async function(event) {

    event.preventDefault();

    const formData = new FormData(form);
    const rawData = Object.fromEntries(formData.entries());

    const data = {};

    featureOrder.forEach(field => {
        data[field] = numericalFields.includes(field)
            ? Number(rawData[field])
            : rawData[field].trim();
    });

    result.textContent = "Predicting...";

    try {

        const response = await fetch(
            "http://127.0.0.1:5000/predict",
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(data)
            }
        );

        const responseData = await response.json();

        if (!response.ok) {
            throw new Error(responseData.error || "Prediction failed");
        }

        result.textContent =
            "Predicted Turnaround Time: " +
            responseData.predicted_tat_minutes +
            " minutes";
loadDashboardStats();
loadHistory();

    } catch (error) {

        result.textContent = "Error: " + error.message;

    }

});
const loadHistoryButton = document.getElementById("loadHistory");
const historyContainer = document.getElementById("history");

loadHistoryButton.addEventListener("click", loadHistory);

async function loadHistory() {

    historyContainer.textContent = "Loading history...";

    try {

        const response = await fetch(
            "http://127.0.0.1:5000/history"
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Could not load history");
        }

        const searchValue = document
            .getElementById("searchHistory")
            .value.toLowerCase();

        const priorityValue = document
            .getElementById("priorityFilter")
            .value;

        const filteredHistory = data.history.filter(item => {

            const department = item.sample_data.Department.toLowerCase();
            const testType = item.sample_data.Test_Type.toLowerCase();
            const priority = item.sample_data.Priority_Level;

            const matchesSearch =
                department.includes(searchValue) ||
                testType.includes(searchValue);

            const matchesPriority =
                priorityValue === "" ||
                priority === priorityValue;

            return matchesSearch && matchesPriority;

        });

        if (filteredHistory.length === 0) {
            historyContainer.textContent = "No matching predictions found.";
            return;
        }

        historyContainer.innerHTML = `
            <p>Showing ${filteredHistory.length} predictions</p>

            <table>
                <thead>
                    <tr>
                        <th>ID</th>
                        <th>Department</th>
                        <th>Test Type</th>
                        <th>Priority</th>
                        <th>Predicted TAT</th>
                        <th>Date</th>
                    </tr>
                </thead>

                <tbody>
                    ${filteredHistory.map(item => `
                        <tr>
                            <td>${item.id}</td>
                            <td>${item.sample_data.Department}</td>
                            <td>${item.sample_data.Test_Type}</td>
                            <td>${item.sample_data.Priority_Level}</td>
                            <td>${Number(item.predicted_tat).toFixed(2)} min</td>
                            <td>${item.prediction_date}</td>
                        </tr>
                    `).join("")}
                </tbody>
            </table>
        `;

    } catch (error) {

        historyContainer.textContent = "Error: " + error.message;

    }
}
async function loadDashboardStats() {

    try {

        const response = await fetch(
            "http://127.0.0.1:5000/stats"
        );

        const stats = await response.json();

        if (!response.ok) {
            throw new Error("Unable to load statistics");
        }

        document.getElementById("totalPredictions").textContent =
            stats.total_predictions;

        document.getElementById("averageTat").textContent =
            stats.average_tat + " min";

        document.getElementById("fastestTat").textContent =
            stats.fastest_tat + " min";

        document.getElementById("slowestTat").textContent =
            stats.slowest_tat + " min";

    } catch (error) {

        console.error("Dashboard statistics error:", error);

    }
}

// Load statistics when the page opens
loadDashboardStats();
document.getElementById("searchHistory")
    .addEventListener("input", loadHistory);

document.getElementById("priorityFilter")
    .addEventListener("change", loadHistory);