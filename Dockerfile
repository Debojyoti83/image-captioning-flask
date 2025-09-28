# Step 1: Start with an official Python 3.11 base image.
FROM python:3.11-slim

# Step 2: Set the working directory inside the container to /app.
WORKDIR /app

# Step 3: Copy the requirements file and install dependencies.
# This is done in a separate step to leverage Docker's caching.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Step 4: Copy the rest of your application code into the container.
COPY . .

# Step 5: Expose port 8000. Gunicorn will run on this port inside the container.
EXPOSE 8000

# Step 6: Define the command to run when the container starts.
CMD ["gunicorn", "--workers", "1", "--threads", "2", "--timeout", "300", "--bind", "0.0.0.0:8000", "--preload", "run:app"]