import streamlit as st
from fungsi import wajib_login, hitung_sumber, kata_teratas, hitung_kata, hitung_pantauan   
import matplotlib.pyplot as plt
import pandas as pd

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

    kolom3, kolom4 = st.columns(2)

    with kolom3:
        st.write("**Jam terbit berita (WIB)**")
        semua_jam = []
        for b in berita:
            jam = (pd.to_datetime(b["waktu"], unit="s") + pd.Timedelta(hours=7)).hour
            semua_jam.append(jam)
        fig3, ax3 = plt.subplots(figsize=(6, 4))
        ax3.hist(semua_jam, bins=range(0, 25), color=WARNA_1, edgecolor="white")
        ax3.set_xlabel("Jam terbit (WIB)")
        ax3.set_ylabel("Jumlah berita")
        ax3.set_xticks(range(0, 25, 3))
        rapikan(fig3, ax3)
        st.pyplot(fig3)
        st.caption("Dari sini kelihatan jam berapa media paling banyak menerbitkan berita teknologi.")

    with kolom4:
        st.write("**Kata kunci pantauan**")
        teks_kata = st.text_input("Ketik kata kunci, pisahkan dengan koma", "AI, Apple, Google, security")
        file_kata = st.file_uploader("atau unggah file CSV (kolom: keyword)", type=["csv"])

        daftar_kata = []
        for k in teks_kata.split(","):
            if k.strip() != "":
                daftar_kata.append(k.strip())

        if file_kata is not None:
            try:
                df_kata = pd.read_csv(file_kata)
                for k in df_kata["keyword"]:
                    daftar_kata.append(str(k).strip())
            except Exception:
                st.error("File harus CSV dengan kolom bernama keyword.")
    #buang kata yang dobel
    sudah_ada = set()
    kata_unik = []
    for k in daftar_kata:
        if k.lower() not in sudah_ada:
            sudah_ada.add(k.lower())
            kata_unik.append(k)

    st.session_state["pantauan"] = hitung_pantauan(berita, kata_unik)
    if len(kata_unik) > 0:
        fig4, ax4 = plt.subplots(figsize=(6, 3.5))
        ax4.bar(list(st.session_state["pantauan"].keys()),list(st.session_state["pantauan"].values()), color=WARNA_2)
        ax4.set_ylabel("jumlah berita")
        plt.xticks(rotation=30)
        rapikan(fig4,ax4)
        st.pyplot(fig4)

    if st.button("Lanjut: Asisten AI"):
        st.switch_page("pages/3_Asisten_AI.py")