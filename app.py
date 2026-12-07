import io
import re
import streamlit as st
import pandas as pd

st.set_page_config(page_title="Profit Shopee Pro", layout="wide")

# --- TEMA WARNA OREN SHOPEE ---
st.markdown(
    """
    <style>
        .shopee-banner {
            background: linear-gradient(90deg, #EE4D2D 0%, #FF7337 100%);
            padding: 18px 24px;
            border-radius: 12px;
            color: #FFFFFF;
            margin-bottom: 20px;
            box-shadow: 0 4px 12px rgba(238, 77, 45, 0.25);
        }
        .shopee-banner h1 {
            color: #FFFFFF !important;
            margin: 0;
            font-size: 1.75rem;
            font-weight: 700;
        }
        .shopee-banner p {
            color: #FFF5F2;
            margin: 4px 0 0 0;
            font-size: 0.95rem;
        }
        .stDownloadButton > button, .stButton > button {
            background-color: #EE4D2D !important;
            color: #FFFFFF !important;
            border: none !important;
            border-radius: 8px !important;
            font-weight: 600 !important;
        }
        .stDownloadButton > button:hover, .stButton > button:hover {
            background-color: #D73211 !important;
            color: #FFFFFF !important;
        }
        .section-title {
            color: #EE4D2D;
            font-size: 1.25rem;
            font-weight: 700;
            border-left: 5px solid #EE4D2D;
            padding-left: 10px;
            margin: 18px 0 10px 0;
        }
        .kpi-card {
            padding: 16px;
            border-radius: 12px;
            border: 1px solid #FFD2C7;
            background-color: #FFF6F4;
            margin-bottom: 10px;
        }
        .kpi-label {
            font-size: 0.85rem;
            font-weight: 600;
            color: #6B7280;
            margin-bottom: 6px;
        }
        .kpi-value {
            font-size: 1.4rem;
            font-weight: 800;
            color: #1F2937;
        }
        .kpi-orange .kpi-value { color: #EE4D2D; }
        .kpi-profit { background-color: #DCFCE7; border: 2px solid #22C55E; }
        .kpi-profit .kpi-label { color: #166534; }
        .kpi-profit .kpi-value { color: #15803D; }
        .kpi-loss { background-color: #FEE2E2; border: 2px solid #EF4444; }
        .kpi-loss .kpi-label { color: #991B1B; }
        .kpi-loss .kpi-value { color: #DC2626; }
        .kpi-badge {
            display: inline-block;
            margin-top: 6px;
            padding: 2px 10px;
            border-radius: 999px;
            font-size: 0.8rem;
            font-weight: 700;
        }
        .badge-green { background-color: #16A34A; color: #FFFFFF; }
        .badge-red { background-color: #DC2626; color: #FFFFFF; }
    </style>
    <div class="shopee-banner">
        <h1>Kalkulator Profit Shopee Pro (Auto Iklan & Variasi)</h1>
        <p>Upload Laporan Pesanan + Laporan Iklan Shopee sekaligus — ribuan produk langsung terhitung otomatis tanpa ketik manual.</p>
    </div>
    """,
    unsafe_allow_html=True,
)


def norm_text(s):
    return re.sub(r"\s+", " ", str(s).strip().lower())


def parse_rupiah(series):
    def clean_val(v):
        s = str(v).strip()
        if not s or s.lower() in ("nan", "none", "-"):
            return 0.0
        s = re.sub(r"[^\d.,-]", "", s)
        if not s:
            return 0.0
        if "." in s and "," in s:
            if s.rfind(",") > s.rfind("."):
                s = s.replace(".", "").replace(",", ".")
            else:
                s = s.replace(",", "")
        elif "." in s:
            parts = s.split(".")
            if len(parts) > 2 or (len(parts) == 2 and len(parts[1]) == 3):
                s = s.replace(".", "")
        elif "," in s:
            parts = s.split(",")
            if len(parts) > 2 or (len(parts) == 2 and len(parts[1]) == 3):
                s = s.replace(",", "")
            else:
                s = s.replace(",", ".")
        try:
            return float(s)
        except ValueError:
            return 0.0

    return series.apply(clean_val)


