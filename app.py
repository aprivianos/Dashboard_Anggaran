import streamlit as st
import pandas as pd
import plotly.express as px

# Konfigurasi Halaman
st.set_page_config(page_title="Dashboard Anggaran", layout="wide")

# Judul Dashboard
st.title("📊 Dashboard Realisasi Anggaran")

# -------------------------------------------------------------
# 1. MEMBACA DATA
# -------------------------------------------------------------
# Menggunakan st.cache_data agar data tidak dibaca ulang setiap kali ada interaksi
@st.cache_data
def load_data():
    # Ganti dengan path file yang sesuai jika diperlukan
    df = pd.read_csv("data_anggaran.csv")
    return df

df = load_data()

# -------------------------------------------------------------
# 2. SIDEBAR & FILTER
# -------------------------------------------------------------
st.sidebar.header("Filter Data")

# Membuat daftar pilihan dengan tambahan opsi "Semua" di awal
list_unit = ["Semua"] + list(df["unit_kerja"].unique())
list_bulan = ["Semua"] + list(df["bulan"].unique())

# st.selectbox untuk filter unit kerja dan bulan
selected_unit = st.sidebar.selectbox("Pilih Unit Kerja", list_unit)
selected_bulan = st.sidebar.selectbox("Pilih Bulan", list_bulan)

# Menerapkan filter ke dataframe
filtered_df = df.copy()

if selected_unit != "Semua":
    filtered_df = filtered_df[filtered_df["unit_kerja"] == selected_unit]

if selected_bulan != "Semua":
    filtered_df = filtered_df[filtered_df["bulan"] == selected_bulan]

# -------------------------------------------------------------
# 3. KPI METRICS
# -------------------------------------------------------------
# Menghitung nilai KPI
total_pagu = filtered_df["pagu_anggaran"].sum()
total_realisasi = filtered_df["realisasi"].sum()

# Menghindari error pembagian dengan nol
if total_pagu > 0:
    rata_rata_persen = (total_realisasi / total_pagu) * 100
else:
    rata_rata_persen = 0.0

# Menampilkan KPI menggunakan 3 kolom
col1, col2, col3 = st.columns(3)

col1.metric("Total Pagu Anggaran", f"Rp {total_pagu:,.0f}".replace(",", "."))
col2.metric("Total Realisasi", f"Rp {total_realisasi:,.0f}".replace(",", "."))
col3.metric("Rata-rata % Realisasi", f"{rata_rata_persen:.2f}%")

st.markdown("---")

# -------------------------------------------------------------
# 4. GRAFIK (CHARTS)
# -------------------------------------------------------------
chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    st.subheader("Realisasi per Unit Kerja")
    # Agregasi data per unit kerja
    df_unit = filtered_df.groupby("unit_kerja")["realisasi"].sum().reset_index()
    
    # Membuat Bar Chart
    fig_bar = px.bar(
        df_unit, 
        x="unit_kerja", 
        y="realisasi", 
        text_auto=".2s", # Menampilkan angka realisasi di atas bar
        labels={"unit_kerja": "Unit Kerja", "realisasi": "Total Realisasi (Rp)"}
    )
    fig_bar.update_traces(textposition="outside")
    st.plotly_chart(fig_bar, use_container_width=True)

with chart_col2:
    st.subheader("Tren Realisasi per Bulan")
    # Agregasi data per bulan
    # sort=False agar urutan bulan mengikuti urutan asli dari file CSV (Jan, Feb, dst)
    df_bulan = filtered_df.groupby("bulan", sort=False)["realisasi"].sum().reset_index()
    
    # Membuat Line Chart
    fig_line = px.line(
        df_bulan, 
        x="bulan", 
        y="realisasi", 
        markers=True, 
        labels={"bulan": "Bulan", "realisasi": "Total Realisasi (Rp)"}
    )
    st.plotly_chart(fig_line, use_container_width=True)

# -------------------------------------------------------------
# (Opsional) Menampilkan Data Tabel
# -------------------------------------------------------------
with st.expander("Lihat Detail Data"):
    st.dataframe(filtered_df, use_container_width=True)