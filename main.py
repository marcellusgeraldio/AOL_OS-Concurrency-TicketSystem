import asyncio
import time
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from prometheus_fastapi_instrumentator import Instrumentator

app = FastAPI()

# --- MONITORING SETUP ---
instrumentator = Instrumentator().instrument(app).expose(app)

# --- SHARED RESOURCE ---
TICKET_INVENTORY = 100
INITIAL_INVENTORY = 100
async_lock = asyncio.Lock()

# --- FRONTEND SEDERHANA  ---
html_content = """
<!DOCTYPE html>
<html>
<head>
    <title>Simulasi Tiket Konser OS</title>
    <style>
        body { font-family: 'Segoe UI', sans-serif; background-color: #f0f2f5; display: flex; justify-content: center; align-items: center; height: 100vh; margin: 0; }
        .card { background: white; padding: 2rem; border-radius: 15px; box-shadow: 0 4px 15px rgba(0,0,0,0.1); text-align: center; width: 350px; }
        h1 { color: #333; font-size: 24px; margin-bottom: 10px; }
        .stock-box { font-size: 80px; font-weight: bold; color: #2c3e50; margin: 20px 0; }
        .btn { display: block; width: 100%; padding: 15px; margin: 10px 0; border: none; border-radius: 8px; font-size: 16px; cursor: pointer; transition: 0.3s; color: white; font-weight: bold; }
        .btn-danger { background-color: #e74c3c; }
        .btn-danger:hover { background-color: #c0392b; }
        .btn-success { background-color: #27ae60; }
        .btn-success:hover { background-color: #2ecc71; }
        .btn-reset { background-color: #f39c12; }
        .status { margin-top: 15px; color: #7f8c8d; font-size: 14px; min-height: 20px;}
        .minus { color: red; }
    </style>
</head>
<body>
    <div class="card">
        <h1>📦 Live Inventory</h1>
        <div id="stock" class="stock-box">...</div>
        <div id="status" class="status">Menunggu data...</div>
        
        <button onclick="buy('a')" class="btn btn-danger">🔥 Beli (Versi A - Unsafe)</button>
        <button onclick="buy('b')" class="btn btn-success">🔒 Beli (Versi B - Safe)</button>
        <button onclick="resetStock()" class="btn btn-reset">🔄 Reset Stok</button>
    </div>

    <script>
        // Fungsi update stok setiap 0.5 detik
        async function updateStock() {
            try {
                let response = await fetch('/inventory');
                let data = await response.json();
                let stockElement = document.getElementById('stock');
                
                stockElement.innerText = data.stock;
                
                // Ubah warna jadi merah kalau minus (Bukti Race Condition)
                if (data.stock < 0) {
                    stockElement.classList.add('minus');
                } else {
                    stockElement.classList.remove('minus');
                }
            } catch (e) { console.log(e); }
        }

        // Fungsi beli tiket
        async function buy(version) {
            let endpoint = version === 'a' ? '/buy/version-a' : '/buy/version-b';
            let statusEl = document.getElementById('status');
            statusEl.innerText = "Memproses pembelian...";
            
            try {
                let response = await fetch(endpoint, { method: 'POST' });
                let data = await response.json();
                statusEl.innerText = data.message || "Sisa: " + data.remaining + " (" + data.version + ")";
                updateStock(); // Langsung update angka
            } catch (e) {
                statusEl.innerText = "Error koneksi";
            }
        }

        async function resetStock() {
            await fetch('/reset', { method: 'POST' });
            updateStock();
            document.getElementById('status').innerText = "Stok di-reset ke 100";
        }

        // Jalankan update otomatis
        setInterval(updateStock, 500);
        updateStock();
    </script>
</body>
</html>
"""

# Endpoint Root (Halaman Utama)
@app.get("/", response_class=HTMLResponse)
async def read_root():
    return html_content

@app.post("/reset")
def reset_inventory():
    global TICKET_INVENTORY
    TICKET_INVENTORY = INITIAL_INVENTORY
    return {"message": "Inventory reset", "stock": TICKET_INVENTORY}

# --- VERSION A: BASELINE (RACE CONDITION) ---
@app.post("/buy/version-a")
def buy_ticket_unsafe():
    global TICKET_INVENTORY
    if TICKET_INVENTORY > 0:
        time.sleep(0.1) # Jeda untuk memicu race condition
        TICKET_INVENTORY -= 1
        return {"status": "success", "remaining": TICKET_INVENTORY, "version": "A (Unsafe)"}
    return {"status": "failed", "message": "Sold out", "version": "A (Unsafe)"}

# --- VERSION B: OPTIMIZED (THREAD SAFE) ---
@app.post("/buy/version-b")
async def buy_ticket_safe():
    global TICKET_INVENTORY
    async with async_lock:
        if TICKET_INVENTORY > 0:
            await asyncio.sleep(0.1)
            TICKET_INVENTORY -= 1
            return {"status": "success", "remaining": TICKET_INVENTORY, "version": "B (Safe)"}
    return {"status": "failed", "message": "Sold out", "version": "B (Safe)"}

@app.get("/inventory")
def get_inventory():
    return {"stock": TICKET_INVENTORY}