def cari_kolom(columns, kandidat):
    cols_lower = {str(c).strip().lower(): c for c in columns}
    for k in kandidat:
        if k.lower() in cols_lower:
            return cols_lower[k.lower()]
    for k in kandidat:
        for cl, orig in cols_lower.items():
            if k.lower() in cl:
                return orig
    return None


def cari_kolom_biaya_iklan(columns):
    cols_lower = {str(c).strip().lower(): c for c in columns}
    for k in ["biaya", "pengeluaran", "total biaya", "biaya iklan", "expense"]:
        if k in cols_lower:
            return cols_lower[k]
    larangan = [
        "per", "klik", "konversi", "persentase", "%",
        "cpc", "cir", "acos", "roas", "efektif", "modal",
    ]
    for cl, orig in cols_lower.items():
        if ("biaya" in cl or "expense" in cl or "pengeluaran" in cl) and not any(
            x in cl for x in larangan
        ):
            return orig
    return None


def baca_laporan_iklan(uploaded_ads):
    """Membaca file export Iklan Shopee (.csv/.xlsx) dan otomatis melewati baris info toko di atas."""
    if uploaded_ads.name.lower().endswith(".csv"):
        raw = uploaded_ads.getvalue()
        try:
            text = raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            text = raw.decode("latin1")
        lines = text.splitlines()
        header_idx = 0
        for i, line in enumerate(lines[:35]):
            low = line.lower()
            if ("biaya" in low or "expense" in low or "pengeluaran" in low) and (
                "nama iklan" in low
                or "nama produk" in low
                or "kode produk" in low
                or "urutan" in low
                or "status" in low
            ):
                header_idx = i
                break
        header_line = lines[header_idx] if lines else ""
        sep = ";" if header_line.count(";") > header_line.count(",") else ","
        df_ads = pd.read_csv(
            io.StringIO("\n".join(lines[header_idx:])), sep=sep, dtype=str
        )
    else:
        raw_df = pd.read_excel(uploaded_ads, header=None, dtype=str)
        header_idx = 0
        for i in range(min(35, len(raw_df))):
            row_txt = " ".join(raw_df.iloc[i].fillna("").astype(str).tolist()).lower()
            if ("biaya" in row_txt or "expense" in row_txt or "pengeluaran" in row_txt) and (
                "nama iklan" in row_txt
                or "nama produk" in row_txt
                or "kode produk" in row_txt
                or "urutan" in row_txt
                or "status" in row_txt
            ):
                header_idx = i
                break
        df_ads = raw_df.iloc[header_idx + 1 :].copy().reset_index(drop=True)
        df_ads.columns = [str(c).strip() for c in raw_df.iloc[header_idx].tolist()]

    df_ads.columns = [str(c).strip() for c in df_ads.columns]
    return df_ads


def warna_profit(col):
    styles = []
    for v in col:
        if pd.isna(v):
            styles.append("")
        elif v > 0:
            styles.append("background-color: #DCFCE7; color: #166534; font-weight: 700;")
        elif v < 0:
            styles.append("background-color: #FEE2E2; color: #991B1B; font-weight: 700;")
        else:
            styles.append("color: #6B7280;")
    return styles


