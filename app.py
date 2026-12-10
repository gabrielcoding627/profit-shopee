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
            margin-bottom: 12px;
            min-height: 112px;
        }
        .kpi-label {
            font-size: 0.85rem;
            font-weight: 600;
            color: #6B7280;
            margin-bottom: 6px;
        }
        .kpi-value {
            font-size: 1.35rem;
            font-weight: 800;
            color: #1F2937;
        }
        .kpi-sub {
            font-size: 0.78rem;
            color: #6B7280;
            margin-top: 6px;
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
        <h1>Kalkulator Profit Shopee Pro (Auto Iklan, Affiliate, Retur & Variasi)</h1>
        <p>Upload Laporan Pesanan + Iklan + Retur + Affiliate/Penghasilan Shopee — semua biaya per produk langsung ketahuan otomatis.</p>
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


def cari_kolom_komisi_affiliate(columns):
    cols_lower = {str(c).strip().lower(): c for c in columns}
    prioritas = [
        "biaya komisi ams",
        "ams commission fee",
        "total komisi",
        "komisi affiliate",
        "biaya affiliate",
        "estimasi komisi",
        "estimasi komisi pesanan",
        "pembayaran komisi",
        "est. commission",
        "estimated commission",
        "komisi",
        "commission",
    ]
    for k in prioritas:
        if k in cols_lower:
            return cols_lower[k]
    larangan = ["%", "persen", "rate", "tingkat", "tarif", "rasio"]
    for cl, orig in cols_lower.items():
        if (
            "komisi" in cl
            or "ams" in cl
            or "affiliate" in cl
            or "commission" in cl
        ) and not any(x in cl for x in larangan):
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


def baca_laporan_retur(uploaded_retur):
    """Membaca file export Pengembalian/Retur Shopee (.xlsx/.csv) dan mendeteksi baris header otomatis."""
    if uploaded_retur.name.lower().endswith(".csv"):
        raw = uploaded_retur.getvalue()
        try:
            text = raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            text = raw.decode("latin1")
        lines = text.splitlines()
        header_idx = 0
        for i, line in enumerate(lines[:20]):
            low = line.lower()
            if "nama produk" in low or "product name" in low or "no. pesanan" in low or "order id" in low:
                header_idx = i
                break
        header_line = lines[header_idx] if lines else ""
        sep = ";" if header_line.count(";") > header_line.count(",") else ","
        df_ret = pd.read_csv(
            io.StringIO("\n".join(lines[header_idx:])), sep=sep, dtype=str
        )
    else:
        raw_df = pd.read_excel(uploaded_retur, header=None, dtype=str)
        header_idx = 0
        for i in range(min(20, len(raw_df))):
            row_txt = " ".join(raw_df.iloc[i].fillna("").astype(str).tolist()).lower()
            if "nama produk" in row_txt or "product name" in row_txt or "no. pesanan" in row_txt or "order id" in row_txt:
                header_idx = i
                break
        df_ret = raw_df.iloc[header_idx + 1 :].copy().reset_index(drop=True)
        df_ret.columns = [str(c).strip() for c in raw_df.iloc[header_idx].tolist()]

    df_ret.columns = [str(c).strip() for c in df_ret.columns]
    return df_ret


def baca_laporan_affiliate(uploaded_aff):
    """Membaca file Laporan Konversi AMS (.csv/.xlsx) ATAU Laporan Penghasilan Shopee (Income.released.xlsx)."""
    def is_header_aff(txt):
        has_id_or_prod = any(
            k in txt
            for k in ["no. pesanan", "id pesanan", "order id", "order sn", "nama produk", "product name"]
        )
        has_comm = any(k in txt for k in ["komisi", "ams", "commission", "affiliate"])
        return has_id_or_prod and has_comm

    if uploaded_aff.name.lower().endswith(".csv"):
        raw = uploaded_aff.getvalue()
        try:
            text = raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            text = raw.decode("latin1")
        lines = text.splitlines()
        header_idx = 0
        for i, line in enumerate(lines[:40]):
            if is_header_aff(line.lower()):
                header_idx = i
                break
        header_line = lines[header_idx] if lines else ""
        sep = ";" if header_line.count(";") > header_line.count(",") else ","
        df_aff = pd.read_csv(
            io.StringIO("\n".join(lines[header_idx:])), sep=sep, dtype=str
        )
        df_aff.columns = [str(c).strip() for c in df_aff.columns]
        return df_aff

    # Untuk file Excel (.xlsx): cek semua sheet (penting untuk Income.released yang punya sheet Summary & Income)
    excel_aff = pd.ExcelFile(uploaded_aff)
    chosen_df = None
    chosen_header = 0
    for sname in excel_aff.sheet_names:
        raw_df = pd.read_excel(excel_aff, sheet_name=sname, header=None, dtype=str)
        for i in range(min(40, len(raw_df))):
            row_txt = " ".join(raw_df.iloc[i].fillna("").astype(str).tolist()).lower()
            if is_header_aff(row_txt):
                chosen_df = raw_df
                chosen_header = i
                break
        if chosen_df is not None:
            break

    if chosen_df is None:
        chosen_df = pd.read_excel(excel_aff, sheet_name=0, header=None, dtype=str)
        chosen_header = 0

    df_aff = chosen_df.iloc[chosen_header + 1 :].copy().reset_index(drop=True)
    df_aff.columns = [str(c).strip() for c in chosen_df.iloc[chosen_header].tolist()]
    return df_aff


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
        "Biaya Affiliate Default (%)",
        min_value=0.0,
        max_value=100.0,
        value=0.0,
        step=0.5,
        help="Hanya dipakai jika kamu TIDAK upload Laporan Affiliate (#4). Jika file #4 di-upload, komisi otomatis dihitung akurat hanya untuk produk yang terjual lewat affiliate.",
    )
    persen_pajak = st.number_input(
        "Pajak Shopee / PPh 22 (%)",
        min_value=0.0,
        max_value=100.0,
        value=0.5,
        step=0.1,
        help="Pajak marketplace yang dipotong Shopee (default 0,5% PPh 22 dari omzet). Ubah ke 0 jika tidak terkena potongan.",
    )
    biaya_retur_default = st.number_input(
        "Biaya Retur per Paket / Pesanan (Rp)",
        min_value=0,
        value=10000,
        step=500,
        help="Rata-rata biaya ongkir retur + packing/lakban per paket retur. Dipakai otomatis saat upload Laporan Retur (jika file tidak punya kolom biaya retur).",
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
    masukkan_retur_tanpa_penjualan = st.checkbox(
        "Potong biaya retur produk 0 penjualan dari Total Profit",
        value=True,
        help="Jika ada produk diretur tapi tidak ada pesanan selesai di periode ini, biaya returnya tetap mengurangi Total Profit.",
    )
    masukkan_aff_lain = st.checkbox(
        "Potong komisi affiliate di luar pesanan selesai",
        value=False,
        help="Biarkan nonaktif jika file AMS masih memuat pesanan yang sedang dikirim/beda tanggal. Aktifkan hanya jika ingin memotong total komisi di file AMS secara penuh.",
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

# --- AREA UPLOAD 4 FILE UTAMA (GRID 2x2 BIAR RAPI) ---
u1, u2 = st.columns(2)
with u1:
    uploaded_file = st.file_uploader(
        "1. Laporan Pesanan Selesai (Wajib)",
        type=["xlsx", "csv"],
        help="Shopee Seller Centre -> Pesanan Saya -> Selesai -> Export",
    )
with u2:
    uploaded_ads = st.file_uploader(
        "2. Laporan Iklan Shopee (Opsional)",
        type=["csv", "xlsx"],
        help="Shopee Seller Centre -> Iklan Shopee -> Tanggal Sama -> Ekspor Data",
    )

u3, u4 = st.columns(2)
with u3:
    uploaded_retur = st.file_uploader(
        "3. Laporan Retur / Pengembalian (Opsional)",
        type=["xlsx", "csv"],
        help="Shopee Seller Centre -> Pesanan Saya -> Pengembalian/Pembatalan -> Pengembalian Barang/Dana -> Export",
    )
with u4:
    uploaded_aff = st.file_uploader(
        "4. Laporan Affiliate / Penghasilan AMS (Opsional — Auto deteksi produk affiliate!)",
        type=["xlsx", "csv"],
        help="Bisa pakai file 'Penghasilan Saya -> Sudah Dilepas -> Export' (paling akurat) ATAU 'Affiliate Marketing Solution -> Konversi -> Export'",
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
    data["_pnorm"] = data["_produk"].map(norm_text)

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
    ringkas["Affiliate (%)"] = float(persen_affiliate)
    ringkas["Retur (Pcs)"] = 0.0
    ringkas["Biaya Retur (Rp)"] = 0.0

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
            col_a = cari_kolom(
                df_hpp.columns,
                ["Affiliate (%)", "Biaya Affiliate (%)", "Komisi Affiliate (%)", "Affiliate"],
            )

            if col_p and col_h:
                df_hpp["_p"] = df_hpp[col_p].fillna("").astype(str).map(norm_text)
                df_hpp["_h"] = parse_rupiah(df_hpp[col_h])
                df_hpp["_i"] = parse_rupiah(df_hpp[col_i]) if col_i else 0.0
                df_hpp["_a"] = parse_rupiah(df_hpp[col_a]) if col_a else 0.0
                pakai_aff_master = bool(col_a and (df_hpp["_a"] > 0).any())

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
                    map_aff = dict(zip(zip(df_hpp["_p"], df_hpp["_v"]), df_hpp["_a"]))
                    kunci = list(
                        zip(
                            ringkas["Nama Produk"].map(norm_text),
                            ringkas["Variasi"].map(norm_text),
                        )
                    )
                    ringkas["HPP / Pcs (Rp)"] = [map_hpp.get(k, 0.0) for k in kunci]
                    ringkas["Iklan (%)"] = [map_iklan.get(k, 0.0) for k in kunci]
                    if pakai_aff_master:
                        ringkas["Affiliate (%)"] = [
                            map_aff.get(k, float(persen_affiliate)) for k in kunci
                        ]
                else:
                    map_hpp = dict(zip(df_hpp["_p"], df_hpp["_h"]))
                    map_iklan = dict(zip(df_hpp["_p"], df_hpp["_i"]))
                    map_aff = dict(zip(df_hpp["_p"], df_hpp["_a"]))
                    ringkas["HPP / Pcs (Rp)"] = (
                        ringkas["Nama Produk"].map(norm_text).map(map_hpp).fillna(0.0)
                    )
                    ringkas["Iklan (%)"] = (
                        ringkas["Nama Produk"].map(norm_text).map(map_iklan).fillna(0.0)
                    )
                    if pakai_aff_master:
                        ringkas["Affiliate (%)"] = (
                            ringkas["Nama Produk"]
                            .map(norm_text)
                            .map(map_aff)
                            .fillna(float(persen_affiliate))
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

                ringkas["_pnorm"] = ringkas["Nama Produk"].map(norm_text)
                omzet_per_produk = ringkas.groupby("_pnorm")["Omzet (Rp)"].transform("sum")

                matched_keys = set()
                produk_biaya_map = {}

                for pnorm in ringkas["_pnorm"].unique():
                    if pnorm in ads_map:
                        produk_biaya_map[pnorm] = ads_map[pnorm]
                        matched_keys.add(pnorm)
                    else:
                        for akey, abiy in ads_map.items():
                            if akey not in matched_keys and len(akey) >= 15 and len(pnorm) >= 15:
                                if akey.startswith(pnorm[:25]) or pnorm.startswith(akey[:25]):
                                    produk_biaya_map[pnorm] = produk_biaya_map.get(pnorm, 0.0) + abiy
                                    matched_keys.add(akey)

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

    # --- BACA & COCOKKAN LAPORAN RETUR / PENGEMBALIAN SHOPEE OTOMATIS ---
    total_retur_tanpa_penjualan = 0.0
    df_retur_tanpa_penjualan = pd.DataFrame()
    retur_otomatis_aktif = False

    if uploaded_retur is not None:
        try:
            df_ret = baca_laporan_retur(uploaded_retur)
            ret_cols = list(df_ret.columns)

            def_ret_order = cari_kolom(
                ret_cols, ["No. Pesanan", "No. Pengembalian", "Order ID", "Return SN"]
            )
            def_ret_produk = cari_kolom(ret_cols, ["Nama Produk", "Product Name"])
            def_ret_variasi = cari_kolom(ret_cols, ["Nama Variasi", "Variation Name", "Variasi"])
            def_ret_qty = cari_kolom(
                ret_cols,
                [
                    "Jumlah Produk Dikembalikan",
                    "Jumlah Dikembalikan",
                    "Return Quantity",
                    "Jumlah",
                    "Quantity",
                    "Qty",
                ],
            )
            def_ret_biaya = cari_kolom(
                ret_cols,
                [
                    "Biaya Pengiriman Pengembalian",
                    "Biaya Ongkir Pengembalian",
                    "Biaya Pengembalian",
                    "Biaya Retur",
                    "Return Shipping Fee",
                ],
            )

            if not def_ret_produk:
                st.error(
                    "Kolom 'Nama Produk' tidak ditemukan di file Retur Shopee. "
                    "Pastikan export dari menu: Pesanan Saya -> Pengembalian/Pembatalan -> Pengembalian Barang/Dana."
                )
                st.write("Kolom yang terbaca di file retur:", ret_cols)
            else:
                with st.expander("Sesuaikan Kolom File Retur Shopee (Opsional)"):
                    r1, r2 = st.columns(2)
                    kol_ret_order = (
                        r1.selectbox(
                            "Kolom No. Pesanan / Pengembalian:",
                            ret_cols,
                            index=ret_cols.index(def_ret_order),
                        )
                        if def_ret_order
                        else None
                    )
                    kol_ret_produk = r2.selectbox(
                        "Kolom Nama Produk (Retur):",
                        ret_cols,
                        index=ret_cols.index(def_ret_produk),
                    )
                    kol_ret_variasi = (
                        r1.selectbox(
                            "Kolom Nama Variasi (Retur):",
                            ret_cols,
                            index=ret_cols.index(def_ret_variasi),
                        )
                        if def_ret_variasi
                        else None
                    )
                    kol_ret_qty = (
                        r2.selectbox(
                            "Kolom Jumlah Retur (Qty):",
                            ret_cols,
                            index=ret_cols.index(def_ret_qty),
                        )
                        if def_ret_qty
                        else None
                    )
                    opsi_biaya_ret = ["Pakai Tarif Sidebar (Biaya Retur per Paket)"]
                    if def_ret_biaya:
                        opsi_biaya_ret.insert(0, f"Pakai Kolom File ({def_ret_biaya})")
                    mode_biaya_ret = st.radio(
                        "Sumber nominal Biaya Retur:", opsi_biaya_ret, horizontal=True
                    )

                ret_clean = df_ret.copy()
                ret_clean["_nama_asli"] = (
                    ret_clean[kol_ret_produk].fillna("").astype(str).str.strip()
                )
                ret_clean["_pnorm"] = ret_clean["_nama_asli"].map(norm_text)
                ret_clean = ret_clean[
                    (ret_clean["_pnorm"] != "")
                    & (~ret_clean["_pnorm"].isin(["total", "jumlah", "-", "nan"]))
                ].copy()

                if kol_ret_variasi:
                    ret_clean["_var_asli"] = (
                        ret_clean[kol_ret_variasi]
                        .fillna("-")
                        .astype(str)
                        .str.strip()
                        .replace({"": "-", "nan": "-", "None": "-"})
                    )
                    ret_clean["_vnorm"] = ret_clean["_var_asli"].map(norm_text)
                else:
                    ret_clean["_var_asli"] = "-"
                    ret_clean["_vnorm"] = "-"

                if kol_ret_qty:
                    ret_clean["_qty_ret"] = parse_rupiah(ret_clean[kol_ret_qty])
                    ret_clean.loc[ret_clean["_qty_ret"] <= 0, "_qty_ret"] = 1.0
                else:
                    ret_clean["_qty_ret"] = 1.0

                pakai_kolom_file = (
                    def_ret_biaya is not None
                    and mode_biaya_ret.startswith("Pakai Kolom File")
                )
                if pakai_kolom_file:
                    biaya_file = parse_rupiah(ret_clean[def_ret_biaya]).abs()
                    if biaya_file.sum() > 0:
                        ret_clean["_biaya_ret"] = biaya_file
                    else:
                        pakai_kolom_file = False

                if not pakai_kolom_file:
                    if kol_ret_order:
                        ret_clean["_order_ret"] = (
                            ret_clean[kol_ret_order].fillna("").astype(str).str.strip()
                        )
                        baris_per_ret = ret_clean.groupby("_order_ret")[
                            "_order_ret"
                        ].transform("count")
                        ret_clean["_biaya_ret"] = biaya_retur_default / baris_per_ret
                    else:
                        ret_clean["_biaya_ret"] = ret_clean["_qty_ret"] * biaya_retur_default

                ringkas["_pnorm"] = ringkas["Nama Produk"].map(norm_text)
                if pakai_variasi:
                    ringkas["_vnorm"] = ringkas["Variasi"].map(norm_text)

                qty_retur_hasil = [0.0] * len(ringkas)
                biaya_retur_hasil = [0.0] * len(ringkas)
                unmatched_rows = []

                if pakai_variasi and kol_ret_variasi:
                    ret_grouped = ret_clean.groupby(["_pnorm", "_vnorm"], as_index=False).agg(
                        Nama_Produk=("_nama_asli", "first"),
                        Variasi=("_var_asli", "first"),
                        Retur_Pcs=("_qty_ret", "sum"),
                        Biaya_Retur=("_biaya_ret", "sum"),
                    )
                    idx_pv = {
                        (ringkas.loc[i, "_pnorm"], ringkas.loc[i, "_vnorm"]): i
                        for i in range(len(ringkas))
                    }
                    idx_p_map = {}
                    for i in range(len(ringkas)):
                        idx_p_map.setdefault(ringkas.loc[i, "_pnorm"], []).append(i)

                    for _, rrow in ret_grouped.iterrows():
                        key_pv = (rrow["_pnorm"], rrow["_vnorm"])
                        if key_pv in idx_pv:
                            i = idx_pv[key_pv]
                            qty_retur_hasil[i] += rrow["Retur_Pcs"]
                            biaya_retur_hasil[i] += rrow["Biaya_Retur"]
                        elif rrow["_pnorm"] in idx_p_map:
                            idxs = idx_p_map[rrow["_pnorm"]]
                            tot_omz = sum(ringkas.loc[i, "Omzet (Rp)"] for i in idxs)
                            qty_retur_hasil[idxs[0]] += rrow["Retur_Pcs"]
                            for i in idxs:
                                prop = (
                                    (ringkas.loc[i, "Omzet (Rp)"] / tot_omz)
                                    if tot_omz > 0
                                    else (1.0 / len(idxs))
                                )
                                biaya_retur_hasil[i] += rrow["Biaya_Retur"] * prop
                        else:
                            unmatched_rows.append(
                                {
                                    "Nama Produk (0 Penjualan / Nama Beda)": rrow["Nama_Produk"],
                                    "Variasi": rrow["Variasi"],
                                    "Retur (Pcs)": rrow["Retur_Pcs"],
                                    "Biaya Retur (Rp)": rrow["Biaya_Retur"],
                                }
                            )
                else:
                    ret_grouped = ret_clean.groupby("_pnorm", as_index=False).agg(
                        Nama_Produk=("_nama_asli", "first"),
                        Retur_Pcs=("_qty_ret", "sum"),
                        Biaya_Retur=("_biaya_ret", "sum"),
                    )
                    idx_p_map = {}
                    for i in range(len(ringkas)):
                        idx_p_map.setdefault(ringkas.loc[i, "_pnorm"], []).append(i)

                    for _, rrow in ret_grouped.iterrows():
                        if rrow["_pnorm"] in idx_p_map:
                            idxs = idx_p_map[rrow["_pnorm"]]
                            tot_omz = sum(ringkas.loc[i, "Omzet (Rp)"] for i in idxs)
                            qty_retur_hasil[idxs[0]] += rrow["Retur_Pcs"]
                            for i in idxs:
                                prop = (
                                    (ringkas.loc[i, "Omzet (Rp)"] / tot_omz)
                                    if tot_omz > 0
                                    else (1.0 / len(idxs))
                                )
                                biaya_retur_hasil[i] += rrow["Biaya_Retur"] * prop
                        else:
                            unmatched_rows.append(
                                {
                                    "Nama Produk (0 Penjualan / Nama Beda)": rrow["Nama_Produk"],
                                    "Retur (Pcs)": rrow["Retur_Pcs"],
                                    "Biaya Retur (Rp)": rrow["Biaya_Retur"],
                                }
                            )

                ringkas["Retur (Pcs)"] = qty_retur_hasil
                ringkas["Biaya Retur (Rp)"] = [round(v, 0) for v in biaya_retur_hasil]
                ringkas.drop(
                    columns=[c for c in ["_pnorm", "_vnorm"] if c in ringkas.columns],
                    inplace=True,
                )
                retur_otomatis_aktif = True

                if unmatched_rows:
                    df_retur_tanpa_penjualan = pd.DataFrame(unmatched_rows)
                    total_retur_tanpa_penjualan = df_retur_tanpa_penjualan[
                        "Biaya Retur (Rp)"
                    ].sum()

                jml_paket_retur = (
                    ret_clean["_order_ret"].nunique()
                    if "_order_ret" in ret_clean.columns
                    else len(ret_clean)
                )
                st.success(
                    f"Laporan Retur terbaca! {jml_paket_retur:,} paket retur "
                    f"(Total biaya retur: Rp {ret_clean['_biaya_ret'].sum():,.0f})."
                )
        except Exception as e:
            st.error(f"Gagal membaca file Retur Shopee: {e}")

    # --- BACA & COCOKKAN LAPORAN AFFILIATE / PENGHASILAN AMS OTOMATIS ---
    total_aff_lain = 0.0
    df_aff_lain = pd.DataFrame()
    aff_otomatis_aktif = False

    if uploaded_aff is not None:
        try:
            df_aff = baca_laporan_affiliate(uploaded_aff)
            aff_cols = list(df_aff.columns)

            def_aff_order = cari_kolom(
                aff_cols, ["No. Pesanan", "ID Pesanan", "Order ID", "Order SN", "No Pesanan"]
            )
            def_aff_produk = cari_kolom(
                aff_cols, ["Nama Produk", "Product Name", "Nama Item", "Item Name"]
            )
            def_aff_komisi = cari_kolom_komisi_affiliate(aff_cols)
            def_aff_status = cari_kolom(
                aff_cols, ["Status Pesanan", "Status Pesanan Affiliate", "Order Status", "Status"]
            )

            if not def_aff_komisi or (not def_aff_order and not def_aff_produk):
                st.error(
                    "Kolom 'Biaya Komisi AMS / Komisi Affiliate' atau 'No. Pesanan / Nama Produk' tidak ditemukan di file Affiliate (#4)."
                )
                st.write("Kolom yang terbaca di file affiliate:", aff_cols)
            else:
                with st.expander("Sesuaikan Kolom File Affiliate / Penghasilan AMS (Opsional)"):
                    f1, f2 = st.columns(2)
                    kol_aff_order = (
                        f1.selectbox(
                            "Kolom No. Pesanan (Affiliate):",
                            aff_cols,
                            index=aff_cols.index(def_aff_order),
                        )
                        if def_aff_order
                        else None
                    )
                    kol_aff_produk = (
                        f2.selectbox(
                            "Kolom Nama Produk (Affiliate):",
                            aff_cols,
                            index=aff_cols.index(def_aff_produk),
                        )
                        if def_aff_produk
                        else None
                    )
                    kol_aff_komisi = f1.selectbox(
                        "Kolom Biaya / Komisi Affiliate (Rp):",
                        aff_cols,
                        index=aff_cols.index(def_aff_komisi),
                    )
                    kol_aff_status = (
                        f2.selectbox(
                            "Kolom Status Pesanan (Affiliate):",
                            aff_cols,
                            index=aff_cols.index(def_aff_status),
                        )
                        if def_aff_status
                        else None
                    )

                aff_clean = df_aff.copy()
                aff_clean["_komisi"] = parse_rupiah(aff_clean[kol_aff_komisi]).abs()
                aff_clean = aff_clean[aff_clean["_komisi"] > 0].copy()

                if kol_aff_status:
                    st_low = aff_clean[kol_aff_status].fillna("").astype(str).str.lower()
                    aff_clean = aff_clean[
                        ~st_low.str.contains("batal|cancel|tidak sah|invalid|gagal|failed")
                    ].copy()

                if kol_aff_order:
                    aff_clean["_order_aff"] = (
                        aff_clean[kol_aff_order].fillna("").astype(str).str.strip()
                    )
                    aff_clean = aff_clean[
                        ~aff_clean["_order_aff"].str.lower().isin(["", "total", "ringkasan", "jumlah", "-", "nan"])
                    ].copy()

                if kol_aff_produk:
                    aff_clean["_nama_aff"] = (
                        aff_clean[kol_aff_produk].fillna("").astype(str).str.strip()
                    )
                    aff_clean["_pnorm_aff"] = aff_clean["_nama_aff"].map(norm_text)
                    aff_clean = aff_clean[
                        ~aff_clean["_pnorm_aff"].isin(["", "total", "ringkasan", "jumlah", "-", "nan"])
                    ].copy()

                order_set_selesai = set(data["_order"].unique())
                pakai_match_order = bool(
                    kol_aff_order
                    and not aff_clean.empty
                    and aff_clean["_order_aff"].isin(order_set_selesai).any()
                )

                biaya_aff_per_row_ringkas = [0.0] * len(ringkas)
                unmatched_aff_rows = []

                if pakai_match_order:
                    # --- MODE AKURAT #1: COCOKKAN LANGSUNG PER NO. PESANAN ---
                    data["_biaya_aff"] = 0.0
                    in_orders = aff_clean[aff_clean["_order_aff"].isin(order_set_selesai)].copy()
                    out_orders = aff_clean[~aff_clean["_order_aff"].isin(order_set_selesai)].copy()

                    # Siapkan indeks cepat per order di data pesanan selesai
                    order_to_idxs = {}
                    for idx_d, ord_id in data["_order"].items():
                        order_to_idxs.setdefault(ord_id, []).append(idx_d)

                    if kol_aff_produk:
                        # Cocokkan per (No. Pesanan + Nama Produk) dulu jika ada
                        grp_op = in_orders.groupby(["_order_aff", "_pnorm_aff"], as_index=False)[
                            "_komisi"
                        ].sum()
                        for _, arow in grp_op.iterrows():
                            idxs_ord = order_to_idxs.get(arow["_order_aff"], [])
                            if not idxs_ord:
                                continue
                            idxs_prod = [
                                i for i in idxs_ord if data.at[i, "_pnorm"] == arow["_pnorm_aff"]
                            ]
                            target_idxs = idxs_prod if idxs_prod else idxs_ord
                            tot_o = sum(data.at[i, "_omzet"] for i in target_idxs)
                            for i in target_idxs:
                                prop = (
                                    (data.at[i, "_omzet"] / tot_o)
                                    if tot_o > 0
                                    else (1.0 / len(target_idxs))
                                )
                                data.at[i, "_biaya_aff"] += arow["_komisi"] * prop
                    else:
                        # File Penghasilan Saya (Income.released): 1 komisi per No. Pesanan -> bagi proporsional ke omzet item di pesanan itu
                        grp_o = in_orders.groupby("_order_aff")["_komisi"].sum()
                        for ord_id, kom in grp_o.items():
                            target_idxs = order_to_idxs.get(ord_id, [])
                            if not target_idxs:
                                continue
                            tot_o = sum(data.at[i, "_omzet"] for i in target_idxs)
                            for i in target_idxs:
                                prop = (
                                    (data.at[i, "_omzet"] / tot_o)
                                    if tot_o > 0
                                    else (1.0 / len(target_idxs))
                                )
                                data.at[i, "_biaya_aff"] += kom * prop

                    aff_ringkas_map = data.groupby(group_cols)["_biaya_aff"].sum().to_dict()
                    for i in range(len(ringkas)):
                        key_g = (
                            (ringkas.loc[i, "Nama Produk"], ringkas.loc[i, "Variasi"])
                            if pakai_variasi
                            else ringkas.loc[i, "Nama Produk"]
                        )
                        biaya_aff_per_row_ringkas[i] = float(aff_ringkas_map.get(key_g, 0.0))

                    if not out_orders.empty:
                        for _, urow in out_orders.iterrows():
                            unmatched_aff_rows.append(
                                {
                                    "No. Pesanan / Produk (Di Luar File Selesai)": (
                                        f"{urow['_order_aff']} — {urow['_nama_aff']}"
                                        if kol_aff_produk
                                        else urow["_order_aff"]
                                    ),
                                    "Biaya Affiliate (Rp)": urow["_komisi"],
                                }
                            )
                    metode_aff = "No. Pesanan (100% presisi per order)"

                elif kol_aff_produk:
                    # --- MODE #2: COCOKKAN PER NAMA PRODUK ---
                    aff_grouped = aff_clean.groupby("_pnorm_aff", as_index=False).agg(
                        Nama_Produk=("_nama_aff", "first"), Komisi_Rp=("_komisi", "sum")
                    )
                    aff_map = dict(zip(aff_grouped["_pnorm_aff"], aff_grouped["Komisi_Rp"]))

                    ringkas["_pnorm"] = ringkas["Nama Produk"].map(norm_text)
                    omzet_per_produk = ringkas.groupby("_pnorm")["Omzet (Rp)"].transform("sum")
                    matched_aff_keys = set()
                    prod_aff_map = {}

                    for pnorm in ringkas["_pnorm"].unique():
                        if pnorm in aff_map:
                            prod_aff_map[pnorm] = aff_map[pnorm]
                            matched_aff_keys.add(pnorm)
                        else:
                            for akey, akom in aff_map.items():
                                if akey not in matched_aff_keys and len(akey) >= 15 and len(pnorm) >= 15:
                                    if akey.startswith(pnorm[:25]) or pnorm.startswith(akey[:25]):
                                        prod_aff_map[pnorm] = prod_aff_map.get(pnorm, 0.0) + akom
                                        matched_aff_keys.add(akey)

                    for i in range(len(ringkas)):
                        pnorm = ringkas.loc[i, "_pnorm"]
                        b_prod = prod_aff_map.get(pnorm, 0.0)
                        omz_tot = omzet_per_produk.iloc[i]
                        omz_row = ringkas.loc[i, "Omzet (Rp)"]
                        if b_prod > 0 and omz_tot > 0:
                            biaya_aff_per_row_ringkas[i] = b_prod * (omz_row / omz_tot)

                    ringkas.drop(columns=["_pnorm"], inplace=True)

                    unmatched_df = aff_grouped[~aff_grouped["_pnorm_aff"].isin(matched_aff_keys)]
                    for _, urow in unmatched_df.iterrows():
                        unmatched_aff_rows.append(
                            {
                                "No. Pesanan / Produk (Di Luar File Selesai)": urow["Nama_Produk"],
                                "Biaya Affiliate (Rp)": urow["Komisi_Rp"],
                            }
                        )
                    metode_aff = "Nama Produk"
                else:
                    metode_aff = "Tidak ada No. Pesanan yang cocok"

                # Hitung % Affiliate efektif per baris (produk tanpa affiliate otomatis jadi 0.00%)
                persen_aff_auto = []
                for i in range(len(ringkas)):
                    omz_r = ringkas.loc[i, "Omzet (Rp)"]
                    b_aff = biaya_aff_per_row_ringkas[i]
                    if omz_r > 0 and b_aff > 0:
                        persen_aff_auto.append(round((b_aff / omz_r) * 100.0, 2))
                    else:
                        persen_aff_auto.append(0.0)

                ringkas["Affiliate (%)"] = persen_aff_auto
                aff_otomatis_aktif = True

                if unmatched_aff_rows:
                    df_aff_lain = pd.DataFrame(unmatched_aff_rows)
                    total_aff_lain = df_aff_lain["Biaya Affiliate (Rp)"].sum()

                jml_baris_kena_aff = sum(1 for x in biaya_aff_per_row_ringkas if x > 0)
                total_aff_matched = sum(biaya_aff_per_row_ringkas)
                st.success(
                    f"Laporan Affiliate terbaca via **{metode_aff}**! "
                    f"**{jml_baris_kena_aff} baris produk/variasi** terdeteksi terjual lewat affiliate "
                    f"(Total komisi cocok: Rp {total_aff_matched:,.0f}). Produk lain otomatis diset 0%."
                )
        except Exception as e:
            st.error(f"Gagal membaca file Affiliate / Penghasilan Shopee: {e}")

    # --- TABEL 1: EDIT HPP, IKLAN, AFFILIATE & RETUR ---
    st.markdown(
        '<div class="section-title">1. Data HPP, Biaya Iklan (%), Affiliate (%) & Retur per Produk / Variasi</div>',
        unsafe_allow_html=True,
    )
    info_auto = []
    if iklan_otomatis_aktif:
        info_auto.append("**Iklan (%)**")
    if aff_otomatis_aktif:
        info_auto.append("**Affiliate (%)**")
    if retur_otomatis_aktif:
        info_auto.append("**Retur (Pcs) & Biaya Retur (Rp)**")

    if info_auto:
        st.info(
            f"Kolom {', '.join(info_auto)} sudah terisi otomatis dari file yang di-upload! "
            "Produk yang tidak laku via affiliate otomatis bernilai 0%. Kamu tetap bisa edit manual di tabel ini."
        )
    else:
        st.info(
            "Tips cepat: Upload **Laporan Iklan (#2)**, **Laporan Retur (#3)**, dan **Laporan Affiliate/Penghasilan (#4)** di atas biar semua terisi otomatis tanpa menebak % rata-rata."
        )

    kolom_edit = (
        [
            "Nama Produk",
            "Variasi",
            "Terjual",
            "Omzet (Rp)",
            "HPP / Pcs (Rp)",
            "Iklan (%)",
            "Affiliate (%)",
            "Retur (Pcs)",
            "Biaya Retur (Rp)",
        ]
        if pakai_variasi
        else [
            "Nama Produk",
            "Terjual",
            "Omzet (Rp)",
            "HPP / Pcs (Rp)",
            "Iklan (%)",
            "Affiliate (%)",
            "Retur (Pcs)",
            "Biaya Retur (Rp)",
        ]
    )
    kolom_terkunci = (
        ["Nama Produk", "Variasi", "Terjual", "Omzet (Rp)"]
        if pakai_variasi
        else ["Nama Produk", "Terjual", "Omzet (Rp)"]
    )

    editor_key = (
        f"editor_{uploaded_file.name}_{file_hpp.name if file_hpp else 'nohpp'}"
        f"_{uploaded_ads.name if uploaded_ads else 'noads'}"
        f"_{uploaded_retur.name if uploaded_retur else 'noretur'}"
        f"_{uploaded_aff.name if uploaded_aff else 'noaff'}"
        f"_{pakai_variasi}_{kali_seribu}_{biaya_retur_default}_{persen_affiliate}"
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
            "Affiliate (%)": st.column_config.NumberColumn(
                min_value=0.0, max_value=100.0, step=0.5, format="%.2f%%"
            ),
            "Retur (Pcs)": st.column_config.NumberColumn(min_value=0, step=1, format="%d"),
            "Biaya Retur (Rp)": st.column_config.NumberColumn(
                min_value=0, step=1000, format="Rp %d"
            ),
        },
        use_container_width=True,
        hide_index=True,
    )

    # Tombol download Master HPP format Excel (.xlsx) agar super cepat diisi massal
    kolom_master = (
        ["Nama Produk", "Variasi", "HPP / Pcs (Rp)", "Iklan (%)", "Affiliate (%)"]
        if pakai_variasi
        else ["Nama Produk", "HPP / Pcs (Rp)", "Iklan (%)", "Affiliate (%)"]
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
    hasil["Biaya Affiliate (Rp)"] = hasil["Omzet (Rp)"] * (hasil["Affiliate (%)"] / 100.0)
    hasil["Biaya Admin (Rp)"] = hasil["Omzet (Rp)"] * (persen_admin / 100.0)
    hasil["Biaya GOX (Rp)"] = hasil["Omzet (Rp)"] * (persen_gox / 100.0)
    hasil["Pajak Shopee (Rp)"] = hasil["Omzet (Rp)"] * (persen_pajak / 100.0)
    hasil["Total Potongan Shopee (Rp)"] = (
        hasil["Biaya Admin (Rp)"]
        + hasil["Biaya GOX (Rp)"]
        + hasil["Biaya Proses (Rp)"]
        + hasil["Pajak Shopee (Rp)"]
    )
    hasil["Profit Bersih (Rp)"] = (
        hasil["Omzet (Rp)"]
        - hasil["Total HPP (Rp)"]
        - hasil["Biaya Iklan (Rp)"]
        - hasil["Biaya Affiliate (Rp)"]
        - hasil["Total Potongan Shopee (Rp)"]
        - hasil["Biaya Retur (Rp)"]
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
    retur_tambahan = (
        total_retur_tanpa_penjualan if masukkan_retur_tanpa_penjualan else 0.0
    )
    aff_tambahan = total_aff_lain if masukkan_aff_lain else 0.0
    retur_pcs_tambahan = (
        df_retur_tanpa_penjualan["Retur (Pcs)"].sum()
        if (masukkan_retur_tanpa_penjualan and not df_retur_tanpa_penjualan.empty)
        else 0.0
    )
    total_iklan = hasil["Biaya Iklan (Rp)"].sum() + iklan_tambahan
    total_affiliate = hasil["Biaya Affiliate (Rp)"].sum() + aff_tambahan
    total_retur = hasil["Biaya Retur (Rp)"].sum() + retur_tambahan
    total_retur_pcs = hasil["Retur (Pcs)"].sum() + retur_pcs_tambahan
    total_pot_shopee = hasil["Total Potongan Shopee (Rp)"].sum()
    total_profit = (
        hasil["Profit Bersih (Rp)"].sum()
        - iklan_tambahan
        - retur_tambahan
        - aff_tambahan
    )
    total_margin = (total_profit / total_omzet * 100) if total_omzet > 0 else 0.0

    persen_hpp_tot = (total_hpp / total_omzet * 100) if total_omzet > 0 else 0.0
    persen_iklan_tot = (total_iklan / total_omzet * 100) if total_omzet > 0 else 0.0
    persen_aff_tot = (total_affiliate / total_omzet * 100) if total_omzet > 0 else 0.0
    persen_retur_tot = (total_retur / total_omzet * 100) if total_omzet > 0 else 0.0
    persen_pot_tot = (total_pot_shopee / total_omzet * 100) if total_omzet > 0 else 0.0

    # --- RINGKASAN KPI (7 KOTAK TERPISAH) ---
    st.markdown(
        f'<div class="section-title">2. Ringkasan Total ({total_pesanan:,} Pesanan Selesai)</div>',
        unsafe_allow_html=True,
    )

    profit_class = "kpi-profit" if total_profit >= 0 else "kpi-loss"
    badge_class = "badge-green" if total_profit >= 0 else "badge-red"
    status_label = "UNTUNG" if total_profit >= 0 else "RUGI / MINUS"

    # Baris 1: Omzet, HPP, Biaya Iklan, Biaya Affiliate
    r1c1, r1c2, r1c3, r1c4 = st.columns(4)
    with r1c1:
        st.markdown(
            f"""
            <div class="kpi-card kpi-orange">
                <div class="kpi-label">Total Omzet</div>
                <div class="kpi-value">Rp {total_omzet:,.0f}</div>
                <div class="kpi-sub">{total_pesanan:,} pesanan selesai • {hasil['Terjual'].sum():,.0f} pcs</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with r1c2:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">Total HPP (Modal Produk)</div>
                <div class="kpi-value">Rp {total_hpp:,.0f}</div>
                <div class="kpi-sub">{persen_hpp_tot:.1f}% dari omzet</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with r1c3:
        sub_iklan = (
            f"{persen_iklan_tot:.1f}% dari omzet (termasuk 0 jual Rp {iklan_tambahan:,.0f})"
            if iklan_tambahan > 0
            else f"{persen_iklan_tot:.1f}% dari omzet"
        )
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">Total Biaya Iklan</div>
                <div class="kpi-value">Rp {total_iklan:,.0f}</div>
                <div class="kpi-sub">{sub_iklan}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with r1c4:
        jml_prod_aff = int((hasil["Biaya Affiliate (Rp)"] > 0).sum())
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">Total Biaya Affiliate</div>
                <div class="kpi-value">Rp {total_affiliate:,.0f}</div>
                <div class="kpi-sub">{jml_prod_aff:,} baris kena affiliate • {persen_aff_tot:.1f}% dari omzet</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Baris 2: Biaya Retur, Potongan Shopee, Profit Bersih
    r2c1, r2c2, r2c3 = st.columns(3)
    with r2c1:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">Total Biaya Retur</div>
                <div class="kpi-value">Rp {total_retur:,.0f}</div>
                <div class="kpi-sub">{total_retur_pcs:,.0f} pcs retur • {persen_retur_tot:.1f}% dari omzet</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with r2c2:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">Potongan Shopee (Admin+GOX+Proses+Pajak)</div>
                <div class="kpi-value">Rp {total_pot_shopee:,.0f}</div>
                <div class="kpi-sub">{persen_pot_tot:.1f}% dari omzet</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with r2c3:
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

    # --- EXPANDER DAFTAR PRODUK YANG KENA AFFILIATE ---
    df_produk_aff = hasil[hasil["Biaya Affiliate (Rp)"] > 0].copy()
    if not df_produk_aff.empty:
        kol_aff_show = (["Nama Produk", "Variasi"] if pakai_variasi else ["Nama Produk"]) + [
            "Terjual",
            "Omzet (Rp)",
            "Affiliate (%)",
            "Biaya Affiliate (Rp)",
            "Profit Bersih (Rp)",
        ]
        with st.expander(
            f"Daftar Produk yang Terkena Biaya Affiliate ({len(df_produk_aff)} baris — Total: Rp {df_produk_aff['Biaya Affiliate (Rp)'].sum():,.0f}) — Klik untuk lihat"
        ):
            st.dataframe(
                df_produk_aff[kol_aff_show]
                .sort_values("Biaya Affiliate (Rp)", ascending=False)
                .style.format(
                    {
                        "Terjual": "{:,.0f}",
                        "Omzet (Rp)": "Rp {:,.0f}",
                        "Affiliate (%)": "{:.2f}%",
                        "Biaya Affiliate (Rp)": "Rp {:,.0f}",
                        "Profit Bersih (Rp)": "Rp {:,.0f}",
                    }
                )
                .apply(warna_profit, subset=["Profit Bersih (Rp)"]),
                use_container_width=True,
                hide_index=True,
            )

    if not df_aff_lain.empty:
        with st.expander(
            f"Ada {len(df_aff_lain)} Baris Affiliate di Luar File Pesanan Selesai (Total: Rp {total_aff_lain:,.0f}) — Klik untuk lihat"
        ):
            st.caption(
                "Biasanya pesanan masih dikirim atau beda tanggal dengan file #1. Secara default TIDAK ikut memotong Total Profit (bisa diaktifkan di menu sebelah kiri)."
            )
            st.dataframe(
                df_aff_lain.sort_values("Biaya Affiliate (Rp)", ascending=False).style.format(
                    {"Biaya Affiliate (Rp)": "Rp {:,.0f}"}
                ),
                use_container_width=True,
                hide_index=True,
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

    if not df_retur_tanpa_penjualan.empty:
        with st.expander(
            f"Ada {len(df_retur_tanpa_penjualan)} Produk Retur dengan 0 Penjualan Selesai / Nama Beda (Total: Rp {total_retur_tanpa_penjualan:,.0f}) — Klik untuk lihat"
        ):
            st.caption(
                "Biaya retur ini otomatis ikut mengurangi Total Profit di atas (bisa dimatikan di menu sebelah kiri)."
            )
            st.dataframe(
                df_retur_tanpa_penjualan.sort_values("Biaya Retur (Rp)", ascending=False).style.format(
                    {"Retur (Pcs)": "{:,.0f}", "Biaya Retur (Rp)": "Rp {:,.0f}"}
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
        "Affiliate (%)",
        "Biaya Affiliate (Rp)",
        "Retur (Pcs)",
        "Biaya Retur (Rp)",
        "Biaya Admin (Rp)",
        "Biaya GOX (Rp)",
        "Biaya Proses (Rp)",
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
                "Affiliate (%)": "{:.2f}%",
                "Biaya Affiliate (Rp)": "Rp {:,.0f}",
                "Retur (Pcs)": "{:,.0f}",
                "Biaya Retur (Rp)": "Rp {:,.0f}",
                "Biaya Admin (Rp)": "Rp {:,.0f}",
                "Biaya GOX (Rp)": "Rp {:,.0f}",
                "Biaya Proses (Rp)": "Rp {:,.0f}",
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
        if not df_produk_aff.empty:
            df_produk_aff.to_excel(writer, index=False, sheet_name="Produk_Kena_Affiliate")
        if not df_iklan_boncos.empty:
            df_iklan_boncos.to_excel(writer, index=False, sheet_name="Iklan_0_Penjualan")
        if not df_retur_tanpa_penjualan.empty:
            df_retur_tanpa_penjualan.to_excel(
                writer, index=False, sheet_name="Retur_0_Penjualan"
            )
    st.download_button(
        "Download Laporan Profit Lengkap (.xlsx)",
        data=buffer.getvalue(),
        file_name="laporan_profit_shopee.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
