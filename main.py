import numpy as np
import pandas as pd


def generate_lab_tat_data(n_samples: int = 5000, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)

    start_time = pd.Timestamp("2026-11-01 06:00:00")
    # Inter-arrival times (minutes) vary by time of day; denser during morning/day shifts
    inter_arrival_mins = rng.exponential(scale=4.5, size=n_samples)
    arrival_times = start_time + pd.to_timedelta(np.cumsum(inter_arrival_mins), unit="m")

    hours = arrival_times.hour
    # Shift staffing: Day (06-14), Evening (14-22), Night (22-06)
    base_techs = np.where(
        (hours >= 6) & (hours < 14),
        rng.integers(5, 9, size=n_samples),
        np.where(
            (hours >= 14) & (hours < 22),
            rng.integers(3, 7, size=n_samples),
            rng.integers(2, 5, size=n_samples),
        ),
    )

    test_catalog = {
        "CBC": ("HEM-01", 120, 12.0, 1.0),
        "CMP": ("CHM-02", 240, 22.0, 1.2),
        "Lipid": ("CHM-02", 240, 18.0, 1.0),
        "HbA1c": ("CHM-01", 180, 25.0, 1.1),
        "Troponin": ("IMM-01", 90, 16.0, 1.0),
        "Culture": ("MIC-01", 40, 180.0, 2.5),
    }
    panels = list(test_catalog.keys())
    panel_probs = [0.28, 0.25, 0.14, 0.12, 0.11, 0.10]
    chosen_panels = rng.choice(panels, size=n_samples, p=panel_probs)

    priorities = rng.choice(
        ["STAT", "Urgent", "Routine"],
        size=n_samples,
        p=[0.15, 0.25, 0.60],
    )

    instrument_ids = np.array([test_catalog[p][0] for p in chosen_panels])
    max_throughput = np.array([test_catalog[p][1] for p in chosen_panels], dtype=float)
    base_run_min = np.array([test_catalog[p][2] for p in chosen_panels], dtype=float)
    prep_factor = np.array([test_catalog[p][3] for p in chosen_panels], dtype=float)

    # Simulate rolling workload and machine queue state
    queue_depth = np.zeros(n_samples, dtype=int)
    arrivals_last_30m = np.zeros(n_samples, dtype=int)
    machine_queue = np.zeros(n_samples, dtype=int)
    machine_status = rng.choice(
        ["Operational", "Degraded", "Calibration"],
        size=n_samples,
        p=[0.90, 0.08, 0.02],
    )

    current_queue = 15
    machine_queues = {inst: 2 for inst in {v[0] for v in test_catalog.values()}}

    for i in range(n_samples):
        # Count arrivals within prior 30 minutes
        window_start = arrival_times[i] - pd.Timedelta(minutes=30)
        left_idx = np.searchsorted(arrival_times[:i], window_start, side="left")
        arrivals_last_30m[i] = i - left_idx

        # Queue decays slightly with staff capacity and grows with recent surge
        drain = max(1, int(base_techs[i] * 0.8 + (arrivals_last_30m[i] < 10) * 3))
        current_queue = max(2, current_queue + rng.integers(-2, 5) - drain + max(0, arrivals_last_30m[i] - 15) // 4)
        queue_depth[i] = current_queue

        inst = instrument_ids[i]
        m_drain = max(1, int(max_throughput[i] / 60.0))
        machine_queues[inst] = max(0, machine_queues[inst] + rng.integers(0, 3) - m_drain)
        machine_queue[i] = machine_queues[inst]

    status_multiplier = np.where(
        machine_status == "Operational",
        1.0,
        np.where(machine_status == "Degraded", 1.55, 2.1),
    )
    priority_multiplier = np.where(
        priorities == "STAT",
        0.55,
        np.where(priorities == "Urgent", 0.80, 1.15),
    )

    # Queue wait + staff bottleneck + machine run/queue time + noise
    staff_wait_min = (queue_depth / np.maximum(base_techs, 1)) * 4.2 * prep_factor
    machine_wait_min = (machine_queue / np.maximum(max_throughput / 60.0, 0.5)) * 1.4
    analytical_min = base_run_min * status_multiplier
    noise_min = rng.lognormal(mean=0.0, sigma=0.18, size=n_samples)

    tat_minutes = np.maximum(
        8.0,
        (staff_wait_min + machine_wait_min + analytical_min) * priority_multiplier * noise_min,
    )

    df = pd.DataFrame({
        "sample_id": [f"SMP-{10000 + i}" for i in range(n_samples)],
        "arrival_timestamp": arrival_times,
        "hour_of_day": hours,
        "test_panel": chosen_panels,
        "priority": priorities,
        "available_techs": base_techs,
        "queue_depth_at_arrival": queue_depth,
        "arrivals_last_30m": arrivals_last_30m,
        "instrument_id": instrument_ids,
        "max_throughput_per_hr": max_throughput.astype(int),
        "machine_queue_len": machine_queue,
        "machine_status": machine_status,
        "tat_minutes": np.round(tat_minutes, 2),
    })
    return df


if __name__ == "__main__":
    dataset = generate_lab_tat_data(n_samples=5000)
    dataset.to_csv("synthetic_lab_tat.csv", index=False)
    print(dataset.head())