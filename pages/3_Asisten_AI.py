import streamlit as st
from fungsi import siapkan_gemini, wajib_login, hitung_kata, kata_teratas, merge_sort, ringkas_tren

wajib_login()

st.title("Asisten AI")
st.write("Gemini membaca data berita yang sudah diolah, lalu menjelaskannya dalam Bahasa Indonesia.")

berita = st.session_state["berita"]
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
    st.caption("Next fitur -- Coming Soon")