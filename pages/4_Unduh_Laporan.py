import io
import json

import pandas as pd
import streamlit as st
from fpdf import FPDF
from fungsi import hitung_kata, hitung_sumber, jadi_tabel, kata_teratas, merge_sort, wajib_login

wajib_login()


def teks_pdf(teks):
    teks = str(teks)
    ganti = {"‘": "'", "’": "'", "“": '"', "”": '"',
             "–": "-", "—": "-", "…": "..."}
    for lama in ganti:
        teks = teks.replace(lama, ganti[lama])
    return teks.encode("latin-1", "replace").decode("latin-1")


def buat_pdf(df_berita, df_kata, hasil_ai, sumber):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(True, margin=15)

    pdf.set_font("Helvetica", "B", 18)
    pdf.cell(0, 10, "Laporan CETAR", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11)
    pdf.cell(0, 6, "Cek Tren Teknologi Terbaru", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 6, teks_pdf("Sumber data: " + sumber + "  |  Jumlah berita: " + str(len(df_berita))),
             new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    # ringkasan tren dari Gemini (kalau sudah dibuat di halaman Asisten AI)
    if hasil_ai["tren"] is not None:
        tren = hasil_ai["tren"]
        pdf.set_font("Helvetica", "B", 13)
        pdf.cell(0, 8, "Ringkasan Tren (Gemini AI)", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 10)
        pdf.multi_cell(0, 5, teks_pdf(tren.get("ringkasan", "")), new_x="LMARGIN", new_y="NEXT")
        for t in tren.get("tren", []):
            pdf.multi_cell(0, 5, teks_pdf("- " + str(t)), new_x="LMARGIN", new_y="NEXT")
        pdf.multi_cell(0, 5, teks_pdf("Rekomendasi: " + str(tren.get("rekomendasi", "-"))),
                       new_x="LMARGIN", new_y="NEXT")
        pdf.ln(4)

    # tabel kata populer
    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(0, 8, "Kata Populer", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 10)
    with pdf.table(col_widths=(60, 30), width=90, align="LEFT") as tabel:
        tabel.row(["kata", "jumlah"])
        for i in range(len(df_kata)):
            tabel.row([teks_pdf(df_kata.iloc[i]["kata"]), str(df_kata.iloc[i]["jumlah"])])
    pdf.ln(4)

    # tabel daftar berita
    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(0, 8, "Daftar Berita", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 9)
    with pdf.table(col_widths=(8, 100, 40, 24)) as tabel:
        tabel.row(["no", "judul", "sumber", "terbit (WIB)"])
        for i in range(len(df_berita)):
            b = df_berita.iloc[i]
            tabel.row([str(i + 1), teks_pdf(b["judul"]), teks_pdf(b["sumber"]), str(b["terbit (WIB)"])])

    # ringkasan per berita dari antrean (queue) di Asisten AI
    if len(hasil_ai["ringkasan"]) > 0:
        pdf.ln(4)
        pdf.set_font("Helvetica", "B", 13)
        pdf.cell(0, 8, "Ringkasan Berita (Gemini AI)", new_x="LMARGIN", new_y="NEXT")
        for item in hasil_ai["ringkasan"]:
            pdf.set_font("Helvetica", "B", 10)
            pdf.multi_cell(0, 5, teks_pdf(item["judul"]), new_x="LMARGIN", new_y="NEXT")
            pdf.set_font("Helvetica", "", 10)
            pdf.multi_cell(0, 5, teks_pdf(item["ringkasan"]), new_x="LMARGIN", new_y="NEXT")
            pdf.ln(2)

    # penjelasan istilah dari Asisten AI
    if len(hasil_ai["istilah"]) > 0:
        pdf.ln(4)
        pdf.set_font("Helvetica", "B", 13)
        pdf.cell(0, 8, "Penjelasan Istilah (Gemini AI)", new_x="LMARGIN", new_y="NEXT")
        for item in hasil_ai["istilah"]:
            pdf.set_font("Helvetica", "B", 10)
            pdf.multi_cell(0, 5, teks_pdf("Apa itu " + item["istilah"] + "?"), new_x="LMARGIN", new_y="NEXT")
            pdf.set_font("Helvetica", "", 10)
            pdf.multi_cell(0, 5, teks_pdf(item["penjelasan"]), new_x="LMARGIN", new_y="NEXT")
            pdf.ln(2)

    return bytes(pdf.output())


st.title("Unduh Laporan")
st.write("Simpan hasil CETAR ke file PDF, Excel, atau JSON")

berita = st.session_state["berita"]
if len(berita) == 0:
    st.warning("Weitss... Belum ada berita nih. Ambil berita dulu di halaman Beranda yakk...")
    if st.button("Ke Beranda"):
        st.switch_page("Beranda.py")
else:
    # pilih data yang mau diekspor
    ada_hasil_cari = "hasil_cari" in st.session_state and len(st.session_state["hasil_cari"]) > 0
    pilihan_data = ["Semua berita"]
    if ada_hasil_cari:
        pilihan_data.append("Hasil pencarian terakhir")
    jenis_data = st.radio("Data yang diekspor", pilihan_data, horizontal=True)

    if jenis_data == "Hasil pencarian terakhir":
        data = st.session_state["hasil_cari"]
        st.caption("Hasil pencarian terakhir dari halaman Cari Berita (" + str(len(data)) + " berita).")
    else:
        data = merge_sort(berita, "waktu") # paling baru di atas
        st.caption("Semua berita, diurutkan dari yang paling baru (" + str(len(data)) + " berita).")

    # menyiapkan tabel
    df_berita = jadi_tabel(data)
    kata_populer = kata_teratas(hitung_kata(data), 15)
    per_sumber = hitung_sumber(data)
    df_kata = pd.DataFrame(kata_populer)
    df_sumber = pd.DataFrame(per_sumber)
    hasil_ai = st.session_state["hasil_ai"]

    st.dataframe(df_berita)

    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer) as writer:
        df_berita.to_excel(writer, sheet_name="Berita", index=False)
        df_kata.to_excel(writer, sheet_name="Kata Populer", index=False)
        df_sumber.to_excel(writer, sheet_name="Jumlah per Sumber", index=False)

        if hasil_ai["tren"] is not None:
            tren = hasil_ai["tren"]
            daftar_tren = ""
            for t in tren.get("tren", []):
                if daftar_tren != "":
                    daftar_tren = daftar_tren + "; "
                daftar_tren = daftar_tren + str(t)
            baris = [
                {"bagian": "Ringkasan", "isi": str(tren.get("ringkasan", ""))},
                {"bagian": "Tren utama", "isi": daftar_tren},
                {"bagian": "Rekomendasi", "isi": str(tren.get("rekomendasi", ""))},
            ]
            pd.DataFrame(baris).to_excel(writer, sheet_name="Ringkasan AI", index=False)

        if len(hasil_ai["ringkasan"]) > 0:
            pd.DataFrame(hasil_ai["ringkasan"]).to_excel(writer, sheet_name="Ringkasan Berita", index=False)

        if len(hasil_ai["istilah"]) > 0:
            pd.DataFrame(hasil_ai["istilah"]).to_excel(writer, sheet_name="Penjelasan Istilah", index=False)


    if "pantauan" in st.session_state:
        pantauan = st.session_state["pantauan"]
    else:
        pantauan = {}

    laporan = {
        "aplikasi": "CETAR",
        "sumber": st.session_state["sumber"],
        "data_yang_diekspor": jenis_data,
        "jumlah_berita": len(data),
        "dibuat_oleh": st.session_state["login"],
        "kata_populer": kata_populer,
        "jumlah_per_sumber": per_sumber,
        "kata_kunci_pantauan": pantauan,
        "ringkasan_tren_ai": hasil_ai["tren"],
        "ringkasan_berita_ai": hasil_ai["ringkasan"],
        "penjelasan_istilah_ai": hasil_ai["istilah"],
        "berita": df_berita.to_dict(orient="records"),
    }
    json_bytes = json.dumps(laporan, ensure_ascii=False, indent=2).encode("utf-8")

    pdf_bytes = buat_pdf(df_berita, df_kata, hasil_ai, st.session_state["sumber"])

    c1, c2, c3 = st.columns(3)
    with c1:
        st.download_button(label="Unduh PDF", data=pdf_bytes, file_name="cetar.pdf",
                           mime="application/pdf", type="primary")
    with c2:
        st.download_button(label="Unduh Excel", data=buffer.getvalue(), file_name="cetar.xlsx",
                           mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    with c3:
        st.download_button(label="Unduh JSON", data=json_bytes, file_name="cetar.json",
                           mime="application/json")

    if hasil_ai["tren"] is None:
        st.info("Tips: buat ringkasan tren di halaman Asisten AI dulu supaya hasil AI ikut masuk ke laporan.")