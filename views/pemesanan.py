"""Halaman Pemesanan: pilih produk, atur jumlah, lalu bayar."""
import streamlit as st

from models.menu import Menu
from utils import rupiah
from views.komponen import LEBAR_PENUH, judul


# ---------- callback tombol (dijalankan sebelum halaman digambar ulang) ----------
def _tambah(menu):
    st.session_state.pesanan.tambah_item(menu)


def _ubah_jumlah(menu, selisih):
    pesanan = st.session_state.pesanan
    for item in pesanan.daftar_item:
        if item.menu.id == menu.id:
            pesanan.ubah_jumlah(menu, item.jumlah + selisih)   # <= 0 berarti terhapus
            return


def _hapus(menu):
    st.session_state.pesanan.hapus_item(menu)


def _set_uang(nilai):
    st.session_state.uang_bayar = int(nilai)


def _tutup_struk():
    st.session_state.struk = None


def _bayar(ctrl):
    ss = st.session_state
    try:
        transaksi = ctrl.bayar(ss.pesanan, ss.get("uang_bayar", 0),
                               ss.get("nama_pelanggan", ""), ss.get("telepon", ""))
    except ValueError as e:                     # uang kurang / pesanan kosong
        ss.error_bayar = str(e)
        return
    ss.error_bayar = None
    ss.struk = transaksi
    ss.pesanan = ctrl.pesanan_baru()            # mulai pesanan baru
    ss.uang_bayar = 0
    ss.nama_pelanggan = ""
    ss.telepon = ""


# ---------- tampilan ----------
def _katalog(ctrl):
    """Daftar produk berbentuk baris, sama seperti halaman Manajemen Menu (tanpa ikon)."""
    with st.container(border=True):
        st.markdown("### Daftar Produk")
        kata = st.text_input("Cari produk", placeholder="Cari produk...",
                             label_visibility="collapsed", key="cari_produk")
        kategori = st.radio("Kategori", ["Semua", *Menu.daftar_kategori()],
                            horizontal=True, label_visibility="collapsed", key="kategori")
        daftar = ctrl.daftar_menu(kategori, kata)
        if not daftar:
            st.info("Produk tidak ditemukan")
            return

        lebar = [3, 2, 2, 2, 2]
        kepala = st.columns(lebar)
        for kolom, teks in zip(kepala, ["Nama produk", "Kategori", "Jenis", "Harga", ""]):
            kolom.markdown(f"**{teks}**" if teks else "")
        for menu in daftar:
            nama, kat, jenis, harga, aksi = st.columns(lebar)
            nama.write(menu.nama)
            kat.write(menu.kategori)
            jenis.write(menu.jenis)
            harga.write(rupiah(menu.harga))
            aksi.button("Tambah", key=f"tambah_{menu.id}", on_click=_tambah, args=(menu,),
                        **LEBAR_PENUH)


def _keranjang(ctrl):
    ss = st.session_state
    pesanan = ss.pesanan
    total = pesanan.hitung_total()
    with st.container(border=True):
        st.markdown("### Daftar Pesanan")
        a, b = st.columns(2)
        a.text_input("Nama pelanggan", key="nama_pelanggan", placeholder="Nama pelanggan",
                     label_visibility="collapsed")
        b.text_input("No. telepon", key="telepon", placeholder="No. telepon",
                     label_visibility="collapsed")

        if pesanan.kosong:
            st.caption("Keranjang kosong. Klik produk untuk menambah.")
        for item in pesanan.daftar_item:
            menu = item.menu
            with st.container(border=True):
                nama, subtotal = st.columns([3, 2])
                nama.markdown(f"**{menu.nama}**")
                subtotal.markdown(
                    f"<div style='text-align:right;font-weight:700'>{rupiah(item.hitung_subtotal())}</div>",
                    unsafe_allow_html=True)
                st.caption(f"{rupiah(menu.harga)} per item")
                minus, jumlah, plus, hapus = st.columns([1, 1, 1, 2])
                minus.button("−", key=f"min_{menu.id}", on_click=_ubah_jumlah,
                             args=(menu, -1), **LEBAR_PENUH)
                jumlah.markdown(
                    f"<div style='text-align:center;font-weight:700;padding-top:.45rem'>{item.jumlah}</div>",
                    unsafe_allow_html=True)
                plus.button("+", key=f"plus_{menu.id}", on_click=_ubah_jumlah,
                            args=(menu, 1), **LEBAR_PENUH)
                hapus.button("Hapus", key=f"hapus_{menu.id}", on_click=_hapus,
                             args=(menu,), **LEBAR_PENUH)

        st.markdown(f"### Total: {rupiah(total)}")
        uang = st.number_input("Nominal bayar (Rp)", min_value=0, step=1000, key="uang_bayar")
        c1, c2, c3 = st.columns(3)
        c1.button("Uang pas", on_click=_set_uang, args=(total,), **LEBAR_PENUH)
        c2.button("50.000", on_click=_set_uang, args=(50000,), **LEBAR_PENUH)
        c3.button("100.000", on_click=_set_uang, args=(100000,), **LEBAR_PENUH)

        st.markdown(f"Kembalian: **{rupiah(max(0, uang - total))}**")
        if ss.get("error_bayar"):
            st.error(ss.error_bayar)
        st.button("Proses Bayar", type="primary", on_click=_bayar, args=(ctrl,),
                  disabled=pesanan.kosong or uang < total, **LEBAR_PENUH)


def _struk():
    with st.container(border=True):
        st.success("Transaksi berhasil disimpan ✓")
        st.code(st.session_state.struk.cetak_struk(), language=None)
        st.button("Tutup struk", on_click=_tutup_struk)


def tampilkan(ctrl):
    ss = st.session_state
    if "pesanan" not in ss:
        ss.pesanan = ctrl.pesanan_baru()
    ss.setdefault("struk", None)
    ss.setdefault("error_bayar", None)

    judul("Pemesanan", "Pilih produk, tentukan jumlah, lalu proses pembayaran.")
    if ss.struk is not None:
        _struk()
    kiri, kanan = st.columns([3, 2], gap="large")
    with kiri:
        _katalog(ctrl)
    with kanan:
        _keranjang(ctrl)