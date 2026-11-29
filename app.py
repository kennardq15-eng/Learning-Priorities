import streamlit as st

st.set_page_config(page_title="Smart Pocket - Streamlit", page_icon="💳", layout="wide")

# Inisialisasi state agar data tersimpan selama sesi berjalan
if "kantong" not in st.session_state:
    st.session_state.kantong = [
        {"nama": "Kebutuhan Pokok", "saldo": 1500000, "target": 2000000},
        {"nama": "Dana Darurat", "saldo": 3000000, "target": 5000000},
        {"nama": "Liburan & Hiburan", "saldo": 500000, "target": 1500000},
    ]

# ==============================================================================
# 1. DEF & FOR & IF-ELSE: Menghitung total saldo seluruh kantong
# ==============================================================================
def hitung_total_saldo(daftar_kantong):
    total = 0
    for item in daftar_kantong:
        if item["saldo"] > 0:
            total += item["saldo"]
        else:
            total += 0
    return total

# ==============================================================================
# 2. REKURSIF: Simulasi pertumbuhan tabungan dengan bunga majemuk tiap bulan
# ==============================================================================
def simulasi_tabungan_rekursif(saldo_awal, bunga_persen, bulan):
    if bulan <= 0:
        return saldo_awal
    else:
        saldo_baru = saldo_awal + (saldo_awal * (bunga_persen / 100))
        return simulasi_tabungan_rekursif(saldo_baru, bunga_persen, bulan - 1)

# ==============================================================================
# 3. GREEDY: Alokasi dana otomatis ke kantong berdasarkan kekurangan terbesar
# ==============================================================================
def alokasi_greedy(dana_masuk, daftar_kantong):
    urutan = sorted(
        daftar_kantong,
        key=lambda k: max(0, k["target"] - k["saldo"]),
        reverse=True
    )
    hasil_alokasi = []
    sisa_dana = dana_masuk

    for k in urutan:
        kekurangan = max(0, k["target"] - k["saldo"])
        if sisa_dana <= 0 or kekurangan == 0:
            continue
        elif sisa_dana >= kekurangan:
            k["saldo"] += kekurangan
            sisa_dana -= kekurangan
            hasil_alokasi.append(f"{k['nama']}: +Rp {kekurangan:,}")
        else:
            k["saldo"] += sisa_dana
            hasil_alokasi.append(f"{k['nama']}: +Rp {sisa_dana:,}")
            sisa_dana = 0

    if sisa_dana > 0:
        daftar_kantong[0]["saldo"] += sisa_dana
        hasil_alokasi.append(f"Sisa masuk ke {daftar_kantong[0]['nama']}: +Rp {sisa_dana:,}")

    return hasil_alokasi

# ==============================================================================
# 4. DINAMIS (Dynamic Programming - 0/1 Knapsack):
#    Memilih kombinasi barang/keinginan optimal sesuai budget kantong
# ==============================================================================
def rekomendasi_belanja_dinamis(budget, daftar_barang):
    kapasitas = budget // 1000
    n = len(daftar_barang)
    dp = [[0 for _ in range(kapasitas + 1)] for _ in range(n + 1)]

    for i in range(1, n + 1):
        nama, harga, prioritas = daftar_barang[i - 1]
        berat = harga // 1000
        for w in range(kapasitas + 1):
            if berat <= w:
                dp[i][w] = max(prioritas + dp[i - 1][w - berat], dp[i - 1][w])
            else:
                dp[i][w] = dp[i - 1][w]

    terpilih = []
    w = kapasitas
    for i in range(n, 0, -1):
        if dp[i][w] != dp[i - 1][w]:
            nama, harga, prioritas = daftar_barang[i - 1]
            terpilih.append(f"{nama} (Rp {harga:,} - Skor Prioritas: {prioritas})")
            w -= harga // 1000

    return dp[n][kapasitas], terpilih

# ==============================================================================
# ANTARMUKA STREAMLIT
# ==============================================================================
st.title("💳 Smart Pocket (Streamlit Web App)")
st.caption("Implementasi Python: if-else, for, def, Greedy, Rekursif, dan Dynamic Programming")

