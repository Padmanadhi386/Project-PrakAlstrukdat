import streamlit as st
from fungsi import siapkan_gemini, wajib_login, hitung_kata, kata_teratas, merge_sort, ringkas_tren, ringkas_berita, jelaskan_istilah, linear_search

wajib_login()

st.title("Asisten AI")
st.write("Gemini membaca data berita yang sudah diolah, lalu menjelaskannya dalam Bahasa Indonesia.")

berita = st.session_state["berita"]
st.write("isi berita:", berita)
model = siapkan_gemini()
hasil_ai = st.session_state["hasil_ai"]

if len(berita) == 0:
    st.warning("Belum ada berita nih. Ambil berita dulu di halaman Beranda yah.")
    if st.button("Ke Beranda"):
        st.switch_page("Beranda.py")
elif model is None:
    st.error("WOEEE API key Gemini belum diisi. Bikin file .streamlit/secrets.toml dulu kocak"
             "GEMINI_API_KEY = \"...\" lalu jalankan ulang aplikasi.")
else:
    urut_waktu = merge_sort(berita, "waktu")

    st.subheader("Ringkasan tren hari ini")
    if st.button("Buat ringkasan tren", type="primary"):
        with st.spinner("Gemini sedang membaca berita..."):
            populer = kata_teratas(hitung_kata(berita), 10)
            hasil_ai["tren"] = ringkas_tren(model, urut_waktu, populer)

    if hasil_ai["tren"] is not None:
        tren = hasil_ai["tren"]
        st.success(tren.get("ringkasan", "-"))
        if len(tren.get("tren", [])) > 0:
            st.write("**Tren utama:**")
            for t in tren["tren"]:
                st.write("- " + str(t))
        st.info("**Rekomendasi bacaan:** " + str(tren.get("rekomendasi", "-")))

    st.markdown("---")


    st.subheader("Ringkas berita satu per satu")
    st.write("Pilih berita, masukkan ke antrean, lalu Gemini meringkas dari yang paling depan "
             "(yang masuk duluan diproses duluan).")
    pilihan = {}
    for b in urut_waktu:
        pilihan[b["judul"]] = b
    dipilih = st.multiselect("Pilih berita", list(pilihan.keys()))

    a1, a2 = st.columns(2)
    with a1:
        if st.button("Masukkan ke antrean"):
            for judul in dipilih:
                sudah_ada = False
                for b in st.session_state["antrean"]:
                    if b["judul"] == judul:
                        sudah_ada = True
                if not sudah_ada:
                    st.session_state["antrean"].append(pilihan[judul])  #enqueue
    with a2:
        tombol_proses = st.button("Ringkas berita paling depan")

    if tombol_proses:
        if len(st.session_state["antrean"]) == 0:
            st.toast("Antrean masih kosong")
        else:
            depan = st.session_state["antrean"][0] 
            with st.spinner("Meringkas: " + depan["judul"]):
                ringkasan = ringkas_berita(model, depan)
            if ringkasan is not None:
                st.session_state["antrean"].pop(0)       #dequeue
                hasil_ai["ringkasan"].insert(0, {"judul": depan["judul"], "ringkasan": ringkasan})

    antrean = st.session_state["antrean"]
    if len(antrean) == 0:
        st.caption("Antrean kosong.")
    else:
        isi = []
        for i in range(len(antrean)):
            isi.append({"urutan": i + 1, "judul": antrean[i]["judul"]})
        st.table(isi)

    for item in hasil_ai["ringkasan"]:
        with st.expander(item["judul"]):
            st.write(item["ringkasan"])

    st.markdown("---")


    st.subheader("Jelaskan istilah teknologi")
    istilah = st.text_input("Istilah yang bikin bingung", placeholder="contoh: LLM, WebAssembly, open source")
    if st.button("Jelaskan"):
        if istilah.strip() == "":
            st.warning("Isi dulu istilahnya.")
        else:
            terkait = linear_search(berita, istilah)
            with st.spinner("Mencari penjelasan..."):
                jawaban = jelaskan_istilah(model, istilah, terkait)
            if jawaban is not None:
                hasil_ai["istilah"].insert(0, {"istilah": istilah, "penjelasan": jawaban})

    for item in hasil_ai["istilah"]:
        with st.expander("Apa itu " + item["istilah"] + "?"):
            st.write(item["penjelasan"])

    if st.button("Lanjut: Unduh Laporan"):
        st.switch_page("pages/4_Unduh_Laporan.py")