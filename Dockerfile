# Use a lightweight Python image
FROM python:3.11-slim

# Set the working directory inside the container
WORKDIR /app

# Copy the requirements file and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code
COPY . .

# Run the Uvicorn server (Internal port is always 8000 for every container)
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]