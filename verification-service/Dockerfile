FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install -r requirements.txt

# Copy the verification service code
COPY . .

# Expose port 5002
EXPOSE 5002

# Run the verification service
CMD ["python", "certificate_verifier.py"]


