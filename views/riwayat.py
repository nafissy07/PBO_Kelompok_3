"""Halaman Riwayat Transaksi: lihat dan cari transaksi sebelumnya."""
import streamlit as st
import streamlit.components.v1 as components

from utils import rupiah
from views.komponen import h, judul, kartu, kosong, tabel_html


def _html_struk(t) -> str:
    """Struk dalam bentuk HTML (satu baris, tanpa baris kosong)."""
    tel = f" ({h(t.telepon)})" if t.telepon else ""
    isi = (f'<div class="struk"><div class="struk-nama">COFFEE ORDER</div>'
           f'<div class="struk-meta">{h(t.id_transaksi)} · {t.waktu:%d %b %Y, %H.%M}</div>'
           f'<div class="struk-meta">Kasir: {h(t.kasir)} · Pelanggan: {h(t.pelanggan)}{tel}</div>'
           f'<div class="struk-garis"></div>')
    for i in t.items:
        isi += (f'<div class="struk-baris"><span>{i.jumlah}× {h(i.nama)}</span>'
                f'<span>{h(rupiah(i.jumlah * i.harga))}</span></div>')
    isi += (f'<div class="struk-garis"></div>'
            f'<div class="struk-baris besar"><span>Total</span><span>{h(rupiah(t.total))}</span></div>'
            f'<div class="struk-baris"><span>Bayar (tunai)</span><span>{h(rupiah(t.uang_bayar))}</span></div>'
            f'<div class="struk-baris"><span>Kembalian</span><span>{h(rupiah(t.kembalian))}</span></div>'
            f'<div class="struk-terima">Terima kasih, selamat menikmati ☕</div></div>')
    return isi


@st.dialog(" ", width="small")
def _dialog_struk(transaksi):
    """Jendela kecil berisi struk saja, dengan tombol Cetak dan Tutup."""
    st.markdown(_html_struk(transaksi), unsafe_allow_html=True)
    cetak, tutup = st.columns(2, gap="small")
    if cetak.button("Cetak", key="struk_cetak"):
        # Cetak hanya isi jendela struk (aturan @media print ada di style.py)
        components.html("<script>window.parent.print();</script>", height=0)
    if tutup.button("Tutup", key="struk_tutup"):
        st.rerun()


def tampilkan(ctrl):
    judul("Riwayat Transaksi", "Cari dan lihat kembali pesanan sebelumnya.")
    with kartu("riwayat"):
        kata = st.text_input("Cari transaksi", key="cari_riwayat",
                             placeholder="Cari ID, pelanggan, atau nama produk...",
                             label_visibility="collapsed")
        data = ctrl.cari_riwayat(kata)
        if not data:
            kosong("Tidak ada transaksi yang cocok 🔍" if kata else "Belum ada transaksi ☕")
            return
        tabel_html(
            ["ID", "Waktu", "Pelanggan", "Item", "Total", "Bayar", "Kembali", "Status"],
            [[t.id_transaksi, t.waktu.strftime("%d %b %Y, %H.%M"), t.pelanggan, t.jumlah_item,
              rupiah(t.total), rupiah(t.uang_bayar), rupiah(t.kembalian), "Lunas"]
             for t in data],
            kolom_lencana=("Status",))

        pilih, aksi = st.columns([4, 1], gap="small", vertical_alignment="bottom")
        pilihan = pilih.selectbox("Lihat struk", [t.id_transaksi for t in data])
        if aksi.button("Lihat Struk", key="lihat_struk", type="primary"):
            _dialog_struk(next(t for t in data if t.id_transaksi == pilihan))