# --- SIDEBAR ---
with st.sidebar:
    st.markdown(
        "<h2 style='color:#EE4D2D; margin-top:0;'>Pengaturan Biaya Shopee</h2>",
        unsafe_allow_html=True,
    )
    biaya_proses = st.number_input(
        "Biaya Proses per Pesanan Selesai (Rp)", min_value=0, value=1250, step=50
    )
    persen_admin = st.number_input(
        "Biaya Admin Shopee (%)", min_value=0.0, max_value=100.0, value=10.0, step=0.5
    )
    persen_gox = st.number_input(
        "Biaya GOX / Gratis Ongkir Xtra (%)",
        min_value=0.0,
        max_value=100.0,
        value=9.0,
        step=0.5,
    )
    persen_affiliate = st.number_input(
        "Biaya Affiliate Shopee (%)",
        min_value=0.0,
        max_value=100.0,
        value=0.0,
        step=0.5,
        help="Komisi Shopee Affiliate (% dari omzet). Isi 0 jika tidak menggunakan affiliate.",
    )
    persen_pajak = st.number_input(
        "Pajak Shopee / PPh 22 (%)",
        min_value=0.0,
        max_value=100.0,
        value=0.5,
        step=0.1,
        help="Pajak marketplace yang dipotong Shopee (default 0,5% PPh 22 dari omzet). Ubah ke 0 jika tidak terkena potongan.",
    )

    st.divider()
    st.markdown(
        "<h3 style='color:#EE4D2D; margin-top:0;'>Tampilan Produk</h3>",
        unsafe_allow_html=True,
    )
    pisah_variasi = st.checkbox(
        "Pisahkan per Variasi (STD, Jumbo, dll)",
        value=True,
        help="Centang agar tiap variasi produk tampil terpisah dan bisa diisi HPP berbeda.",
    )
    masukkan_iklan_boncos = st.checkbox(
        "Potong iklan produk 0 penjualan dari Total Profit",
        value=True,
        help="Jika ada iklan berjalan tapi belum menghasilkan pesanan selesai, biayanya tetap dihitung ke Total Profit agar akurat.",
    )

    st.divider()
    st.markdown(
        "<h3 style='color:#EE4D2D; margin-top:0;'>Master HPP (.xlsx / .csv)</h3>",
        unsafe_allow_html=True,
    )
    st.caption(
        "Upload file Master HPP yang sudah kamu isi di Excel agar HPP ribuan produk langsung terisi otomatis."
    )
    file_hpp = st.file_uploader(
        "Upload Master HPP (.xlsx atau .csv)", type=["xlsx", "csv"]
    )

# --- AREA UPLOAD 2 FILE UTAMA ---
u1, u2 = st.columns(2)
with u1:
    uploaded_file = st.file_uploader(
        "1. Upload Laporan Pesanan Shopee (Order.completed....xlsx)",
        type=["xlsx", "csv"],
        help="Menu Shopee Seller Centre -> Pesanan Saya -> Selesai -> Export",
    )
with u2:
    uploaded_ads = st.file_uploader(
        "2. Upload Laporan Iklan Shopee (.csv / .xlsx) — Otomatis isi iklan!",
        type=["csv", "xlsx"],
        help="Menu Shopee Seller Centre -> Iklan Shopee -> Pilih Tanggal Sama -> Ekspor Data",
    )

