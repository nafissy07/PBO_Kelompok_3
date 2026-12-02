"""Halaman Riwayat Transaksi: lihat dan cari transaksi sebelumnya.

Struk ditampilkan sebagai jendela melayang (dialog) berisi struk teks,
lengkap dengan tombol Cetak dan Tutup.
"""
from html import escape

import streamlit as st

from utils import rupiah
from views.komponen import judul

# st.dialog di Streamlit baru, st.experimental_dialog di versi lebih lama.
_dialog = getattr(st, "dialog", None) or getattr(st, "experimental_dialog", None)


# ---------- struk melayang + tombol cetak ----------
def _html_cetak(teks_struk: str) -> str:
    """Tombol Cetak. Saat dicetak, hanya teks struk yang keluar (tombolnya disembunyikan)."""
    return f"""
<style>
  body {{ margin: 0; font-family: 'Segoe UI', Arial, sans-serif; }}
  button {{ width: 100%; height: 40px; border: 0; border-radius: 14px; cursor: pointer;
           background: #EADFCF; color: #6B3F30; font-size: 15px; font-weight: 700; }}
  button:hover {{ background: #dccbb6; }}
  pre {{ display: none; }}
  @media print {{
    button {{ display: none; }}
    pre {{ display: block; width: max-content; max-width: 100%; margin: 0 auto;
          text-align: left; color: #000; font: 13px/1.4 'Courier New', monospace;
          white-space: pre; }}
    @page {{ margin: 12mm; }}
  }}
</style>
<button onclick="window.print()">🖨️ Cetak</button>
<pre>{escape(teks_struk)}</pre>
"""


def _tombol_cetak(teks_struk: str):
    try:
        import streamlit.components.v1 as components
        components.html(_html_cetak(teks_struk), height=46)
    except Exception:            # cadangan kalau komponen tidak tersedia: unduh sebagai teks
        st.download_button("Unduh struk (.txt)", teks_struk, file_name="struk.txt")


def _isi_struk(transaksi):
    teks = transaksi.cetak_struk()
    st.code(teks, language=None)
    cetak, tutup = st.columns(2)
    with cetak:
        _tombol_cetak(teks)
    return tutup.button("Tutup", type="primary", key="tutup_struk")


if _dialog:
    @_dialog("Struk Transaksi")
    def _struk_melayang(transaksi):
        if _isi_struk(transaksi):
            st.rerun()                           # menutup jendela
else:
    def _struk_melayang(transaksi):              # cadangan untuk Streamlit yang sangat lama
        with st.container(border=True):
            _isi_struk(transaksi)


# ---------- tabel riwayat ----------
_KOLOM = [("ID", 10), ("Waktu", 18), ("Pelanggan", 17), ("Item", 8),
          ("Total", 12), ("Bayar", 12), ("Kembali", 12), ("Status", 11)]


def _tabel(data):
    gaya_kepala = ("text-align:left;color:#9A7F70;font-weight:700;font-size:14px;"
                   "padding:12px 8px;border-top:1px solid #E3D6C4;border-bottom:1px solid #E3D6C4;")
    gaya_sel = "padding:14px 8px;font-weight:700;font-size:14px;color:#6B3F30;"
    gaya_garis = "border-top:1px solid #EBDFCF;"
    lencana = ("background:#5F7F55;color:#fff;padding:3px 12px;border-radius:99px;"
               "font-size:11.5px;font-weight:700;")
    kolom = "".join(f"<col style='width:{lebar}%'>" for _, lebar in _KOLOM)
    kepala = "".join(f"<th style='{gaya_kepala}'>{nama}</th>" for nama, _ in _KOLOM)
    baris = []
    for i, t in enumerate(data):
        sel = [escape(str(t.id_transaksi)), f"{t.waktu:%d %b %Y, %H.%M}", escape(t.pelanggan),
               str(t.jumlah_item), rupiah(t.total), rupiah(t.uang_bayar), rupiah(t.kembalian),
               f"<span style='{lencana}'>Lunas</span>"]
        garis = gaya_garis if i else ""
        baris.append("<tr>" + "".join(
            f"<td style='{gaya_sel}{garis}'>{s}</td>" for s in sel) + "</tr>")
    st.markdown(
        "<div style='overflow-x:auto'><table style='width:100%;border-collapse:collapse;"
        f"table-layout:fixed;min-width:760px'><colgroup>{kolom}</colgroup>"
        f"<tr>{kepala}</tr>{''.join(baris)}</table></div>", unsafe_allow_html=True)


def _kolom_sejajar_bawah(rasio):
    """Kolom dengan isi rata bawah (agar tombol sejajar dengan kotak pilihan)."""
    try:
        return st.columns(rasio, vertical_alignment="bottom")
    except TypeError:                            # Streamlit lama tidak punya opsi ini
        return st.columns(rasio)


def tampilkan(ctrl):
    judul("Riwayat Transaksi", "Cari dan lihat kembali pesanan sebelumnya.")
    with st.container(border=True):
        kata = st.text_input("Cari transaksi", key="cari_riwayat",
                             placeholder="Cari ID, pelanggan, atau nama produk...",
                             label_visibility="collapsed")
        data = ctrl.cari_riwayat(kata)
        if not data:
            st.info("Tidak ada transaksi yang cocok 🔍" if kata else "Belum ada transaksi ☕")
            return
        _tabel(data)

        kiri, kanan = _kolom_sejajar_bawah([10, 1.4])
        pilihan = kiri.selectbox("Lihat struk", [t.id_transaksi for t in data])
        if kanan.button("Lihat Struk", type="primary"):
            _struk_melayang(next(t for t in data if t.id_transaksi == pilihan))