# ⚡ Energy Optimizer

[![Python](https://img.shields.io/badge/python-3.12-blue.svg)](https://www.python.org/)
[![Poetry](https://img.shields.io/badge/poetry-1.8.6-blueviolet.svg)](https://python-poetry.org/)
[![Ruff](https://img.shields.io/badge/ruff-linted-green)](https://github.com/charliermarsh/ruff)
[![Black](https://img.shields.io/badge/black-formatted-black)](https://black.readthedocs.io/)
[![MyPy](https://img.shields.io/badge/mypy-typed-blue)](https://mypy.readthedocs.io/)
[![Tests](https://img.shields.io/badge/tests-passing-brightgreen.svg)](#testing)

Energy Optimizer is a FastAPI application that estimates and exposes, through a REST API, the number of kWh of 
“free energy” free solar energy remaining after the battery is fully charged and the average daily 
household consumption is covered.
The app factors in the current battery status alongside the solar forecast for the specific day of the request.

It offers REST API endpoints to add, retrieve, update, and delete battery records, as well as to add and fetch
solar forecasts by date and city.

---

## 🚀 Project Setup

### 1️⃣ Install & Configure Poetry
```bash
curl -sSL https://install.python-poetry.org | python3 -
poetry config virtualenvs.in-project true
```

### 2️⃣ Install Dependencies
```bash
poetry install
```

### 3️⃣ Activate Virtual Environment
- **Terminal**:
```bash
. .venv/bin/activate
```
- **PyCharm**: Automatically detects the Poetry environment on project load.

### 4️⃣ Run the Application
- **Terminal**:
```bash
poetry run uvicorn app.main:app --reload
```
- **PyCharm**:
Select the Poetry environment via `Python: Select Interpreter`.

### 5️⃣ Access API Docs
Open [http://localhost:8000/docs](http://localhost:8000/docs) in your browser.

---

## 🧹 Code Quality

### Run all checks at once:
```bash
poetry run check-all
```

### Or run checks separately:
```bash
# Fix code style & detect errors
poetry run ruff check . --fix

# Sort imports
poetry run isort app/

# Type checking
poetry run mypy app/
```

---

## 🧪 Testing

Run tests with coverage:
```bash
poetry run pytest --cov=app --cov-report=term-missing
```


---

## Notes & Future Improvements
This project primarily serves as a demonstration of building a REST API with FastAPI. 
It is not designed for production use. As such, the calculation of potential free energy
is a simplified approximation and does not reflect real-world complexities.

Future improvements could include:
- **Database:** Integrate with a real database, such as PostgreSQL, for persistent storage.
- **Testing:** Increase test coverage by adding unittest for all endpoints.
- **Forecast data:** Integrate with real-time weather APIs for more accurate weather forecasting.
- **Authentication:** Add authentication and authorization for API endpoints.  