if uploaded_file:
    if uploaded_file.name.lower().endswith(".csv"):
        df = pd.read_csv(uploaded_file, dtype=str)
    else:
        excel_file = pd.ExcelFile(uploaded_file)
        sheet = st.selectbox("Pilih Sheet Laporan Pesanan:", excel_file.sheet_names)
        header_row = st.number_input(
            "Baris judul kolom Pesanan (biarkan 0 untuk Order.completed):",
            min_value=0,
            value=0,
        )
        df = pd.read_excel(uploaded_file, sheet_name=sheet, header=header_row, dtype=str)

    df.columns = [str(c).strip() for c in df.columns]
    cols = list(df.columns)

    def_order = cari_kolom(cols, ["No. Pesanan", "Order ID", "ID Pesanan"])
    def_status = cari_kolom(cols, ["Status Pesanan", "Order Status"])
    def_produk = cari_kolom(cols, ["Nama Produk", "Product Name"])
    def_variasi = cari_kolom(cols, ["Nama Variasi", "Variation Name", "Variasi"])
    def_qty = cari_kolom(cols, ["Jumlah", "Quantity", "Qty"])
    def_omzet = cari_kolom(
        cols,
        [
            "Total Harga Produk",
            "Subtotal Pesanan",
            "Harga Setelah Diskon",
            "Subtotal",
            "Total Pembayaran",
        ],
    )

    if not def_produk or not def_qty or not def_omzet:
        st.error(
            "File #1 bukan Laporan Pesanan Shopee (kolom 'Nama Produk', 'Jumlah', atau 'Total Harga Produk' tidak ditemukan). "
            "Download dari: Pesanan Saya -> tab Selesai -> Export."
        )
        st.stop()

    with st.expander("Sesuaikan Nama Kolom Pesanan (Opsional)"):
        c1, c2 = st.columns(2)
        kolom_order = c1.selectbox(
            "Kolom No. Pesanan:", cols, index=cols.index(def_order) if def_order else 0
        )
        kolom_produk = c2.selectbox(
            "Kolom Nama Produk:", cols, index=cols.index(def_produk)
        )
        kolom_variasi = (
            c1.selectbox("Kolom Nama Variasi:", cols, index=cols.index(def_variasi))
            if def_variasi
            else None
        )
        kolom_qty = c2.selectbox(
            "Kolom Jumlah Terjual (Qty):", cols, index=cols.index(def_qty)
        )
        kolom_omzet = c1.selectbox(
            "Kolom Total Harga Produk / Omzet:", cols, index=cols.index(def_omzet)
        )
        filter_selesai = st.checkbox(
            "Hitung hanya pesanan berstatus 'Selesai'", value=True
        )
        kolom_status = (
            st.selectbox("Kolom Status Pesanan:", cols, index=cols.index(def_status))
            if def_status
            else None
        )

    data = df.copy()
    if filter_selesai and kolom_status:
        status_str = data[kolom_status].astype(str).str.lower()
        if status_str.str.contains("selesai|completed").any():
            data = data[status_str.str.contains("selesai|completed")].copy()

    if data.empty:
        st.warning("Tidak ada pesanan berstatus 'Selesai' di file ini.")
        st.stop()

    data["_qty"] = parse_rupiah(data[kolom_qty])
    data["_omzet"] = parse_rupiah(data[kolom_omzet])
    data["_order"] = data[kolom_order].astype(str).str.strip()
    data["_produk"] = data[kolom_produk].fillna("Tanpa Nama").astype(str).str.strip()

    total_qty_cek = data["_qty"].sum()
    rata2_harga = (data["_omzet"].sum() / total_qty_cek) if total_qty_cek > 0 else 0
    auto_kali_1000 = 0 < rata2_harga < 500

    with st.sidebar:
        st.divider()
        kali_seribu = st.checkbox(
            "Koreksi harga kurang 000 (x1.000)",
            value=auto_kali_1000,
            help="Otomatis aktif jika Excel Shopee membaca Rp 10.000 menjadi 10.",
        )

    if kali_seribu:
        data["_omzet"] = data["_omzet"] * 1000.0

    jumlah_baris_per_order = data.groupby("_order")["_order"].transform("count")
    data["_biaya_proses"] = biaya_proses / jumlah_baris_per_order

    pakai_variasi = pisah_variasi and (kolom_variasi is not None)
    if pakai_variasi:
        data["_variasi"] = (
            data[kolom_variasi]
            .fillna("-")
            .astype(str)
            .str.strip()
            .replace({"": "-", "nan": "-", "None": "-"})
        )
        group_cols = ["_produk", "_variasi"]
    else:
        group_cols = ["_produk"]

    ringkas = (
        data.groupby(group_cols, as_index=False)
        .agg(
            Terjual=("_qty", "sum"),
            Pesanan=("_order", "nunique"),
            Omzet_Rp=("_omzet", "sum"),
            Biaya_Proses_Rp=("_biaya_proses", "sum"),
        )
        .sort_values(["_produk", "Omzet_Rp"], ascending=[True, False])
        .reset_index(drop=True)
        .rename(
            columns={
                "_produk": "Nama Produk",
                "_variasi": "Variasi",
                "Omzet_Rp": "Omzet (Rp)",
                "Biaya_Proses_Rp": "Biaya Proses (Rp)",
            }
        )
    )

    ringkas["HPP / Pcs (Rp)"] = 0.0
    ringkas["Iklan (%)"] = 0.0

    # --- MUAT MASTER HPP (JIKA DI-UPLOAD) ---
    if file_hpp is not None:
        try:
            if file_hpp.name.lower().endswith(".csv"):
                df_hpp = pd.read_csv(file_hpp)
            else:
                df_hpp = pd.read_excel(file_hpp)

            col_p = cari_kolom(df_hpp.columns, ["Nama Produk", "Produk"])
            col_v = cari_kolom(df_hpp.columns, ["Variasi", "Nama Variasi"])
            col_h = cari_kolom(
                df_hpp.columns, ["HPP / Pcs (Rp)", "HPP per Pcs (Rp)", "HPP"]
            )
            col_i = cari_kolom(
                df_hpp.columns, ["Iklan (%)", "Biaya Iklan (%)", "Iklan"]
            )

            if col_p and col_h:
                df_hpp["_p"] = df_hpp[col_p].fillna("").astype(str).map(norm_text)
                df_hpp["_h"] = parse_rupiah(df_hpp[col_h])
                df_hpp["_i"] = parse_rupiah(df_hpp[col_i]) if col_i else 0.0

                if pakai_variasi and col_v:
                    df_hpp["_v"] = (
                        df_hpp[col_v]
                        .fillna("-")
                        .astype(str)
                        .map(norm_text)
                        .replace({"": "-", "nan": "-"})
                    )
                    map_hpp = dict(zip(zip(df_hpp["_p"], df_hpp["_v"]), df_hpp["_h"]))
                    map_iklan = dict(zip(zip(df_hpp["_p"], df_hpp["_v"]), df_hpp["_i"]))
                    kunci = list(
                        zip(
                            ringkas["Nama Produk"].map(norm_text),
                            ringkas["Variasi"].map(norm_text),
                        )
                    )
                    ringkas["HPP / Pcs (Rp)"] = [map_hpp.get(k, 0.0) for k in kunci]
                    ringkas["Iklan (%)"] = [map_iklan.get(k, 0.0) for k in kunci]
                else:
                    map_hpp = dict(zip(df_hpp["_p"], df_hpp["_h"]))
                    map_iklan = dict(zip(df_hpp["_p"], df_hpp["_i"]))
                    ringkas["HPP / Pcs (Rp)"] = (
                        ringkas["Nama Produk"].map(norm_text).map(map_hpp).fillna(0.0)
                    )
                    ringkas["Iklan (%)"] = (
                        ringkas["Nama Produk"].map(norm_text).map(map_iklan).fillna(0.0)
                    )
                st.success("Master HPP berhasil dimuat otomatis!")
        except Exception as e:
            st.error(f"Gagal membaca Master HPP: {e}")

    # --- BACA & COCOKKAN LAPORAN IKLAN SHOPEE OTOMATIS ---
    total_iklan_boncos = 0.0
    df_iklan_boncos = pd.DataFrame()
    iklan_otomatis_aktif = False

    if uploaded_ads is not None:
        try:
            df_ads = baca_laporan_iklan(uploaded_ads)
            ads_cols = list(df_ads.columns)
            def_ads_nama = cari_kolom(
                ads_cols, ["Nama Iklan", "Nama Produk", "Product Name", "Ad Name"]
            )
            def_ads_biaya = cari_kolom_biaya_iklan(ads_cols)

            if not def_ads_nama or not def_ads_biaya:
                st.error(
                    "Kolom 'Nama Iklan' atau 'Biaya' tidak ditemukan di file Iklan Shopee."
                )
                st.write("Kolom yang terbaca di file iklan:", ads_cols)
            else:
                with st.expander("Sesuaikan Kolom File Iklan Shopee (Opsional)"):
                    a1, a2 = st.columns(2)
                    kol_ads_nama = a1.selectbox(
                        "Kolom Nama Iklan / Produk:",
                        ads_cols,
                        index=ads_cols.index(def_ads_nama),
                    )
                    kol_ads_biaya = a2.selectbox(
                        "Kolom Biaya Iklan (Rp):",
                        ads_cols,
                        index=ads_cols.index(def_ads_biaya),
                    )

                ads_clean = df_ads[[kol_ads_nama, kol_ads_biaya]].copy()
                ads_clean["_nama_asli"] = (
                    ads_clean[kol_ads_nama].fillna("").astype(str).str.strip()
                )
                ads_clean["_norm"] = ads_clean["_nama_asli"].map(norm_text)
                ads_clean["_biaya"] = parse_rupiah(ads_clean[kol_ads_biaya])

                # Buang baris kosong atau baris 'Total' ringkasan dari Shopee
                ads_clean = ads_clean[
                    (ads_clean["_norm"] != "")
                    & (~ads_clean["_norm"].isin(["total", "ringkasan", "keseluruhan", "jumlah", "-", "nan"]))
                    & (ads_clean["_biaya"] > 0)
                ]

                ads_grouped = (
                    ads_clean.groupby("_norm", as_index=False)
                    .agg(Nama_Iklan=("_nama_asli", "first"), Biaya_Rp=("_biaya", "sum"))
                )
                ads_map = dict(zip(ads_grouped["_norm"], ads_grouped["Biaya_Rp"]))

                # Cocokkan ke setiap produk di Laporan Pesanan
                ringkas["_pnorm"] = ringkas["Nama Produk"].map(norm_text)
                omzet_per_produk = ringkas.groupby("_pnorm")["Omzet (Rp)"].transform("sum")

                matched_keys = set()
                produk_biaya_map = {}

                for pnorm in ringkas["_pnorm"].unique():
                    if pnorm in ads_map:
                        produk_biaya_map[pnorm] = ads_map[pnorm]
                        matched_keys.add(pnorm)
                    else:
                        # Cek kecocokan awalan nama (kalau Shopee memotong ujung nama iklan)
                        for akey, abiy in ads_map.items():
                            if akey not in matched_keys and len(akey) >= 15 and len(pnorm) >= 15:
                                if akey.startswith(pnorm[:25]) or pnorm.startswith(akey[:25]):
                                    produk_biaya_map[pnorm] = produk_biaya_map.get(pnorm, 0.0) + abiy
                                    matched_keys.add(akey)

                # Hitung % Iklan otomatis tiap baris (biaya iklan produk dibagi proporsional ke variasi)
                biaya_iklan_per_produk = ringkas["_pnorm"].map(produk_biaya_map).fillna(0.0)
                persen_iklan_auto = []
                for idx in range(len(ringkas)):
                    omz_prod = omzet_per_produk.iloc[idx]
                    b_prod = biaya_iklan_per_produk.iloc[idx]
                    if omz_prod > 0 and b_prod > 0:
                        persen_iklan_auto.append(round((b_prod / omz_prod) * 100.0, 2))
                    else:
                        persen_iklan_auto.append(0.0)

                ringkas["Iklan (%)"] = persen_iklan_auto
                ringkas.drop(columns=["_pnorm"], inplace=True)
                iklan_otomatis_aktif = True

                # Deteksi iklan yang tidak cocok / 0 penjualan selesai (boncos)
                df_iklan_boncos = ads_grouped[~ads_grouped["_norm"].isin(matched_keys)][
                    ["Nama_Iklan", "Biaya_Rp"]
                ].rename(columns={"Nama_Iklan": "Nama Iklan (0 Penjualan / Nama Beda)", "Biaya_Rp": "Biaya Iklan (Rp)"})
                total_iklan_boncos = df_iklan_boncos["Biaya Iklan (Rp)"].sum()

                st.success(
                    f"Laporan Iklan terbaca! {len(matched_keys)} produk cocok otomatis "
                    f"(Total biaya iklan di file: Rp {ads_grouped['Biaya_Rp'].sum():,.0f})."
                )
        except Exception as e:
            st.error(f"Gagal membaca file Iklan Shopee: {e}")

    # --- TABEL 1: EDIT HPP & IKLAN ---
    st.markdown(
        '<div class="section-title">1. Data HPP & Biaya Iklan (%) per Produk / Variasi</div>',
        unsafe_allow_html=True,
    )
    if iklan_otomatis_aktif:
        st.info(
            "Kolom **Iklan (%)** sudah terisi otomatis dari file Laporan Iklan Shopee! "
            "Untuk mengisi HPP ribuan produk dengan cepat, klik **Download Template Master HPP (.xlsx)** di bawah, isi massal di Microsoft Excel (bisa drag/copy-paste), lalu upload ke menu Master HPP di sebelah kiri."
        )
    else:
        st.info(
            "Tips cepat untuk ribuan produk: Upload **Laporan Iklan Shopee** di kotak #2 di atas biar iklan terisi otomatis, "
            "dan klik **Download Template Master HPP (.xlsx)** di bawah untuk mengisi HPP massal di Excel."
        )

    kolom_edit = (
        ["Nama Produk", "Variasi", "Terjual", "Omzet (Rp)", "HPP / Pcs (Rp)", "Iklan (%)"]
        if pakai_variasi
        else ["Nama Produk", "Terjual", "Omzet (Rp)", "HPP / Pcs (Rp)", "Iklan (%)"]
    )
    kolom_terkunci = (
        ["Nama Produk", "Variasi", "Terjual", "Omzet (Rp)"]
        if pakai_variasi
        else ["Nama Produk", "Terjual", "Omzet (Rp)"]
    )

    editor_key = (
        f"editor_{uploaded_file.name}_{file_hpp.name if file_hpp else 'nohpp'}"
        f"_{uploaded_ads.name if uploaded_ads else 'noads'}_{pakai_variasi}_{kali_seribu}"
    )
    edited = st.data_editor(
        ringkas[kolom_edit],
        key=editor_key,
        disabled=kolom_terkunci,
        column_config={
            "Terjual": st.column_config.NumberColumn(format="%d"),
            "Omzet (Rp)": st.column_config.NumberColumn(format="Rp %d"),
            "HPP / Pcs (Rp)": st.column_config.NumberColumn(
                min_value=0, step=500, format="Rp %d"
            ),
            "Iklan (%)": st.column_config.NumberColumn(
                min_value=0.0, max_value=10000.0, step=0.5, format="%.2f%%"
            ),
        },
        use_container_width=True,
        hide_index=True,
    )

    # Tombol download Master HPP format Excel (.xlsx) agar super cepat diisi massal
    kolom_master = (
        ["Nama Produk", "Variasi", "HPP / Pcs (Rp)", "Iklan (%)"]
        if pakai_variasi
        else ["Nama Produk", "HPP / Pcs (Rp)", "Iklan (%)"]
    )
    buf_hpp = io.BytesIO()
    with pd.ExcelWriter(buf_hpp, engine="openpyxl") as writer:
        edited[kolom_master].to_excel(writer, index=False, sheet_name="Master_HPP")
    st.download_button(
        "Download Template / Simpan Master HPP (.xlsx) — Buka di Excel biar cepat isi massal",
        data=buf_hpp.getvalue(),
        file_name="master_hpp_shopee.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )

    # --- HITUNG PROFIT BERSIH ---
    hasil = edited.copy()
    hasil["Biaya Proses (Rp)"] = ringkas["Biaya Proses (Rp)"].values
    hasil["Total HPP (Rp)"] = hasil["Terjual"] * hasil["HPP / Pcs (Rp)"]
    hasil["Biaya Iklan (Rp)"] = hasil["Omzet (Rp)"] * (hasil["Iklan (%)"] / 100.0)
    hasil["Biaya Admin (Rp)"] = hasil["Omzet (Rp)"] * (persen_admin / 100.0)
    hasil["Biaya GOX (Rp)"] = hasil["Omzet (Rp)"] * (persen_gox / 100.0)
    hasil["Biaya Affiliate (Rp)"] = hasil["Omzet (Rp)"] * (persen_affiliate / 100.0)
    hasil["Pajak Shopee (Rp)"] = hasil["Omzet (Rp)"] * (persen_pajak / 100.0)
    hasil["Total Potongan Shopee (Rp)"] = (
        hasil["Biaya Admin (Rp)"]
        + hasil["Biaya GOX (Rp)"]
        + hasil["Biaya Proses (Rp)"]
        + hasil["Biaya Affiliate (Rp)"]
        + hasil["Pajak Shopee (Rp)"]
    )
    hasil["Profit Bersih (Rp)"] = (
        hasil["Omzet (Rp)"]
        - hasil["Total HPP (Rp)"]
        - hasil["Biaya Iklan (Rp)"]
        - hasil["Total Potongan Shopee (Rp)"]
    )
    hasil["Margin (%)"] = hasil.apply(
        lambda r: (r["Profit Bersih (Rp)"] / r["Omzet (Rp)"] * 100)
        if r["Omzet (Rp)"] > 0
        else 0.0,
        axis=1,
    )

    total_pesanan = data["_order"].nunique()
    total_omzet = hasil["Omzet (Rp)"].sum()
    total_hpp = hasil["Total HPP (Rp)"].sum()
    iklan_tambahan = total_iklan_boncos if masukkan_iklan_boncos else 0.0
    total_iklan = hasil["Biaya Iklan (Rp)"].sum() + iklan_tambahan
    total_pot_shopee = hasil["Total Potongan Shopee (Rp)"].sum()
    total_profit = hasil["Profit Bersih (Rp)"].sum() - iklan_tambahan
    total_margin = (total_profit / total_omzet * 100) if total_omzet > 0 else 0.0

    # --- RINGKASAN KPI ---
    st.markdown(
        f'<div class="section-title">2. Ringkasan Total ({total_pesanan:,} Pesanan Selesai)</div>',
        unsafe_allow_html=True,
    )

    profit_class = "kpi-profit" if total_profit >= 0 else "kpi-loss"
    badge_class = "badge-green" if total_profit >= 0 else "badge-red"
    status_label = "UNTUNG" if total_profit >= 0 else "RUGI / MINUS"

    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.markdown(
            f"""
            <div class="kpi-card kpi-orange">
                <div class="kpi-label">Total Omzet</div>
                <div class="kpi-value">Rp {total_omzet:,.0f}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with m2:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">Potongan Shopee (Admin+GOX+Proses+Aff+Pajak)</div>
                <div class="kpi-value">Rp {total_pot_shopee:,.0f}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with m3:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">Total HPP + Semua Iklan</div>
                <div class="kpi-value">Rp {(total_hpp + total_iklan):,.0f}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with m4:
        st.markdown(
            f"""
            <div class="kpi-card {profit_class}">
                <div class="kpi-label">Profit Bersih ({status_label})</div>
                <div class="kpi-value">Rp {total_profit:,.0f}</div>
                <span class="kpi-badge {badge_class}">Margin {total_margin:.1f}%</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    if not df_iklan_boncos.empty:
        with st.expander(
            f"Ada {len(df_iklan_boncos)} Iklan dengan 0 Penjualan / Nama Beda (Total: Rp {total_iklan_boncos:,.0f}) — Klik untuk lihat"
        ):
            st.caption(
                "Biaya iklan ini otomatis ikut mengurangi Total Profit di atas (bisa dimatikan di menu sebelah kiri)."
            )
            st.dataframe(
                df_iklan_boncos.sort_values("Biaya Iklan (Rp)", ascending=False).style.format(
                    {"Biaya Iklan (Rp)": "Rp {:,.0f}"}
                ),
                use_container_width=True,
                hide_index=True,
            )

    # --- TABEL 3: RINCIAN PROFIT ---
    st.markdown(
        '<div class="section-title">3. Rincian Keuntungan per Produk & Variasi</div>',
        unsafe_allow_html=True,
    )
    kolom_tampil = (["Nama Produk", "Variasi"] if pakai_variasi else ["Nama Produk"]) + [
        "Terjual",
        "Omzet (Rp)",
        "Total HPP (Rp)",
        "Iklan (%)",
        "Biaya Iklan (Rp)",
        "Biaya Admin (Rp)",
        "Biaya GOX (Rp)",
        "Biaya Proses (Rp)",
        "Biaya Affiliate (Rp)",
        "Pajak Shopee (Rp)",
        "Profit Bersih (Rp)",
        "Margin (%)",
    ]

    tabel_styled = (
        hasil[kolom_tampil]
        .style.format(
            {
                "Terjual": "{:,.0f}",
                "Omzet (Rp)": "Rp {:,.0f}",
                "Total HPP (Rp)": "Rp {:,.0f}",
                "Iklan (%)": "{:.2f}%",
                "Biaya Iklan (Rp)": "Rp {:,.0f}",
                "Biaya Admin (Rp)": "Rp {:,.0f}",
                "Biaya GOX (Rp)": "Rp {:,.0f}",
                "Biaya Proses (Rp)": "Rp {:,.0f}",
                "Biaya Affiliate (Rp)": "Rp {:,.0f}",
                "Pajak Shopee (Rp)": "Rp {:,.0f}",
                "Profit Bersih (Rp)": "Rp {:,.0f}",
                "Margin (%)": "{:.1f}%",
            }
        )
        .apply(warna_profit, subset=["Profit Bersih (Rp)", "Margin (%)"])
    )

    st.dataframe(tabel_styled, use_container_width=True, hide_index=True)

    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        hasil.to_excel(writer, index=False, sheet_name="Profit_Per_Variasi")
        if not df_iklan_boncos.empty:
            df_iklan_boncos.to_excel(writer, index=False, sheet_name="Iklan_0_Penjualan")
    st.download_button(
        "Download Laporan Profit Lengkap (.xlsx)",
        data=buffer.getvalue(),
        file_name="laporan_profit_shopee.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
