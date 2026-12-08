# Load Testing Report

## Methodology
We used **Locust** to simulate concurrent users hitting the API. The `locustfile.py` was designed with a 3:1 ratio of valid to invalid requests to ensure the API maintained high throughput while correctly rejecting malformed payloads with a 422 status code.

**Command used:**
```bash
locust -f locustfile.py --headless -u 100 -r 10 --run-time 30s --host http://localhost:8000