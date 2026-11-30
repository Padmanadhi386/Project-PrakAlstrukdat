import streamlit as st
from fungsi import wajib_login, hitung_sumber, kata_teratas, hitung_kata
import matplotlib.pyplot as plt

wajib_login()

WARNA_1 = "#3D5A80"
WARNA_2 = "#E07A5F"
LATAR = "#FFFDF8" 

def potong(teks, n=40):
    if len(teks) > n:
        return teks[:n] + "..."
    return teks


def rapikan(fig, ax):
    fig.patch.set_facecolor(LATAR)
    ax.set_facecolor(LATAR)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.tight_layout()

st.title("Grafik Tren")
st.write("Gambaran cepat topik dan berita yang paling ramai dari berita yang sudah diambil.")

berita = st.session_state["berita"]
if len(berita) == 0:
    st.warning("Belum ada berita. Ambil berita dulu di halaman Beranda.")
    if st.button("Ke Beranda"):
        st.switch_page("Beranda.py")
else:
    per_sumber = hitung_sumber(berita)
    populer = kata_teratas(hitung_kata(berita), 10)

    kolom1, kolom2 = st.columns(2)

    with kolom1:
        st.write("**Sumber media dengan berita terbanyak**")
        nama = []
        jumlah_berita = []
        for item in reversed(per_sumber[:10]):     # dibalik supaya yang terbanyak ada di atas
            nama.append(potong(item["sumber"], 30))
            jumlah_berita.append(item["jumlah"])
        fig1, ax1 = plt.subplots(figsize=(6, 4.5))
        ax1.barh(nama, jumlah_berita, color=WARNA_1)
        ax1.set_xlabel("Jumlah berita")
        ax1.tick_params(axis="y", labelsize=8)
        rapikan(fig1, ax1)
        st.pyplot(fig1)

    with kolom2:
        st.write("**Kata yang paling sering muncul di judul**")
        kata = []
        jumlah = []
        for item in reversed(populer):
            kata.append(item["kata"])
            jumlah.append(item["jumlah"])
        fig2, ax2 = plt.subplots(figsize=(6, 4.5))
        ax2.barh(kata, jumlah, color=WARNA_2)
        ax2.set_xlabel("Jumlah kemunculan")
        rapikan(fig2, ax2)
        st.pyplot(fig2)

