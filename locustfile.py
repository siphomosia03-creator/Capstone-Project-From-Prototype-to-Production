from locust import HttpUser, task, between
import random

class ModelLoadUser(HttpUser):
    wait_time = between(0.1, 0.5)

    @task(3) # 75% of the time, send valid data
    def valid_prediction(self):
        payload = {
            "amount_log": round(random.uniform(1.0, 8.0), 2),
            "time_since_last_login": round(random.uniform(0, 30), 2),
            "is_new_account": random.choice([0, 1]),
            "risk_multiplier": round(random.uniform(0.0, 2.0), 2)
        }
        with self.client.post("/predict", json=payload, catch_response=True) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Unexpected status: {response.status_code}")

    @task(1) # 25% of the time, test error handling
    def invalid_prediction(self):
        # Missing required fields and wrong data types
        payload = {
            "amount_log": "not_a_number",
            "time_since_last_login": -5  # Invalid (must be >= 0)
        }
        with self.client.post("/predict", json=payload, catch_response=True) as response:
            if response.status_code == 422:
                response.success() # We EXPECT it to fail validation
            else:
                response.failure(f"Should have been 422, got: {response.status_code}")