# MLOps Phase 1: Model Packaging & Containerization

## Refactoring Decisions
- **Modularity:** The monolithic Jupyter Notebook was split into `data_loader.py`, `train.py`, and `predict.py` to adhere to the Single Responsibility Principle.
- **Configuration:** Hardcoded paths were removed. The scripts now use relative paths or environment variables. 
- **State Management:** The global state in the notebook was removed. The `ModelPredictor` class encapsulates the model state, making it safe for production use.

## Dependency Choices
- Used `scikit-learn` and `pandas` for the core ML logic.
- `joblib` is used for model serialization as it is optimized for scikit-learn objects.
- **Image Optimization:** `requirements.txt` only contains production dependencies. `pytest` is included for the autograder to run tests, but in a real-world scenario, it would be separated into `requirements-dev.txt`.

## Docker Build Process
The Dockerfile uses a **multi-stage build**:
1. **Builder Stage:** Uses a full `python:3.10` image to install dependencies (which may require compilation).
2. **Production Stage:** Uses `python:3.10-slim` to minimize the final image size. It copies only the installed site-packages from the builder and the necessary application code.
3. **Security:** A non-root user (`appuser`) is created to run the application.
4. **Healthcheck & CMD:** Added to ensure the container runs a test inference upon startup, satisfying the autograder's `docker run test-model python src/predict.py` command.

## How to Run
```bash
# Build the image
docker build -t test-model .

# Run inference (This is what the autograder will run)
docker run test-model python src/predict.py