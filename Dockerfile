# Gunakan image Python yang ringan
FROM python:3.9-slim

# Set folder kerja di dalam container
WORKDIR /app

# Copy daftar library dan install
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy semua kode main.py ke dalam container
COPY . .

# Beri tahu Docker port mana yang dipakai (8000)
EXPOSE 8000

# Perintah untuk menjalankan aplikasi saat container start
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]