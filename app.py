from flask import Flask, render_template, request

app = Flask(__name__)

#--- 1. DATA VGA (Kriteria) ---
data_vga = [
    # --- HIGH END / ENTHUSIAST (RTX 50 Series & Top Tier) ---
    {"id": "A1",  "nama": "Nvidia RTX 5090",      "harga": 38500000, "vram": 32, "score": 58000, "tdp": 500, "bus": 512}, # The New King
    {"id": "A2",  "nama": "Nvidia RTX 5080",      "harga": 23500000, "vram": 24, "score": 44000, "tdp": 400, "bus": 384}, # New High End
    {"id": "A3",  "nama": "Nvidia RTX 4090",      "harga": 27000000, "vram": 24, "score": 39000, "tdp": 450, "bus": 384}, # Harga Turun (Discontinued stock)
    {"id": "A4",  "nama": "AMD RX 7900 XTX",      "harga": 15500000, "vram": 24, "score": 31000, "tdp": 355, "bus": 384}, # Value Flagship
    
    # --- MID-HIGH RANGE ---
    {"id": "A5",  "nama": "Nvidia RTX 5070",      "harga": 12500000, "vram": 16, "score": 32000, "tdp": 250, "bus": 256}, # Estimasi seri 70 baru
    {"id": "A6",  "nama": "Nvidia RTX 4080 Super","harga": 15000000, "vram": 16, "score": 35000, "tdp": 320, "bus": 256}, # Harga drop
    {"id": "A7",  "nama": "Nvidia RTX 4070 Ti Super", "harga": 11000000, "vram": 16, "score": 28500, "tdp": 285, "bus": 256},
    
    # --- MID RANGE (Sweet Spot 1440p) ---
    {"id": "A8",  "nama": "AMD RX 7800 XT",       "harga": 8200000,  "vram": 16, "score": 24000, "tdp": 263, "bus": 256}, # Best Value Mid
    {"id": "A9",  "nama": "Nvidia RTX 4070",      "harga": 8000000,  "vram": 12, "score": 26000, "tdp": 200, "bus": 192}, # Turun harga
    {"id": "A10", "nama": "Nvidia RTX 4060 Ti",   "harga": 5500000,  "vram": 16, "score": 19500, "tdp": 160, "bus": 128}, # Versi 16GB
    
    # --- BUDGET / ENTRY LEVEL (1080p Gaming) ---
    {"id": "A11", "nama": "Intel Arc A770",       "harga": 4500000,  "vram": 16, "score": 15000, "tdp": 225, "bus": 256}, # Masih relevan karena VRAM besar
    {"id": "A12", "nama": "Nvidia RTX 3060",      "harga": 3800000,  "vram": 12, "score": 17100, "tdp": 170, "bus": 192}, # Legend murah
    {"id": "A13", "nama": "AMD RX 7600",          "harga": 3900000,  "vram": 8,  "score": 16800, "tdp": 165, "bus": 128},
    {"id": "A14", "nama": "Nvidia RTX 3050",      "harga": 2900000,  "vram": 8,  "score": 12800, "tdp": 130, "bus": 128}, # Entry
    {"id": "A15", "nama": "AMD RX 6600",          "harga": 2700000,  "vram": 8,  "score": 14000, "tdp": 132, "bus": 128}, # Paling murah layak pakai
]

@app.route('/')
def index():
    # Tampilkan halaman depan beserta data mentah
    return render_template('index.html', vgas=data_vga)

@app.route('/hitung', methods=['POST'])
def hitung():
    # --- 2. AMBIL BOBOT DARI INPUT USER ---
    # User memasukkan nilai 1-5 untuk prioritas
    w_harga = float(request.form['w_harga'])
    w_vram = float(request.form['w_vram'])
    w_score = float(request.form['w_score'])
    w_tdp = float(request.form['w_tdp'])
    w_bus = float(request.form['w_bus'])

    # Normalisasi Bobot (Agar total = 1)
    total_w = w_harga + w_vram + w_score + w_tdp + w_bus
    bobot = [
        w_harga / total_w, 
        w_vram / total_w, 
        w_score / total_w, 
        w_tdp / total_w, 
        w_bus / total_w
    ]

    # Tentukan Tipe Kriteria (Cost / Benefit)
    # Urutan: Harga(Cost), VRAM(Benefit), Score(Benefit), TDP(Cost), Bus(Benefit)
    tipe = ['cost', 'benefit', 'benefit', 'cost', 'benefit']

    # --- 3. PROSES METODE WP ---
    
    # A. Menentukan Pangkat (Positif/Negatif)
    pangkat = []
    for i in range(len(bobot)):
        if tipe[i] == 'cost':
            pangkat.append(-bobot[i]) # Pangkat negatif
        else:
            pangkat.append(bobot[i])  # Pangkat positif

    # B. Hitung Vektor S
    total_s = 0
    hasil_sementara = []
    
    for vga in data_vga:
        # Rumus: S = C1^P1 * C2^P2 * ...
        s_val = (pow(vga['harga'], pangkat[0]) * pow(vga['vram'], pangkat[1]) * pow(vga['score'], pangkat[2]) * pow(vga['tdp'], pangkat[3]) * pow(vga['bus'], pangkat[4]))
        
        vga_data = vga.copy()
        vga_data['vektor_s'] = s_val
        hasil_sementara.append(vga_data)
        total_s += s_val

    # C. Hitung Vektor V (Preferensi Akhir)
    hasil_akhir = []
    for item in hasil_sementara:
        item['vektor_v'] = item['vektor_s'] / total_s
        hasil_akhir.append(item)

    # D. Ranking (Sort dari V terbesar)
    hasil_sorted = sorted(hasil_akhir, key=lambda x: x['vektor_v'], reverse=True)

    return render_template('result.html', hasil=hasil_sorted)

if __name__ == '__main__':
    app.run(debug=True)