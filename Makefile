# Variables
PYTHON := python3
VENV := venv
BIN := $(VENV)/bin

# Set up the virtual environment and install dependencies
setup:
    $(PYTHON) -m venv $(VENV)
    $(BIN)/pip install -r requirements.txt

# Run the FastAPI backend server
run-backend:
    $(BIN)/uvicorn app:app --reload --env-file .env

# Run the Streamlit frontend server
run-frontend:
    $(BIN)/streamlit run frontend.py

# Clean up the generated database and virtual environment
clean:
    rm -rf $(VENV) tasks.db __pydantic__

.DEFAULT:
    @echo "Command not found. Try: make setup, make run-backend, make run-frontend, or make clean"