total_saldo = hitung_total_saldo(st.session_state.kantong)
st.metric("Total Seluruh Saldo", f"Rp {total_saldo:,}")

st.subheader("Daftar Kantong Pintar")
cols = st.columns(len(st.session_state.kantong))
for idx, k in enumerate(st.session_state.kantong):
    with cols[idx]:
        st.markdown(f"**{k['nama']}**")
        st.write(f"Saldo: Rp {k['saldo']:,}")
        st.write(f"Target: Rp {k['target']:,}")
        progress = min(1.0, k["saldo"] / k["target"]) if k["target"] > 0 else 1.0
        st.progress(progress)
        if k["saldo"] >= k["target"]:
            st.success("✅ Target Tercapai!")
        else:
            st.info(f"Kurang Rp {k['target'] - k['saldo']:,}")

st.divider()
col1, col2 = st.columns(2)

# Fitur 1: Tambah Kantong
with col1:
    st.subheader("➕ Tambah Kantong Baru (def + if-else + for)")
    with st.form("form_tambah"):
        nama_baru = st.text_input("Nama Kantong (misal: Beli Laptop)")
        saldo_baru = st.number_input("Saldo Awal (Rp)", min_value=0, step=50000)
        target_baru = st.number_input("Target Saldo (Rp)", min_value=1000, step=50000, value=1000000)
        if st.form_submit_button("Buat Kantong"):
            if nama_baru:
                st.session_state.kantong.append({"nama": nama_baru, "saldo": int(saldo_baru), "target": int(target_baru)})
                st.rerun()

# Fitur 2: Algoritma Greedy
with col2:
    st.subheader("⚡ Alokasi Otomatis (Algoritma Greedy)")
    dana_masuk = st.number_input("Jumlah Dana Masuk (Rp)", min_value=1000, step=50000, value=500000)
    if st.button("Alokasikan (Greedy)"):
        hasil = alokasi_greedy(int(dana_masuk), st.session_state.kantong)
        st.success("Berhasil dialokasikan:")
        for h in hasil:
            st.write(f"- {h}")

st.divider()
col3, col4 = st.columns(2)

# Fitur 3: Rekursif
with col3:
    st.subheader("🔄 Simulasi Bunga Tabungan (Rekursif)")
    pilihan_nama = [k["nama"] for k in st.session_state.kantong]
    idx_pilih = st.selectbox("Pilih Kantong", range(len(pilihan_nama)), format_func=lambda i: pilihan_nama[i])
    bunga = st.number_input("Bunga per bulan (%)", min_value=0.0, max_value=100.0, value=2.0, step=0.5)
    bulan = st.number_input("Lama menabung (bulan)", min_value=1, max_value=120, value=6)
    if st.button("Hitung Rekursif"):
        saldo_awal = st.session_state.kantong[idx_pilih]["saldo"]
        hasil_rek = simulasi_tabungan_rekursif(saldo_awal, bunga, int(bulan))
        st.success(f"Estimasi Saldo Akhir: **Rp {hasil_rek:,.0f}**")

# Fitur 4: Dynamic Programming
with col4:
    st.subheader("🧠 Rekomendasi Belanja Optimal (Dinamis)")
    budget = st.number_input("Masukkan Budget (Rp)", min_value=50000, step=50000, value=500000)
    daftar_kebutuhan = [
        ("Bayar Listrik & Air", 250000, 10),
        ("Paket Internet", 100000, 8),
        ("Belanja Mingguan", 200000, 9),
        ("Nonton Bioskop", 100000, 3),
        ("Beli Buku Kuliah", 150000, 7),
    ]
    if st.button("Cari Kombinasi Optimal"):
        skor, terpilih = rekomendasi_belanja_dinamis(int(budget), daftar_kebutuhan)
        st.success(f"Total Skor Prioritas Optimal: **{skor}**")
        for b in terpilih:
            st.write(f"- {b}")
