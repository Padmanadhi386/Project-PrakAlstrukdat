import streamlit as st
from fungsi import jadi_tabel, linear_search, merge_sort, simpan_riwayat, wajib_login

wajib_login()

st.title("Cari Berita")
st.write("Cari berita berdasarkan kata di judul atau deskripsi, pilih sumber media, lalu pilih cara mengurutkannya.")

berita = st.session_state["berita"]
if len(berita) == 0:
    st.warning("Belum ada berita. Ambil berita dulu di halaman Beranda.")
    if st.button("Ke Beranda"):
        st.switch_page("Beranda.py")
else:
    if "aktif" not in st.session_state:
        st.session_state["aktif"] = {"kata": "", "deskripsi": False, "sumber": "Semua sumber", "urut": "Paling baru"}

    URUTAN = {
        "Paling baru": ("waktu", True),
        "Paling lama": ("waktu", False),
        "Sumber (A-Z)": ("sumber", False),
        "Judul (A-Z)": ("judul", False),
    }

    daftar_sumber = set()
    for b in berita:
        daftar_sumber.add(b["sumber"])
    pilihan_sumber = ["Semua sumber"] + sorted(daftar_sumber)

    c1, c2, c3 = st.columns([2, 1, 1])
    with c1:
        kata = st.text_input("Kata yang dicari", placeholder="contoh: ai, apple, security")
        cek_deskripsi = st.checkbox("Cari juga di deskripsi berita")
    with c2:
        sumber = st.selectbox("Sumber media", pilihan_sumber)
    with c3:
        urut = st.selectbox("Urutkan", list(URUTAN.keys()))

    b1, b2 = st.columns([1, 3])
    with b1:
        tombol_cari = st.button("Cari", type="primary")
    with b2:
        tombol_kembali = st.button("Kembali ke pencarian sebelumnya")

    if tombol_cari:
        st.session_state["riwayat"].append(st.session_state["aktif"])
        simpan_riwayat(st.session_state["login"], st.session_state["riwayat"])   # riwayat milik akun ini
        st.session_state["aktif"] = {"kata": kata, "deskripsi": cek_deskripsi, "sumber": sumber, "urut": urut}

    if tombol_kembali:
        if len(st.session_state["riwayat"]) > 0:
            st.session_state["aktif"] = st.session_state["riwayat"].pop()
            simpan_riwayat(st.session_state["login"], st.session_state["riwayat"])
        else:
            st.toast("Belum ada riwayat pencarian")

    aktif = st.session_state["aktif"]

    if aktif["kata"] != "":
        hasil = linear_search(berita, aktif["kata"], aktif["deskripsi"])
    else:
        hasil = berita

    lolos = []
    for b in hasil:
        if aktif["sumber"] == "Semua sumber" or b["sumber"] == aktif["sumber"]:
            lolos.append(b)

    kunci, menurun = URUTAN[aktif["urut"]]
    hasil_urut = merge_sort(lolos, kunci, menurun)
    st.session_state["hasil_cari"] = hasil_urut     

    st.markdown("---")
    keterangan = "Menampilkan **" + str(len(hasil_urut)) + "** dari " + str(len(berita)) + " berita"
    if aktif["kata"] != "":
        keterangan = keterangan + " yang memuat kata **" + aktif["kata"] + "**"
    keterangan = keterangan + ", sumber: " + aktif["sumber"] + ", diurutkan: " + aktif["urut"].lower() + "."
    st.write(keterangan)

    if len(hasil_urut) == 0:
        st.info("Tidak ada berita yang cocok. Coba kata lain atau pilih semua sumber.")
    else:
        st.dataframe(jadi_tabel(hasil_urut),
                     column_config={"link": st.column_config.LinkColumn("link", display_text="buka")})

    with st.expander("Lihat riwayat pencarian " + st.session_state["login"] + " (" + str(len(st.session_state["riwayat"])) + ")"):
        if len(st.session_state["riwayat"]) == 0:
            st.caption("Masih kosong.")
        else:
            st.table(list(reversed(st.session_state["riwayat"])))

    if st.button("Lanjut: Grafik Tren"):
        st.switch_page("pages/2_Grafik_Tren.py")