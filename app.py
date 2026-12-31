import io
import math
import re
from difflib import SequenceMatcher
import streamlit as st
import pandas as pd

st.set_page_config(page_title="Profit & Kalkulator Shopee Pro", layout="wide")

# --- TEMA & STYLING ---
st.markdown(
    """
    <style>
        .shopee-banner {
            background: linear-gradient(90deg, #EE4D2D 0%, #FF7337 100%);
            padding: 18px 24px;
            border-radius: 12px;
            color: #FFFFFF;
            margin-bottom: 18px;
            box-shadow: 0 4px 12px rgba(238, 77, 45, 0.25);
        }
        .shopee-banner h1 {
            color: #FFFFFF !important;
            margin: 0;
            font-size: 1.7rem;
            font-weight: 700;
        }
        .shopee-banner p {
            color: #FFF5F2;
            margin: 4px 0 0 0;
            font-size: 0.94rem;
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
            font-size: 1.2rem;
            font-weight: 700;
            border-left: 5px solid #EE4D2D;
            padding-left: 10px;
            margin: 18px 0 10px 0;
        }
        .section-title-blue {
            color: #1D4ED8;
            font-size: 1.2rem;
            font-weight: 700;
            border-left: 5px solid #2563EB;
            padding-left: 10px;
            margin: 18px 0 10px 0;
        }
        .kpi-card {
            padding: 16px;
            border-radius: 12px;
            border: 1px solid #FFD2C7;
            background-color: #FFF6F4;
            margin-bottom: 12px;
            min-height: 118px;
        }
        .kpi-card-blue {
            padding: 16px;
            border-radius: 12px;
            border: 1px solid #BFDBFE;
            background-color: #EFF6FF;
            margin-bottom: 12px;
            min-height: 122px;
        }
        .kpi-label {
            font-size: 0.84rem;
            font-weight: 600;
            color: #6B7280;
            margin-bottom: 6px;
        }
        .kpi-card-blue .kpi-label { color: #1E40AF; }
        .kpi-value {
            font-size: 1.35rem;
            font-weight: 800;
            color: #1F2937;
        }
        .kpi-sub {
            font-size: 0.77rem;
            color: #6B7280;
            margin-top: 6px;
        }
        .kpi-orange .kpi-value { color: #EE4D2D; }
        .kpi-primary {
            background: linear-gradient(135deg, #DBEAFE 0%, #EFF6FF 100%);
            border: 2px solid #2563EB;
        }
        .kpi-primary .kpi-label { color: #1E40AF; }
        .kpi-primary .kpi-value { color: #1D4ED8; }
        .kpi-warn {
            background-color: #FEF3C7;
            border: 1px solid #F59E0B;
        }
        .kpi-warn .kpi-label { color: #92400E; }
        .kpi-warn .kpi-value { color: #B45309; }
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
            font-size: 0.76rem;
            font-weight: 700;
        }
        .badge-blue { background-color: #2563EB; color: #FFFFFF; }
        .badge-green { background-color: #16A34A; color: #FFFFFF; }
        .badge-red { background-color: #DC2626; color: #FFFFFF; }
        .badge-amber { background-color: #D97706; color: #FFFFFF; }
    </style>
    <div class="shopee-banner">
        <h1>Profit & Kalkulator Shopee Pro (All-in-One)</h1>
        <p>Upload Laporan Pesanan + Iklan + Retur + Affiliate + Proteksi ROAS sekaligus (Auto-Gabung Judul & SKU Induk), plus Kalkulator Harga Jual dalam 1 web.</p>
    </div>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# FUNGSI BANTUAN UMUM & AUTO-GABUNG PRODUK
# =========================================================
def norm_text(s):
    return re.sub(r"\s+", " ", str(s).strip().lower())


def clean_ad_name(s):
    """Bersihkan akhiran nomor kurung siku bawaan Shopee Ads seperti [5], [2], [6]."""
    txt = str(s).strip()
    txt = re.sub(r"\s*\[\d+\]\s*$", "", txt)
    return re.sub(r"\s+", " ", txt).strip()


def extract_numbers(s):
    return re.findall(r"\d+", str(s))


def extract_word_tokens(s):
    return set(re.findall(r"[a-z]{2,}", str(s).lower()))


CONFLICT_PAIRS = [
    ("panjang", "pendek"),
    ("standar", "jumbo"),
    ("std", "jumbo"),
    ("dewasa", "anak"),
    ("dewasa", "bayi"),
    ("hitam", "putih"),
    ("polos", "motif"),
    ("daster", "legging"),
    ("daster", "jogger"),
    ("boxer", "legging"),
]


def is_same_edited_title(norm_a, norm_b):
    """Deteksi aman apakah 2 judul adalah produk sama yang sempat diedit 1-2 kata."""
    if not norm_a or not norm_b:
        return False
    if norm_a == norm_b:
        return True

    # Pengaman 1: Angka (usia/ukuran/isi pack) harus sama persis
    if extract_numbers(norm_a) != extract_numbers(norm_b):
        return False

    tok_a = extract_word_tokens(norm_a)
    tok_b = extract_word_tokens(norm_b)
    if min(len(tok_a), len(tok_b)) < 4:
        return False

    # Pengaman 2: Jangan gabung jika ada pasangan kata pembeda yang saling berlawanan
    for w1, w2 in CONFLICT_PAIRS:
        if (w1 in tok_a and w2 in tok_b and w1 not in tok_b and w2 not in tok_a) or (
            w2 in tok_a and w1 in tok_b and w2 not in tok_b and w1 not in tok_a
        ):
            return False

    diff = tok_a ^ tok_b
    # Kasus 1: Salah satu judul adalah subset murni dari judul lain (hanya tambah/hapus 1-2 kata)
    if (tok_a < tok_b or tok_b < tok_a) and len(diff) <= 2:
        return True

    # Kasus 2: Kemiripan karakter & kata sangat tinggi (typo / ubah 1-2 kata)
    union = tok_a | tok_b
    jaccard = len(tok_a & tok_b) / len(union) if union else 0.0
    seq_ratio = SequenceMatcher(None, norm_a, norm_b).ratio()
    if len(diff) <= 2 and jaccard >= 0.78 and seq_ratio >= 0.88:
        return True

    return False


def gabungkan_produk_ganti_judul(data_df, kol_sku_induk=None):
    """
    Menggabungkan baris produk yang punya SKU Induk sama ATAU judul mirip (ganti 1-2 kata).
    Mengembalikan:
      - data_df yang kolom '_produk' dan '_pnorm' sudah disatukan
      - norm_to_canon_norm: dict mapping judul lama (norm) -> judul utama (norm)
      - merge_logs: list dict untuk ditampilkan di expander
    """
    df_out = data_df.copy()
    df_out["_produk_asli"] = df_out["_produk"]
    df_out["_pnorm_asli"] = df_out["_produk"].map(norm_text)

    merge_logs = []
    norm_to_canon_title = {}
    sku_locked_norms = set()

    # --- TAHAP 1: GABUNG BERDASARKAN SKU INDUK ---
    if kol_sku_induk and kol_sku_induk in df_out.columns:
        df_out["_sku_induk"] = (
            df_out[kol_sku_induk]
            .fillna("")
            .astype(str)
            .str.strip()
            .replace({"-": "", "nan": "", "None": "", "none": "", "0": ""})
        )
        valid_sku_df = df_out[df_out["_sku_induk"] != ""]
        for sku_val, grp in valid_sku_df.groupby("_sku_induk"):
            unique_titles = grp["_produk"].unique().tolist()
            if len(unique_titles) > 1:
                # Pilih judul utama: yang paling panjang (biasanya versi SEO terbaru), tie-breaker omzet tertinggi
                title_stats = (
                    grp.groupby("_produk")["_omzet"]
                    .sum()
                    .reset_index()
                )
                title_stats["_len"] = title_stats["_produk"].str.len()
                canon_title = (
                    title_stats.sort_values(["_len", "_omzet"], ascending=[False, False])
                    .iloc[0]["_produk"]
                )
                for t in unique_titles:
                    tn = norm_text(t)
                    sku_locked_norms.add(tn)
                    norm_to_canon_title[tn] = canon_title
                    if tn != norm_text(canon_title):
                        merge_logs.append(
                            {
                                "Judul Lama / Terpecah": t,
                                "Digabung Ke Judul Utama": canon_title,
                                "Alasan Gabung": f"SKU Induk sama ({sku_val})",
                            }
                        )
    else:
        df_out["_sku_induk"] = ""

    # Terapkan hasil tahap 1 dulu
    if norm_to_canon_title:
        df_out["_produk"] = df_out["_pnorm_asli"].map(
            lambda x: norm_to_canon_title.get(x, None)
        ).fillna(df_out["_produk"])

    # --- TAHAP 2: GABUNG JUDUL MIRIP (YANG SEMPAT EDIT 1-2 KATA) ---
    # Urutkan kandidat judul dari yang paling panjang + omzet tertinggi agar judul terlengkap jadi judul utama
    stats_t2 = (
        df_out.groupby("_produk", as_index=False)
        .agg(Omzet=("_omzet", "sum"), Sku=("_sku_induk", lambda s: next((x for x in s if x != ""), "")))
    )
    stats_t2["_norm"] = stats_t2["_produk"].map(norm_text)
    stats_t2["_len"] = stats_t2["_produk"].str.len()
    stats_t2 = stats_t2.sort_values(["_len", "Omzet"], ascending=[False, False]).reset_index(drop=True)

    canon_list = []  # list of (canon_title, canon_norm, canon_sku)
    t2_map = {}

    for _, row in stats_t2.iterrows():
        cur_title = row["_produk"]
        cur_norm = row["_norm"]
        cur_sku = row["Sku"]
        matched_canon = None

        for c_title, c_norm, c_sku in canon_list:
            # Jika keduanya punya SKU Induk yang terisi dan BERBEDA, jangan digabung
            if cur_sku and c_sku and cur_sku != c_sku:
                continue
            if is_same_edited_title(cur_norm, c_norm):
                matched_canon = c_title
                break

        if matched_canon is not None:
            t2_map[cur_norm] = matched_canon
            if cur_norm != norm_text(matched_canon):
                merge_logs.append(
                    {
                        "Judul Lama / Terpecah": cur_title,
                        "Digabung Ke Judul Utama": matched_canon,
                        "Alasan Gabung": "Judul mirip (beda 1-2 kata, angka sama)",
                    }
                )
        else:
            canon_list.append((cur_title, cur_norm, cur_sku))
            t2_map[cur_norm] = cur_title

    df_out["_pnorm_step1"] = df_out["_produk"].map(norm_text)
    df_out["_produk"] = df_out["_pnorm_step1"].map(lambda x: t2_map.get(x, None)).fillna(df_out["_produk"])
    df_out["_pnorm"] = df_out["_produk"].map(norm_text)

    # Peta final dari SEMUA judul asli (sebelum gabung) -> judul utama (norm)
    norm_to_canon_norm = dict(zip(df_out["_pnorm_asli"], df_out["_pnorm"]))
    df_out.drop(columns=["_pnorm_step1"], inplace=True)

    return df_out, norm_to_canon_norm, merge_logs


def match_nama_iklan_ke_produk(ad_norm, ringkas_pnorms, norm_to_canon_norm=None):
    """Mencocokkan satu nama iklan (sudah dibersihkan) ke satu produk terbaik di ringkas."""
    if not ad_norm:
        return None
    # 1. Cocok langsung dengan judul utama
    if ad_norm in ringkas_pnorms:
        return ad_norm
    # 2. Cocok dengan judul lama sebelum auto-gabung
    if norm_to_canon_norm and ad_norm in norm_to_canon_norm:
        c = norm_to_canon_norm[ad_norm]
        if c in ringkas_pnorms:
            return c
    # 3. Cocok dengan judul yang hanya beda 1-2 kata (aman, angka wajib sama)
    kandidat_edit = [p for p in ringkas_pnorms if is_same_edited_title(ad_norm, p)]
    if len(kandidat_edit) == 1:
        return kandidat_edit[0]
    if len(kandidat_edit) > 1:
        return max(kandidat_edit, key=lambda p: SequenceMatcher(None, ad_norm, p).ratio())
    # 4. Prefix match ketat (khusus nama iklan yang terpotong ujungnya oleh Shopee >= 30 karakter)
    if len(ad_norm) >= 30:
        pref_hits = [
            p for p in ringkas_pnorms
            if (p.startswith(ad_norm) or (len(p) >= 30 and ad_norm.startswith(p)))
        ]
        if len(pref_hits) == 1:
            return pref_hits[0]
        if len(pref_hits) > 1:
            return max(pref_hits, key=lambda p: SequenceMatcher(None, ad_norm, p).ratio())
    return None


def clean_single_number(v):
    s = str(v).strip()
    if not s or s.lower() in ("nan", "none", "-"):
        return 0.0
    if re.search(r"\d\s*[-–]\s*[^\s]", s):
        bagian = re.split(r"\s*[-–]\s*", s)
        angka_valid = [clean_single_number(b) for b in bagian if clean_single_number(b) > 0]
        if angka_valid:
            return min(angka_valid)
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


def parse_rupiah(series):
    return series.apply(clean_single_number)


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


def cari_kolom_kompensasi_roas(columns):
    cols_lower = {str(c).strip().lower(): c for c in columns}
    prioritas_exact = [
        "jumlah kompensasi",
        "nilai kompensasi",
        "total kompensasi",
        "kompensasi proteksi roas",
        "kompensasi saldo iklan",
        "saldo iklan gratis",
        "saldo gratis",
        "pengembalian saldo",
        "jumlah pengembalian",
        "nominal kompensasi",
        "compensation amount",
        "roas protection credit",
        "free ads credit",
        "credit amount",
        "kompensasi",
        "compensation",
        "rebate",
        "kredit iklan",
    ]
    for k in prioritas_exact:
        if k in cols_lower:
            return cols_lower[k]

    larangan = [
        "%", "persen", "target", "aktual", "actual", "pesanan", "order",
        "klik", "click", "produk terjual", "dilihat", "impression",
        "omzet", "penjualan", "gmv", "biaya iklan", "pengeluaran", "expense",
    ]
    for cl, orig in cols_lower.items():
        if any(
            k in cl
            for k in ["kompensasi", "compensation", "saldo gratis", "kredit", "credit", "rebate", "pengembalian"]
        ) and not any(x in cl for x in larangan):
            return orig

    for cl, orig in cols_lower.items():
        if any(k in cl for k in ["perubahan saldo", "nominal", "amount", "pemasukan", "jumlah (rp)", "jumlah"]) and not any(
            x in cl for x in larangan
        ):
            return orig
    return None


def baca_laporan_iklan(uploaded_ads):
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


def baca_laporan_proteksi_roas(uploaded_roas):
    def is_header_roas(txt):
        has_val = any(
            k in txt
            for k in [
                "kompensasi",
                "compensation",
                "saldo gratis",
                "free ads",
                "kredit",
                "credit",
                "rebate",
                "perubahan saldo",
                "pengembalian",
                "nominal",
                "amount",
                "jumlah",
            ]
        )
        has_ctx = any(
            k in txt
            for k in [
                "nama iklan",
                "nama produk",
                "product name",
                "ad name",
                "kode produk",
                "id iklan",
                "tanggal",
                "waktu",
                "date",
                "time",
                "status",
                "transaksi",
                "periode",
                "urutan",
            ]
        )
        return has_val and has_ctx

    if uploaded_roas.name.lower().endswith(".csv"):
        raw = uploaded_roas.getvalue()
        try:
            text = raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            text = raw.decode("latin1")
        lines = text.splitlines()
        header_idx = 0
        for i, line in enumerate(lines[:40]):
            if is_header_roas(line.lower()):
                header_idx = i
                break
        header_line = lines[header_idx] if lines else ""
        sep = ";" if header_line.count(";") > header_line.count(",") else ","
        df_r = pd.read_csv(
            io.StringIO("\n".join(lines[header_idx:])), sep=sep, dtype=str
        )
        df_r.columns = [str(c).strip() for c in df_r.columns]
        return df_r

    excel_r = pd.ExcelFile(uploaded_roas)
    chosen_df = None
    chosen_header = 0
    for sname in excel_r.sheet_names:
        raw_df = pd.read_excel(excel_r, sheet_name=sname, header=None, dtype=str)
        for i in range(min(40, len(raw_df))):
            row_txt = " ".join(raw_df.iloc[i].fillna("").astype(str).tolist()).lower()
            if is_header_roas(row_txt):
                chosen_df = raw_df
                chosen_header = i
                break
        if chosen_df is not None:
            break

    if chosen_df is None:
        chosen_df = pd.read_excel(excel_r, sheet_name=0, header=None, dtype=str)
        chosen_header = 0

    df_r = chosen_df.iloc[chosen_header + 1 :].copy().reset_index(drop=True)
    df_r.columns = [str(c).strip() for c in chosen_df.iloc[chosen_header].tolist()]
    return df_r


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


# =========================================================
# FUNGSI KALKULATOR HARGA JUAL & UNTUNG
# =========================================================
def bulatkan_harga(harga, mode):
    if harga <= 0:
        return 0.0
    if mode == "Naik ke Rp 100":
        return float(math.ceil(harga / 100.0) * 100)
    if mode == "Naik ke Rp 500":
        return float(math.ceil(harga / 500.0) * 500)
    if mode == "Naik ke Rp 1.000":
        return float(math.ceil(harga / 1000.0) * 1000)
    if mode == "Harga Psikologis (...900)":
        if harga <= 900:
            return 900.0
        return float(math.ceil((harga - 900.0) / 1000.0) * 1000 + 900)
    return round(float(harga), 0)


def hitung_rincian_harga(
    hpp,
    biaya_packing,
    biaya_proses_order,
    cadangan_retur_paket,
    min_beli,
    p_admin,
    p_gox,
    p_pajak,
    p_aff,
    p_iklan,
    p_voucher,
    mode_target,
    nilai_target,
    mode_bulat,
    persen_diskon_coret=0.0,
):
    min_beli = max(1, int(min_beli))
    biaya_proses_pcs = biaya_proses_order / min_beli
    cadangan_retur_pcs = cadangan_retur_paket / min_beli
    biaya_tetap = hpp + biaya_packing + biaya_proses_pcs + cadangan_retur_pcs

    total_persen_biaya = p_admin + p_gox + p_pajak + p_aff + p_iklan + p_voucher
    r = total_persen_biaya / 100.0
    r_non_iklan = (p_admin + p_gox + p_pajak + p_aff + p_voucher) / 100.0

    if r >= 1.0:
        return {
            "error": f"Total potongan ({total_persen_biaya:.1f}%) mencapai 100% atau lebih. Tidak mungkin untung."
        }

    harga_bep = biaya_tetap / (1.0 - r)

    if mode_target == "Nominal Rupiah (Rp)":
        harga_mentah = (biaya_tetap + nilai_target) / (1.0 - r)
    else:
        m = nilai_target / 100.0
        if (r + m) >= 1.0:
            return {
                "error": (
                    f"Total potongan ({total_persen_biaya:.1f}%) + Target Margin ({nilai_target:.1f}%) "
                    f"= {total_persen_biaya + nilai_target:.1f}% (harus di bawah 100%)."
                )
            }
        harga_mentah = biaya_tetap / (1.0 - r - m)

    harga_jual = bulatkan_harga(harga_mentah, mode_bulat)

    rp_admin = harga_jual * (p_admin / 100.0)
    rp_gox = harga_jual * (p_gox / 100.0)
    rp_pajak = harga_jual * (p_pajak / 100.0)
    rp_aff = harga_jual * (p_aff / 100.0)
    rp_iklan = harga_jual * (p_iklan / 100.0)
    rp_voucher = harga_jual * (p_voucher / 100.0)
    total_potongan_persen = rp_admin + rp_gox + rp_pajak + rp_aff + rp_iklan + rp_voucher
    profit_bersih = harga_jual - biaya_tetap - total_potongan_persen
    profit_per_order = profit_bersih * min_beli
    total_belanja_min = harga_jual * min_beli
    margin_persen = (profit_bersih / harga_jual * 100.0) if harga_jual > 0 else 0.0

    max_acos = (
        ((harga_jual * (1.0 - r_non_iklan) - biaya_tetap) / harga_jual * 100.0)
        if harga_jual > 0
        else 0.0
    )

    if 0 < persen_diskon_coret < 99:
        harga_coret = bulatkan_harga(
            harga_jual / (1.0 - persen_diskon_coret / 100.0), mode_bulat
        )
    else:
        harga_coret = harga_jual

    return {
        "error": None,
        "min_beli": min_beli,
        "biaya_proses_pcs": biaya_proses_pcs,
        "cadangan_retur_pcs": cadangan_retur_pcs,
        "biaya_tetap": biaya_tetap,
        "total_persen_biaya": total_persen_biaya,
        "harga_bep": math.ceil(harga_bep),
        "harga_bep_bulat": bulatkan_harga(harga_bep, mode_bulat),
        "harga_mentah": harga_mentah,
        "harga_jual": harga_jual,
        "harga_coret": harga_coret,
        "total_belanja_min": total_belanja_min,
        "rp_admin": rp_admin,
        "rp_gox": rp_gox,
        "rp_pajak": rp_pajak,
        "rp_aff": rp_aff,
        "rp_iklan": rp_iklan,
        "rp_voucher": rp_voucher,
        "total_potongan_persen": total_potongan_persen,
        "profit_bersih": profit_bersih,
        "profit_per_order": profit_per_order,
        "margin_persen": margin_persen,
        "max_acos": max_acos,
    }


def simulasi_harga_manual(
    harga_uji,
    hpp,
    biaya_packing,
    biaya_proses_order,
    cadangan_retur_paket,
    min_beli,
    p_admin,
    p_gox,
    p_pajak,
    p_aff,
    p_iklan,
    p_voucher,
):
    min_beli = max(1, int(min_beli))
    biaya_proses_pcs = biaya_proses_order / min_beli
    cadangan_retur_pcs = cadangan_retur_paket / min_beli
    biaya_tetap = hpp + biaya_packing + biaya_proses_pcs + cadangan_retur_pcs

    r = (p_admin + p_gox + p_pajak + p_aff + p_iklan + p_voucher) / 100.0
    r_non_iklan = (p_admin + p_gox + p_pajak + p_aff + p_voucher) / 100.0
    potongan_rp = harga_uji * r
    profit = harga_uji - biaya_tetap - potongan_rp
    margin = (profit / harga_uji * 100.0) if harga_uji > 0 else 0.0
    max_acos = (
        ((harga_uji * (1.0 - r_non_iklan) - biaya_tetap) / harga_uji * 100.0)
        if harga_uji > 0
        else 0.0
    )

    biaya_paket_tetap = biaya_proses_order + cadangan_retur_paket
    kontribusi_per_pcs = harga_uji * (1.0 - r) - hpp - biaya_packing
    if kontribusi_per_pcs <= 0:
        min_beli_bep = None
    else:
        min_beli_bep = max(1, math.ceil(biaya_paket_tetap / kontribusi_per_pcs))

    return profit, margin, max_acos, potongan_rp, min_beli_bep, kontribusi_per_pcs


def hitung_harga_masuk_akal(
    harga_komp,
    res_target,
    hpp,
    biaya_packing,
    biaya_proses_order,
    cadangan_retur_paket,
    min_beli,
    p_admin,
    p_gox,
    p_pajak,
    p_aff,
    p_iklan,
    p_voucher,
    mode_bulat,
):
    if res_target["error"]:
        return {
            "harga_masuk_akal": 0.0,
            "profit_ma": -1.0,
            "margin_ma": 0.0,
            "status_singkat": "ERROR BIAYA",
            "saran": res_target["error"],
            "warna": "loss",
        }

    h_target = res_target["harga_jual"]
    h_bep = res_target["harga_bep"]
    h_bep_bulat = res_target["harga_bep_bulat"]

    if harga_komp <= 0:
        return {
            "harga_masuk_akal": h_target,
            "profit_ma": res_target["profit_bersih"],
            "margin_ma": res_target["margin_persen"],
            "status_singkat": "SESUAI TARGET (Belum ada kompetitor)",
            "saran": "Isi Harga Kompetitor untuk cek apakah harga ini masuk akal di pasaran.",
            "warna": "primary",
        }

    if h_target <= harga_komp:
        selisih = harga_komp - h_target
        if selisih >= 2000:
            saran = (
                f"Sangat kompetitif! Lebih murah Rp {selisih:,.0f} dari kompetitor. "
                f"Bisa tetap di Rp {h_target:,.0f} biar cepat laku, atau naikkan sampai Rp {harga_komp - 500:,.0f} biar margin makin tebal."
            )
            status_s = "SANGAT KOMPETITIF (Bisa naik tipis)"
        elif selisih > 0:
            saran = f"Harga target sudah lebih murah Rp {selisih:,.0f} dari kompetitor & tetap capai target untung."
            status_s = "MASUK AKAL (Unggul dari pasar)"
        else:
            saran = "Harga target pas sama dengan kompetitor dan sudah sesuai target untung."
            status_s = "MASUK AKAL (Setara pasar)"
        return {
            "harga_masuk_akal": h_target,
            "profit_ma": res_target["profit_bersih"],
            "margin_ma": res_target["margin_persen"],
            "status_singkat": status_s,
            "saran": saran,
            "warna": "profit",
        }

    if harga_komp >= h_bep:
        p_k, m_k, _, _, _, _ = simulasi_harga_manual(
            harga_uji=harga_komp,
            hpp=hpp,
            biaya_packing=biaya_packing,
            biaya_proses_order=biaya_proses_order,
            cadangan_retur_paket=cadangan_retur_paket,
            min_beli=min_beli,
            p_admin=p_admin,
            p_gox=p_gox,
            p_pajak=p_pajak,
            p_aff=p_aff,
            p_iklan=p_iklan,
            p_voucher=p_voucher,
        )
        return {
            "harga_masuk_akal": harga_komp,
            "profit_ma": p_k,
            "margin_ma": m_k,
            "status_singkat": "KOMPROMI IKUT PASAR (Untung tipis)",
            "saran": (
                f"Harga target Rp {h_target:,.0f} lebih mahal dari pasar. "
                f"Paling masuk akal ikut pasar di Rp {harga_komp:,.0f} (masih untung Rp {p_k:,.0f}/pcs, margin {m_k:.1f}%)."
            ),
            "warna": "warn",
        }

    _, _, _, _, min_beli_bep_komp, _ = simulasi_harga_manual(
        harga_uji=harga_komp,
        hpp=hpp,
        biaya_packing=biaya_packing,
        biaya_proses_order=biaya_proses_order,
        cadangan_retur_paket=cadangan_retur_paket,
        min_beli=min_beli,
        p_admin=p_admin,
        p_gox=p_gox,
        p_pajak=p_pajak,
        p_aff=p_aff,
        p_iklan=p_iklan,
        p_voucher=p_voucher,
    )

    if min_beli_bep_komp is not None and min_beli_bep_komp <= 20:
        p_naik, m_naik, _, _, _, _ = simulasi_harga_manual(
            harga_uji=harga_komp,
            hpp=hpp,
            biaya_packing=biaya_packing,
            biaya_proses_order=biaya_proses_order,
            cadangan_retur_paket=cadangan_retur_paket,
            min_beli=min_beli_bep_komp,
            p_admin=p_admin,
            p_gox=p_gox,
            p_pajak=p_pajak,
            p_aff=p_aff,
            p_iklan=p_iklan,
            p_voucher=p_voucher,
        )
        return {
            "harga_masuk_akal": harga_komp,
            "profit_ma": p_naik,
            "margin_ma": m_naik,
            "status_singkat": f"NAIKKAN MIN. BELI -> {min_beli_bep_komp} PCS",
            "saran": (
                f"Di Min. Beli {min_beli} pcs, ikut kompetitor Rp {harga_komp:,.0f} bakal RUGI. "
                f"Solusi masuk akal: jual di Rp {harga_komp:,.0f} tapi wajib pasang Min. Beli {min_beli_bep_komp} pcs "
                f"(profit Rp {p_naik:,.0f}/pcs) atau tetap Min. Beli {min_beli} pcs di harga aman Rp {h_bep_bulat:,.0f}."
            ),
            "warna": "warn",
        }

    p_bep, m_bep, _, _, _, _ = simulasi_harga_manual(
        harga_uji=h_bep_bulat,
        hpp=hpp,
        biaya_packing=biaya_packing,
        biaya_proses_order=biaya_proses_order,
        cadangan_retur_paket=cadangan_retur_paket,
        min_beli=min_beli,
        p_admin=p_admin,
        p_gox=p_gox,
        p_pajak=p_pajak,
        p_aff=p_aff,
        p_iklan=p_iklan,
        p_voucher=p_voucher,
    )
    return {
        "harga_masuk_akal": h_bep_bulat,
        "profit_ma": p_bep,
        "margin_ma": m_bep,
        "status_singkat": "PERANG HARGA (Jangan ikut pasar!)",
        "saran": (
            f"Kompetitor jual Rp {harga_komp:,.0f} (di bawah BEP Rp {h_bep:,.0f} — rugi walau Min. Beli dinaikkan). "
            f"Batas bawah masuk akal tetap di Rp {h_bep_bulat:,.0f}, atau tekan HPP/kurangi iklan/bundling produk."
        ),
        "warna": "loss",
    }


# =========================================================
# SIDEBAR: PENGATURAN BIAYA SHOPEE (SINKRON UNTUK SEMUA TAB)
# =========================================================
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
        help="Di Laporan Profit dipakai jika tidak upload file Affiliate (#4). Di Kalkulator Harga dipakai sebagai default komisi affiliate.",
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
        help="Rata-rata biaya ongkir retur + packing/lakban per paket retur.",
    )

    with st.expander("Pengaturan Kalkulator Harga (Tab 2 & 3)"):
        persen_iklan_calc = st.number_input(
            "Budget Iklan / Target ACOS (%)",
            min_value=0.0,
            max_value=80.0,
            value=10.0,
            step=0.5,
            help="Alokasi biaya iklan di Kalkulator Harga Jual. Ubah ke 0 jika produk organik.",
        )
        persen_voucher_calc = st.number_input(
            "Voucher Toko / Promo Penjual (%)",
            min_value=0.0,
            max_value=50.0,
            value=0.0,
            step=0.5,
        )
        biaya_packing_calc = st.number_input(
            "Biaya Packing / Lakban per Pcs (Rp)",
            min_value=0,
            value=500,
            step=100,
        )
        persen_retur_calc = st.number_input(
            "Risiko Retur (%)",
            min_value=0.0,
            max_value=50.0,
            value=2.0,
            step=0.5,
            help="Estimasi % paket retur (misal 2% dari Biaya Retur per Paket di atas).",
        )
        mode_bulat_calc = st.selectbox(
            "Pembulatan Harga Jual:",
            [
                "Naik ke Rp 100",
                "Naik ke Rp 500",
                "Naik ke Rp 1.000",
                "Harga Psikologis (...900)",
                "Tanpa Pembulatan",
            ],
            index=0,
        )

    cadangan_retur_paket_calc = biaya_retur_default * (persen_retur_calc / 100.0)

    st.divider()
    st.markdown(
        "<h3 style='color:#EE4D2D; margin-top:0;'>Tampilan Laporan Profit</h3>",
        unsafe_allow_html=True,
    )
    gabung_ganti_judul = st.checkbox(
        "Gabungkan produk ganti judul / SKU Induk sama",
        value=True,
        help="Otomatis menggabungkan produk yang sempat diedit judulnya (misal tambah/hapus 1-2 kata) atau punya SKU Induk sama agar biaya iklan tidak menumpuk di satu baris.",
    )
    pisah_variasi = st.checkbox(
        "Pisahkan per Variasi (STD, Jumbo, dll)",
        value=True,
        help="Centang agar tiap variasi produk tampil terpisah dan bisa diisi HPP berbeda.",
    )
    masukkan_iklan_boncos = st.checkbox(
        "Potong iklan produk 0 penjualan dari Total Profit",
        value=True,
    )
    masukkan_retur_tanpa_penjualan = st.checkbox(
        "Potong biaya retur produk 0 penjualan dari Total Profit",
        value=True,
    )
    masukkan_aff_lain = st.checkbox(
        "Potong komisi affiliate di luar pesanan selesai",
        value=False,
    )

    st.divider()
    st.markdown(
        "<h3 style='color:#EE4D2D; margin-top:0;'>Master HPP (.xlsx / .csv)</h3>",
        unsafe_allow_html=True,
    )
    st.caption("Upload Master HPP biar HPP ribuan produk langsung terisi otomatis di Tab Laporan Profit.")
    file_hpp = st.file_uploader(
        "Upload Master HPP (.xlsx atau .csv)", type=["xlsx", "csv"]
    )


# =========================================================
# 3 TAB UTAMA (LAPORAN PROFIT + KALKULATOR UNTUNG/HARGA)
# =========================================================
tab_laporan, tab_calc_satuan, tab_calc_massal = st.tabs(
    [
        "1. Laporan Profit Shopee (Auto 5 File)",
        "2. Kalkulator Untung & Harga Jual (Satuan)",
        "3. Kalkulator Harga Jual Massal (Excel)",
    ]
)

# =========================================================
# TAB 1: LAPORAN PROFIT SHOPEE (AUTO 5 FILE + AUTO-GABUNG PRODUK)
# =========================================================
with tab_laporan:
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

    u3, u4, u5 = st.columns(3)
    with u3:
        uploaded_retur = st.file_uploader(
            "3. Laporan Retur / Pengembalian (Opsional)",
            type=["xlsx", "csv"],
            help="Pesanan Saya -> Pengembalian/Pembatalan -> Pengembalian Barang/Dana -> Export",
        )
    with u4:
        uploaded_aff = st.file_uploader(
            "4. Laporan Affiliate / AMS (Opsional)",
            type=["xlsx", "csv"],
            help="Penghasilan Saya (Sudah Dilepas) ATAU Affiliate Marketing Solution -> Laporan Konversi",
        )
    with u5:
        uploaded_roas = st.file_uploader(
            "5. File Proteksi ROAS / Kompensasi (Opsional)",
            type=["xlsx", "csv"],
            help="Upload file export Proteksi ROAS / Riwayat Kompensasi Saldo Iklan Shopee — otomatis mengurangi Total Biaya Iklan & menambah Profit Bersih!",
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
        def_sku_induk = cari_kolom(cols, ["SKU Induk", "Parent SKU", "Kode Produk", "Product ID"])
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
        else:
            with st.expander("Sesuaikan Nama Kolom Pesanan (Opsional)"):
                c1, c2 = st.columns(2)
                kolom_order = c1.selectbox(
                    "Kolom No. Pesanan:", cols, index=cols.index(def_order) if def_order else 0
                )
                kolom_produk = c2.selectbox(
                    "Kolom Nama Produk:", cols, index=cols.index(def_produk)
                )
                opsi_sku = ["(Tidak ada / Auto deteksi judul saja)"] + cols
                idx_sku = opsi_sku.index(def_sku_induk) if def_sku_induk in opsi_sku else 0
                sel_sku = c1.selectbox("Kolom SKU Induk / Kode Produk:", opsi_sku, index=idx_sku)
                kolom_sku_induk = None if sel_sku.startswith("(Tidak ada") else sel_sku

                kolom_variasi = (
                    c2.selectbox("Kolom Nama Variasi:", cols, index=cols.index(def_variasi))
                    if def_variasi
                    else None
                )
                kolom_qty = c1.selectbox(
                    "Kolom Jumlah Terjual (Qty):", cols, index=cols.index(def_qty)
                )
                kolom_omzet = c2.selectbox(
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
            else:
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

                # --- AUTO-GABUNG PRODUK GANTI JUDUL / SKU INDUK SAMA ---
                merge_logs = []
                norm_to_canon_norm = {}
                if gabung_ganti_judul:
                    data, norm_to_canon_norm, merge_logs = gabungkan_produk_ganti_judul(
                        data, kol_sku_induk=kolom_sku_induk
                    )
                else:
                    data["_pnorm"] = data["_produk"].map(norm_text)
                    data["_sku_induk"] = (
                        data[kolom_sku_induk].fillna("").astype(str).str.strip()
                        if kolom_sku_induk and kolom_sku_induk in data.columns
                        else ""
                    )
                    norm_to_canon_norm = dict(zip(data["_pnorm"], data["_pnorm"]))

                # Peta Kode Produk / SKU Induk -> _pnorm utama (untuk pencocokan iklan berbasis ID)
                sku_to_pnorm = {}
                for sku_v, p_n in zip(data["_sku_induk"], data["_pnorm"]):
                    if sku_v and sku_v not in ("-", "0", "nan", "none"):
                        sku_to_pnorm[sku_v] = p_n

                if merge_logs:
                    with st.expander(
                        f"Auto-Gabung Produk: {len(merge_logs)} judul terpecah otomatis disatukan (Klik untuk lihat detail)"
                    ):
                        st.caption(
                            "Produk dengan SKU Induk sama atau judul yang sempat diedit 1–2 kata sudah digabung otomatis supaya biaya iklan tidak menumpuk di satu baris."
                        )
                        st.dataframe(
                            pd.DataFrame(merge_logs),
                            use_container_width=True,
                            hide_index=True,
                        )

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
                ringkas["Proteksi ROAS (Rp)"] = 0.0
                ringkas["Affiliate (%)"] = float(persen_affiliate)
                ringkas["Retur (Pcs)"] = 0.0
                ringkas["Biaya Retur (Rp)"] = 0.0

                ringkas_pnorms_set = set(ringkas["Nama Produk"].map(norm_text).unique())

                # --- MUAT MASTER HPP (SUPPORT JUDUL LAMA & BARU) ---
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
                            df_hpp["_p_raw"] = df_hpp[col_p].fillna("").astype(str).map(norm_text)
                            df_hpp["_p"] = df_hpp["_p_raw"].map(
                                lambda x: norm_to_canon_norm.get(x, x)
                            )
                            df_hpp["_h"] = parse_rupiah(df_hpp[col_h])
                            df_hpp["_i"] = parse_rupiah(df_hpp[col_i]) if col_i else 0.0
                            df_hpp["_a"] = parse_rupiah(df_hpp[col_a]) if col_a else 0.0
                            pakai_aff_master = bool(col_a and (df_hpp["_a"] > 0).any())

                            # Prioritaskan nilai HPP > 0 jika ada 2 judul lama & baru di Master HPP
                            df_hpp_sorted = df_hpp.sort_values("_h", ascending=True)

                            if pakai_variasi and col_v:
                                df_hpp_sorted["_v"] = (
                                    df_hpp_sorted[col_v]
                                    .fillna("-")
                                    .astype(str)
                                    .map(norm_text)
                                    .replace({"": "-", "nan": "-"})
                                )
                                map_hpp = dict(
                                    zip(zip(df_hpp_sorted["_p"], df_hpp_sorted["_v"]), df_hpp_sorted["_h"])
                                )
                                map_iklan = dict(
                                    zip(zip(df_hpp_sorted["_p"], df_hpp_sorted["_v"]), df_hpp_sorted["_i"])
                                )
                                map_aff = dict(
                                    zip(zip(df_hpp_sorted["_p"], df_hpp_sorted["_v"]), df_hpp_sorted["_a"])
                                )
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
                                map_hpp = dict(zip(df_hpp_sorted["_p"], df_hpp_sorted["_h"]))
                                map_iklan = dict(zip(df_hpp_sorted["_p"], df_hpp_sorted["_i"]))
                                map_aff = dict(zip(df_hpp_sorted["_p"], df_hpp_sorted["_a"]))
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

                # --- BACA & COCOKKAN LAPORAN IKLAN SHOPEE (BERSIH [5] + MATCH PRESISI) ---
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
                        def_ads_kode = cari_kolom(ads_cols, ["Kode Produk", "Product ID", "SKU Induk"])
                        def_ads_biaya = cari_kolom_biaya_iklan(ads_cols)

                        if not def_ads_nama or not def_ads_biaya:
                            st.error("Kolom 'Nama Iklan' atau 'Biaya' tidak ditemukan di file Iklan Shopee.")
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

                            ads_clean = df_ads.copy()
                            ads_clean["_nama_asli"] = (
                                ads_clean[kol_ads_nama].fillna("").astype(str).str.strip()
                            )
                            ads_clean["_norm"] = ads_clean["_nama_asli"].map(
                                lambda x: norm_text(clean_ad_name(x))
                            )
                            ads_clean["_kode"] = (
                                ads_clean[def_ads_kode].fillna("").astype(str).str.strip()
                                if def_ads_kode
                                else ""
                            )
                            ads_clean["_biaya"] = parse_rupiah(ads_clean[kol_ads_biaya])

                            ads_clean = ads_clean[
                                (ads_clean["_norm"] != "")
                                & (~ads_clean["_norm"].isin(["total", "ringkasan", "keseluruhan", "jumlah", "-", "nan"]))
                                & (ads_clean["_biaya"] > 0)
                            ]

                            ads_grouped = (
                                ads_clean.groupby("_norm", as_index=False)
                                .agg(
                                    Nama_Iklan=("_nama_asli", "first"),
                                    Kode=("_kode", "first"),
                                    Biaya_Rp=("_biaya", "sum"),
                                )
                            )

                            produk_biaya_map = {}
                            unmatched_ad_rows = []
                            jml_iklan_cocok = 0

                            for _, arow in ads_grouped.iterrows():
                                a_norm = arow["_norm"]
                                a_kode = arow["Kode"]
                                a_biaya = arow["Biaya_Rp"]

                                target_pnorm = None
                                if a_kode and a_kode in sku_to_pnorm:
                                    cand = sku_to_pnorm[a_kode]
                                    if cand in ringkas_pnorms_set:
                                        target_pnorm = cand
                                if target_pnorm is None:
                                    target_pnorm = match_nama_iklan_ke_produk(
                                        a_norm, ringkas_pnorms_set, norm_to_canon_norm
                                    )

                                if target_pnorm is not None:
                                    produk_biaya_map[target_pnorm] = (
                                        produk_biaya_map.get(target_pnorm, 0.0) + a_biaya
                                    )
                                    jml_iklan_cocok += 1
                                else:
                                    unmatched_ad_rows.append(
                                        {
                                            "Nama Iklan (0 Penjualan / Nama Beda)": arow["Nama_Iklan"],
                                            "Biaya Iklan (Rp)": a_biaya,
                                        }
                                    )

                            ringkas["_pnorm"] = ringkas["Nama Produk"].map(norm_text)
                            omzet_per_produk = ringkas.groupby("_pnorm")["Omzet (Rp)"].transform("sum")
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

                            if unmatched_ad_rows:
                                df_iklan_boncos = pd.DataFrame(unmatched_ad_rows)
                                total_iklan_boncos = df_iklan_boncos["Biaya Iklan (Rp)"].sum()

                            st.success(
                                f"Laporan Iklan terbaca! {jml_iklan_cocok} iklan cocok otomatis ke produk "
                                f"(Total biaya iklan kotor di file: Rp {ads_grouped['Biaya_Rp'].sum():,.0f})."
                            )
                    except Exception as e:
                        st.error(f"Gagal membaca file Iklan Shopee: {e}")

                # --- BACA & COCOKKAN FILE PROTEKSI ROAS (#5) ---
                total_roas_tambahan = 0.0
                df_roas_detail = pd.DataFrame()
                roas_otomatis_aktif = False

                if uploaded_roas is not None:
                    try:
                        df_roas_raw = baca_laporan_proteksi_roas(uploaded_roas)
                        roas_cols = list(df_roas_raw.columns)

                        def_roas_nom = cari_kolom_kompensasi_roas(roas_cols)
                        def_roas_nama = cari_kolom(
                            roas_cols,
                            ["Nama Iklan", "Nama Produk", "Product Name", "Ad Name", "Judul Produk"],
                        )
                        def_roas_kode = cari_kolom(roas_cols, ["Kode Produk", "Product ID", "SKU Induk"])
                        def_roas_status = cari_kolom(
                            roas_cols,
                            ["Status", "Status Kompensasi", "Status Klaim", "Status Pengembalian"],
                        )
                        def_roas_tipe = cari_kolom(
                            roas_cols,
                            ["Jenis Transaksi", "Tipe Transaksi", "Deskripsi", "Keterangan", "Transaction Type", "Type"],
                        )

                        if not def_roas_nom:
                            st.error(
                                "Kolom nominal kompensasi Proteksi ROAS tidak ditemukan otomatis di file #5."
                            )
                            st.write("Kolom yang terbaca di file Proteksi ROAS:", roas_cols)
                        else:
                            with st.expander("Sesuaikan Kolom File Proteksi ROAS (Opsional)"):
                                rc1, rc2 = st.columns(2)
                                kol_roas_nom = rc1.selectbox(
                                    "Kolom Nominal Kompensasi ROAS (Rp):",
                                    roas_cols,
                                    index=roas_cols.index(def_roas_nom),
                                )
                                opsi_nama_roas = ["(Tidak ada / Hitung total gabungan)"] + roas_cols
                                idx_nama_roas = (
                                    opsi_nama_roas.index(def_roas_nama)
                                    if def_roas_nama in opsi_nama_roas
                                    else 0
                                )
                                sel_roas_nama = rc2.selectbox(
                                    "Kolom Nama Iklan / Produk (Opsional):",
                                    opsi_nama_roas,
                                    index=idx_nama_roas,
                                )
                                kol_roas_nama = None if sel_roas_nama.startswith("(Tidak ada") else sel_roas_nama

                                opsi_status_roas = ["(Jangan filter status)"] + roas_cols
                                idx_st_roas = (
                                    opsi_status_roas.index(def_roas_status)
                                    if def_roas_status in opsi_status_roas
                                    else 0
                                )
                                sel_roas_status = rc1.selectbox(
                                    "Kolom Status (Opsional):",
                                    opsi_status_roas,
                                    index=idx_st_roas,
                                )
                                kol_roas_status = None if sel_roas_status.startswith("(Jangan") else sel_roas_status

                                opsi_tipe_roas = ["(Jangan filter jenis transaksi)"] + roas_cols
                                idx_tp_roas = (
                                    opsi_tipe_roas.index(def_roas_tipe)
                                    if def_roas_tipe in opsi_tipe_roas
                                    else 0
                                )
                                sel_roas_tipe = rc2.selectbox(
                                    "Kolom Jenis/Deskripsi Transaksi (Opsional):",
                                    opsi_tipe_roas,
                                    index=idx_tp_roas,
                                )
                                kol_roas_tipe = None if sel_roas_tipe.startswith("(Jangan") else sel_roas_tipe

                            roas_clean = df_roas_raw.copy()
                            first_col = roas_cols[0]
                            roas_clean = roas_clean[
                                ~roas_clean[first_col]
                                .fillna("")
                                .astype(str)
                                .map(norm_text)
                                .isin(["total", "ringkasan", "keseluruhan", "jumlah"])
                            ].copy()

                            if kol_roas_tipe:
                                tp_low = roas_clean[kol_roas_tipe].fillna("").astype(str).str.lower()
                                mask_roas_tp = tp_low.str.contains(
                                    "proteksi|roas|kompensasi|compensation|rebate|gratis|pengembalian|klaim"
                                )
                                if mask_roas_tp.any():
                                    roas_clean = roas_clean[mask_roas_tp].copy()

                            if kol_roas_status:
                                st_low = roas_clean[kol_roas_status].fillna("").astype(str).str.lower()
                                roas_clean = roas_clean[
                                    ~st_low.str.contains(
                                        "gagal|ditolak|batal|cancel|tidak memenuhi|ineligible|rejected|failed|kedaluwarsa|expired"
                                    )
                                ].copy()

                            roas_clean["_roas_rp"] = parse_rupiah(roas_clean[kol_roas_nom]).abs()
                            roas_clean = roas_clean[roas_clean["_roas_rp"] > 0].copy()

                            if roas_clean.empty:
                                st.warning(
                                    "File Proteksi ROAS terbaca, tapi tidak ada nominal kompensasi (> Rp 0) yang valid. "
                                    "Cek pilihan kolom di menu 'Sesuaikan Kolom File Proteksi ROAS' di atas."
                                )
                            else:
                                total_roas_file = roas_clean["_roas_rp"].sum()
                                roas_otomatis_aktif = True

                                detail_cols = [c for c in [kol_roas_nama, kol_roas_tipe, kol_roas_status] if c]
                                df_roas_detail = roas_clean[detail_cols + ["_roas_rp"]].rename(
                                    columns={"_roas_rp": "Kompensasi Proteksi ROAS (Rp)"}
                                )

                                if kol_roas_nama:
                                    roas_clean["_nama_asli"] = (
                                        roas_clean[kol_roas_nama].fillna("").astype(str).str.strip()
                                    )
                                    roas_clean["_norm"] = roas_clean["_nama_asli"].map(
                                        lambda x: norm_text(clean_ad_name(x))
                                    )
                                    roas_clean["_kode"] = (
                                        roas_clean[def_roas_kode].fillna("").astype(str).str.strip()
                                        if def_roas_kode
                                        else ""
                                    )
                                    roas_clean_valid = roas_clean[
                                        (roas_clean["_norm"] != "")
                                        & (~roas_clean["_norm"].isin(["total", "ringkasan", "keseluruhan", "jumlah", "-", "nan"]))
                                    ].copy()

                                    roas_grouped = roas_clean_valid.groupby("_norm", as_index=False).agg(
                                        Nama_Iklan=("_nama_asli", "first"),
                                        Kode=("_kode", "first"),
                                        Kompensasi_Rp=("_roas_rp", "sum"),
                                    )

                                    prod_roas_map = {}
                                    jml_roas_cocok = 0
                                    for _, rrow in roas_grouped.iterrows():
                                        target_p = None
                                        if rrow["Kode"] and rrow["Kode"] in sku_to_pnorm:
                                            cand = sku_to_pnorm[rrow["Kode"]]
                                            if cand in ringkas_pnorms_set:
                                                target_p = cand
                                        if target_p is None:
                                            target_p = match_nama_iklan_ke_produk(
                                                rrow["_norm"], ringkas_pnorms_set, norm_to_canon_norm
                                            )
                                        if target_p is not None:
                                            prod_roas_map[target_p] = (
                                                prod_roas_map.get(target_p, 0.0) + rrow["Kompensasi_Rp"]
                                            )
                                            jml_roas_cocok += 1

                                    ringkas["_pnorm"] = ringkas["Nama Produk"].map(norm_text)
                                    omzet_per_produk_r = ringkas.groupby("_pnorm")["Omzet (Rp)"].transform("sum")

                                    roas_per_row = []
                                    for i in range(len(ringkas)):
                                        pnorm = ringkas.loc[i, "_pnorm"]
                                        r_prod = prod_roas_map.get(pnorm, 0.0)
                                        omz_tot = omzet_per_produk_r.iloc[i]
                                        omz_row = ringkas.loc[i, "Omzet (Rp)"]
                                        if r_prod > 0 and omz_tot > 0:
                                            roas_per_row.append(round(r_prod * (omz_row / omz_tot), 0))
                                        else:
                                            roas_per_row.append(0.0)

                                    ringkas["Proteksi ROAS (Rp)"] = roas_per_row
                                    ringkas.drop(columns=["_pnorm"], inplace=True)

                                    roas_matched_sum = sum(roas_per_row)
                                    total_roas_tambahan = max(0.0, total_roas_file - roas_matched_sum)

                                    st.success(
                                        f"File Proteksi ROAS terbaca! Total kompensasi: **Rp {total_roas_file:,.0f}** "
                                        f"({jml_roas_cocok} iklan cocok per produk, sisanya otomatis mengurangi Total Biaya Iklan)."
                                    )
                                else:
                                    total_roas_tambahan = float(total_roas_file)
                                    st.success(
                                        f"File Proteksi ROAS terbaca! Total kompensasi: **Rp {total_roas_file:,.0f}** "
                                        f"({len(roas_clean):,} baris) — otomatis mengurangi Total Biaya Iklan & menambah Profit Bersih."
                                    )
                    except Exception as e:
                        st.error(f"Gagal membaca file Proteksi ROAS: {e}")

                # --- BACA & COCOKKAN LAPORAN RETUR (SUPPORT JUDUL LAMA & BARU) ---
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
                            st.error("Kolom 'Nama Produk' tidak ditemukan di file Retur Shopee.")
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
                            ret_clean["_pnorm_raw"] = ret_clean["_nama_asli"].map(norm_text)
                            ret_clean = ret_clean[
                                (ret_clean["_pnorm_raw"] != "")
                                & (~ret_clean["_pnorm_raw"].isin(["total", "jumlah", "-", "nan"]))
                            ].copy()
                            ret_clean["_pnorm"] = ret_clean["_pnorm_raw"].map(
                                lambda x: match_nama_iklan_ke_produk(x, ringkas_pnorms_set, norm_to_canon_norm) or x
                            )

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

                # --- BACA & COCOKKAN LAPORAN AFFILIATE / PENGHASILAN AMS ---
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
                                aff_clean["_pnorm_aff_raw"] = aff_clean["_nama_aff"].map(norm_text)
                                aff_clean = aff_clean[
                                    ~aff_clean["_pnorm_aff_raw"].isin(["", "total", "ringkasan", "jumlah", "-", "nan"])
                                ].copy()
                                aff_clean["_pnorm_aff"] = aff_clean["_pnorm_aff_raw"].map(
                                    lambda x: match_nama_iklan_ke_produk(x, ringkas_pnorms_set, norm_to_canon_norm) or x
                                )

                            order_set_selesai = set(data["_order"].unique())
                            pakai_match_order = bool(
                                kol_aff_order
                                and not aff_clean.empty
                                and aff_clean["_order_aff"].isin(order_set_selesai).any()
                            )

                            biaya_aff_per_row_ringkas = [0.0] * len(ringkas)
                            unmatched_aff_rows = []

                            if pakai_match_order:
                                data["_biaya_aff"] = 0.0
                                in_orders = aff_clean[aff_clean["_order_aff"].isin(order_set_selesai)].copy()
                                out_orders = aff_clean[~aff_clean["_order_aff"].isin(order_set_selesai)].copy()

                                order_to_idxs = {}
                                for idx_d, ord_id in data["_order"].items():
                                    order_to_idxs.setdefault(ord_id, []).append(idx_d)

                                if kol_aff_produk:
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
                                aff_grouped = aff_clean.groupby("_pnorm_aff", as_index=False).agg(
                                    Nama_Produk=("_nama_aff", "first"), Komisi_Rp=("_komisi", "sum")
                                )
                                prod_aff_map = {}
                                for _, arow in aff_grouped.iterrows():
                                    t_p = arow["_pnorm_aff"]
                                    if t_p in ringkas_pnorms_set:
                                        prod_aff_map[t_p] = prod_aff_map.get(t_p, 0.0) + arow["Komisi_Rp"]
                                    else:
                                        unmatched_aff_rows.append(
                                            {
                                                "No. Pesanan / Produk (Di Luar File Selesai)": arow["Nama_Produk"],
                                                "Biaya Affiliate (Rp)": arow["Komisi_Rp"],
                                            }
                                        )

                                ringkas["_pnorm"] = ringkas["Nama Produk"].map(norm_text)
                                omzet_per_produk = ringkas.groupby("_pnorm")["Omzet (Rp)"].transform("sum")
                                for i in range(len(ringkas)):
                                    pnorm = ringkas.loc[i, "_pnorm"]
                                    b_prod = prod_aff_map.get(pnorm, 0.0)
                                    omz_tot = omzet_per_produk.iloc[i]
                                    omz_row = ringkas.loc[i, "Omzet (Rp)"]
                                    if b_prod > 0 and omz_tot > 0:
                                        biaya_aff_per_row_ringkas[i] = b_prod * (omz_row / omz_tot)

                                ringkas.drop(columns=["_pnorm"], inplace=True)
                                metode_aff = "Nama Produk"
                            else:
                                metode_aff = "Tidak ada No. Pesanan yang cocok"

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
                if roas_otomatis_aktif:
                    info_auto.append("**Proteksi ROAS**")
                if aff_otomatis_aktif:
                    info_auto.append("**Affiliate (%)**")
                if retur_otomatis_aktif:
                    info_auto.append("**Retur (Pcs) & Biaya Retur (Rp)**")

                if info_auto:
                    st.info(
                        f"Data {', '.join(info_auto)} sudah terisi otomatis dari file yang di-upload! "
                        "Kamu tetap bisa edit manual di tabel ini."
                    )
                else:
                    st.info(
                        "Tips cepat: Upload **Laporan Iklan (#2)**, **Retur (#3)**, **Affiliate (#4)**, dan **Proteksi ROAS (#5)** di atas biar semua terisi otomatis."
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
                    f"_{uploaded_roas.name if uploaded_roas else 'noroas'}"
                    f"_{gabung_ganti_judul}_{pakai_variasi}_{kali_seribu}_{biaya_retur_default}_{persen_affiliate}"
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

                kolom_master = (
                    ["Nama Produk", "Variasi", "HPP / Pcs (Rp)", "Iklan (%)", "Affiliate (%)"]
                    if pakai_variasi
                    else ["Nama Produk", "HPP / Pcs (Rp)", "Iklan (%)", "Affiliate (%)"]
                )
                buf_hpp = io.BytesIO()
                with pd.ExcelWriter(buf_hpp, engine="openpyxl") as writer:
                    edited[kolom_master].to_excel(writer, index=False, sheet_name="Master_HPP")
                st.download_button(
                    "Download Template / Simpan Master HPP (.xlsx)",
                    data=buf_hpp.getvalue(),
                    file_name="master_hpp_shopee.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                )

                # --- HITUNG PROFIT BERSIH (+ PENGURANGAN PROTEKSI ROAS DARI FILE) ---
                hasil = edited.copy()
                hasil["Biaya Proses (Rp)"] = ringkas["Biaya Proses (Rp)"].values
                hasil["Proteksi ROAS (Rp)"] = ringkas["Proteksi ROAS (Rp)"].values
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
                    + hasil["Proteksi ROAS (Rp)"]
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

                total_iklan_kotor = hasil["Biaya Iklan (Rp)"].sum() + iklan_tambahan
                total_proteksi_roas = hasil["Proteksi ROAS (Rp)"].sum() + total_roas_tambahan
                total_iklan_bersih = total_iklan_kotor - total_proteksi_roas

                total_affiliate = hasil["Biaya Affiliate (Rp)"].sum() + aff_tambahan
                total_retur = hasil["Biaya Retur (Rp)"].sum() + retur_tambahan
                total_retur_pcs = hasil["Retur (Pcs)"].sum() + retur_pcs_tambahan
                total_pot_shopee = hasil["Total Potongan Shopee (Rp)"].sum()
                total_profit = (
                    hasil["Profit Bersih (Rp)"].sum()
                    - iklan_tambahan
                    - retur_tambahan
                    - aff_tambahan
                    + total_roas_tambahan
                )
                total_margin = (total_profit / total_omzet * 100) if total_omzet > 0 else 0.0

                persen_hpp_tot = (total_hpp / total_omzet * 100) if total_omzet > 0 else 0.0
                persen_iklan_tot = (total_iklan_bersih / total_omzet * 100) if total_omzet > 0 else 0.0
                persen_aff_tot = (total_affiliate / total_omzet * 100) if total_omzet > 0 else 0.0
                persen_retur_tot = (total_retur / total_omzet * 100) if total_omzet > 0 else 0.0
                persen_pot_tot = (total_pot_shopee / total_omzet * 100) if total_omzet > 0 else 0.0

                # --- RINGKASAN KPI ---
                st.markdown(
                    f'<div class="section-title">2. Ringkasan Total ({total_pesanan:,} Pesanan Selesai)</div>',
                    unsafe_allow_html=True,
                )

                if total_proteksi_roas > total_iklan_kotor and total_proteksi_roas > 0:
                    st.warning(
                        f"Total Proteksi ROAS dari file (Rp {total_proteksi_roas:,.0f}) lebih besar dari biaya iklan tercatat (Rp {total_iklan_kotor:,.0f}). "
                        "Pastikan file Laporan Iklan (#2) di periode yang sama sudah di-upload."
                    )

                profit_class = "kpi-profit" if total_profit >= 0 else "kpi-loss"
                badge_class = "badge-green" if total_profit >= 0 else "badge-red"
                status_label = "UNTUNG" if total_profit >= 0 else "RUGI / MINUS"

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
                    if total_proteksi_roas > 0:
                        sub_iklan = (
                            f"{persen_iklan_tot:.1f}% omzet • Kotor Rp {total_iklan_kotor:,.0f} "
                            f"- Proteksi ROAS Rp {total_proteksi_roas:,.0f}"
                        )
                    elif iklan_tambahan > 0:
                        sub_iklan = f"{persen_iklan_tot:.1f}% omzet (termasuk 0 jual Rp {iklan_tambahan:,.0f})"
                    else:
                        sub_iklan = f"{persen_iklan_tot:.1f}% dari omzet"

                    lbl_iklan = (
                        "Total Biaya Iklan (Bersih)"
                        if total_proteksi_roas > 0
                        else "Total Biaya Iklan"
                    )
                    st.markdown(
                        f"""
                        <div class="kpi-card">
                            <div class="kpi-label">{lbl_iklan}</div>
                            <div class="kpi-value">Rp {total_iklan_bersih:,.0f}</div>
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
                    sub_roas_prof = (
                        f"<div class='kpi-sub'>Sudah ditambah Proteksi ROAS +Rp {total_proteksi_roas:,.0f}</div>"
                        if total_proteksi_roas > 0
                        else ""
                    )
                    st.markdown(
                        f"""
                        <div class="kpi-card {profit_class}">
                            <div class="kpi-label">Profit Bersih ({status_label})</div>
                            <div class="kpi-value">Rp {total_profit:,.0f}</div>
                            <span class="kpi-badge {badge_class}">Margin {total_margin:.1f}%</span>
                            {sub_roas_prof}
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                # --- EXPANDER DETAIL PROTEKSI ROAS ---
                if not df_roas_detail.empty:
                    with st.expander(
                        f"Detail File Proteksi ROAS Terbaca ({len(df_roas_detail)} baris — Total Kompensasi: Rp {total_proteksi_roas:,.0f})"
                    ):
                        st.caption(
                            "Total kompensasi ini otomatis mengurangi Total Biaya Iklan dan menambah Profit Bersih di atas."
                        )
                        st.dataframe(
                            df_roas_detail.sort_values(
                                "Kompensasi Proteksi ROAS (Rp)", ascending=False
                            ).style.format({"Kompensasi Proteksi ROAS (Rp)": "Rp {:,.0f}"}),
                            use_container_width=True,
                            hide_index=True,
                        )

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
                        f"Daftar Produk yang Terkena Biaya Affiliate ({len(df_produk_aff)} baris — Total: Rp {df_produk_aff['Biaya Affiliate (Rp)'].sum():,.0f})"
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
                        f"Ada {len(df_aff_lain)} Baris Affiliate di Luar File Pesanan Selesai (Total: Rp {total_aff_lain:,.0f})"
                    ):
                        st.caption(
                            "Secara default TIDAK ikut memotong Total Profit (bisa diaktifkan di menu sebelah kiri)."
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
                        f"Ada {len(df_iklan_boncos)} Iklan dengan 0 Penjualan / Nama Beda (Total: Rp {total_iklan_boncos:,.0f})"
                    ):
                        st.dataframe(
                            df_iklan_boncos.sort_values("Biaya Iklan (Rp)", ascending=False).style.format(
                                {"Biaya Iklan (Rp)": "Rp {:,.0f}"}
                            ),
                            use_container_width=True,
                            hide_index=True,
                        )

                if not df_retur_tanpa_penjualan.empty:
                    with st.expander(
                        f"Ada {len(df_retur_tanpa_penjualan)} Produk Retur dengan 0 Penjualan Selesai (Total: Rp {total_retur_tanpa_penjualan:,.0f})"
                    ):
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
                ada_roas_baris = (hasil["Proteksi ROAS (Rp)"] > 0).any()
                kolom_tampil = (["Nama Produk", "Variasi"] if pakai_variasi else ["Nama Produk"]) + [
                    "Terjual",
                    "Omzet (Rp)",
                    "Total HPP (Rp)",
                    "Iklan (%)",
                    "Biaya Iklan (Rp)",
                ]
                if ada_roas_baris:
                    kolom_tampil.append("Proteksi ROAS (Rp)")
                kolom_tampil += [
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

                fmt_tabel = {
                    "Terjual": "{:,.0f}",
                    "Omzet (Rp)": "Rp {:,.0f}",
                    "Total HPP (Rp)": "Rp {:,.0f}",
                    "Iklan (%)": "{:.2f}%",
                    "Biaya Iklan (Rp)": "Rp {:,.0f}",
                    "Proteksi ROAS (Rp)": "Rp {:,.0f}",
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
                fmt_tabel_aktif = {k: v for k, v in fmt_tabel.items() if k in kolom_tampil}

                tabel_styled = (
                    hasil[kolom_tampil]
                    .style.format(fmt_tabel_aktif)
                    .apply(warna_profit, subset=["Profit Bersih (Rp)", "Margin (%)"])
                )
                st.dataframe(tabel_styled, use_container_width=True, hide_index=True)

                df_ringkasan_kpi = pd.DataFrame(
                    [
                        ("Total Pesanan Selesai", total_pesanan),
                        ("Total Omzet (Rp)", total_omzet),
                        ("Total HPP (Rp)", total_hpp),
                        ("Total Biaya Iklan Kotor (Rp)", total_iklan_kotor),
                        ("Pengurangan Proteksi ROAS (Rp)", -total_proteksi_roas),
                        ("Total Biaya Iklan Bersih (Rp)", total_iklan_bersih),
                        ("Total Biaya Affiliate (Rp)", total_affiliate),
                        ("Total Biaya Retur (Rp)", total_retur),
                        ("Total Potongan Shopee (Rp)", total_pot_shopee),
                        ("Profit Bersih (Rp)", total_profit),
                        ("Margin Bersih (%)", round(total_margin, 2)),
                    ],
                    columns=["Komponen", "Nilai"],
                )

                buffer = io.BytesIO()
                with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
                    df_ringkasan_kpi.to_excel(writer, index=False, sheet_name="Ringkasan_KPI")
                    hasil.to_excel(writer, index=False, sheet_name="Profit_Per_Variasi")
                    if merge_logs:
                        pd.DataFrame(merge_logs).to_excel(writer, index=False, sheet_name="Log_Gabung_Judul")
                    if not df_roas_detail.empty:
                        df_roas_detail.to_excel(writer, index=False, sheet_name="Detail_Proteksi_ROAS")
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
    else:
        st.info(
            "Upload **Laporan Pesanan Selesai** di kotak #1 untuk mulai menghitung laporan profit, "
            "atau langsung pindah ke **Tab 2 / Tab 3** di atas untuk pakai **Kalkulator Untung & Harga Jual Shopee**."
        )


# =========================================================
# TAB 2: KALKULATOR UNTUNG & HARGA JUAL (SATUAN + MIN. BELI + KOMPETITOR)
# =========================================================
with tab_calc_satuan:
    st.caption(
        f"Biaya aktif dari sidebar: Admin **{persen_admin:.1f}%** • GOX **{persen_gox:.1f}%** • "
        f"Pajak **{persen_pajak:.1f}%** • Affiliate **{persen_affiliate:.1f}%** • "
        f"Budget Iklan **{persen_iklan_calc:.1f}%** • Proses **Rp {biaya_proses:,.0f}/order** • "
        f"Packing **Rp {biaya_packing_calc:,.0f}/pcs** (ubah di menu Pengaturan Kalkulator Harga di sidebar)."
    )

    st.markdown(
        '<div class="section-title-blue">1. Input Modal (HPP), Harga Kompetitor, Min. Beli & Target Untung</div>',
        unsafe_allow_html=True,
    )

    in1, in2, in3 = st.columns([1.1, 1.1, 0.9])
    with in1:
        hpp_satuan = st.number_input(
            "HPP / Modal per Pcs (Rp)",
            min_value=0,
            value=5000,
            step=500,
            key="calc_hpp_satuan",
        )
    with in2:
        harga_komp_satuan = st.number_input(
            "Harga Kompetitor di Shopee (Rp)",
            min_value=0,
            value=10500,
            step=500,
            key="calc_komp_satuan",
            help="Isi harga rata-rata kompetitor untuk barang yang sama. Isi 0 jika belum cek pasar.",
        )
    with in3:
        min_beli_satuan = st.number_input(
            "Min. Beli (Pcs)",
            min_value=1,
            max_value=100,
            value=2,
            step=1,
            key="calc_minbeli_satuan",
            help="Minimal qty checkout pembeli. Biaya proses Rp 1.250 otomatis dibagi angka ini.",
        )

    in4, in5, in6 = st.columns([1.1, 1.1, 0.9])
    with in4:
        mode_target = st.radio(
            "Target untung pakai:",
            ["Nominal Rupiah (Rp)", "Margin Bersih (%)"],
            horizontal=True,
            key="calc_mode_target",
        )
    with in5:
        if mode_target == "Nominal Rupiah (Rp)":
            nilai_target = st.number_input(
                "Target Untung / Pcs (Rp)",
                min_value=0,
                value=2000,
                step=500,
                key="calc_target_rp",
            )
        else:
            nilai_target = st.number_input(
                "Target Margin Bersih (%)",
                min_value=0.0,
                max_value=80.0,
                value=20.0,
                step=1.0,
                key="calc_target_pct",
            )
    with in6:
        diskon_coret = st.number_input(
            "Diskon Coret (%)",
            min_value=0.0,
            max_value=90.0,
            value=0.0,
            step=5.0,
            key="calc_diskon_coret",
        )

    res = hitung_rincian_harga(
        hpp=hpp_satuan,
        biaya_packing=biaya_packing_calc,
        biaya_proses_order=biaya_proses,
        cadangan_retur_paket=cadangan_retur_paket_calc,
        min_beli=min_beli_satuan,
        p_admin=persen_admin,
        p_gox=persen_gox,
        p_pajak=persen_pajak,
        p_aff=persen_affiliate,
        p_iklan=persen_iklan_calc,
        p_voucher=persen_voucher_calc,
        mode_target=mode_target,
        nilai_target=nilai_target,
        mode_bulat=mode_bulat_calc,
        persen_diskon_coret=diskon_coret,
    )

    ma = hitung_harga_masuk_akal(
        harga_komp=harga_komp_satuan,
        res_target=res,
        hpp=hpp_satuan,
        biaya_packing=biaya_packing_calc,
        biaya_proses_order=biaya_proses,
        cadangan_retur_paket=cadangan_retur_paket_calc,
        min_beli=min_beli_satuan,
        p_admin=persen_admin,
        p_gox=persen_gox,
        p_pajak=persen_pajak,
        p_aff=persen_affiliate,
        p_iklan=persen_iklan_calc,
        p_voucher=persen_voucher_calc,
        mode_bulat=mode_bulat_calc,
    )

    if res["error"]:
        st.error(res["error"])
    else:
        st.markdown(
            f'<div class="section-title-blue">2. Hasil Rekomendasi Harga & Analisa Kompetitor (Min. Beli {min_beli_satuan} Pcs)</div>',
            unsafe_allow_html=True,
        )

        warna_map = {
            "profit": ("kpi-profit", "badge-green"),
            "primary": ("kpi-primary", "badge-blue"),
            "warn": ("kpi-warn", "badge-amber"),
            "loss": ("kpi-loss", "badge-red"),
        }
        ma_card_cls, ma_badge_cls = warna_map[ma["warna"]]

        k1, k2, k3, k4 = st.columns(4)
        with k1:
            st.markdown(
                f"""
                <div class="kpi-card-blue kpi-warn">
                    <div class="kpi-label">Harga BEP / Pcs (Anti Rugi)</div>
                    <div class="kpi-value">Rp {res['harga_bep']:,.0f}</div>
                    <div class="kpi-sub">Beban proses: Rp {biaya_proses:,.0f} ÷ {min_beli_satuan} = <b>Rp {res['biaya_proses_pcs']:,.0f}/pcs</b></div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with k2:
            sub_coret = (
                f"Coret Rp {res['harga_coret']:,.0f} (diskon {diskon_coret:.0f}%)"
                if diskon_coret > 0
                else f"Profit target: Rp {res['profit_bersih']:,.0f}/pcs ({res['margin_persen']:.1f}%)"
            )
            st.markdown(
                f"""
                <div class="kpi-card-blue">
                    <div class="kpi-label">Harga Sesuai Target Untung</div>
                    <div class="kpi-value">Rp {res['harga_jual']:,.0f}</div>
                    <div class="kpi-sub">{sub_coret}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with k3:
            st.markdown(
                f"""
                <div class="kpi-card-blue {ma_card_cls}">
                    <div class="kpi-label">Harga Jual Masuk Akal (vs Kompetitor)</div>
                    <div class="kpi-value">Rp {ma['harga_masuk_akal']:,.0f}</div>
                    <span class="kpi-badge {ma_badge_cls}">{ma['status_singkat']}</span>
                    <div class="kpi-sub">Profit: <b>Rp {ma['profit_ma']:,.0f}/pcs</b> (Margin {ma['margin_ma']:.1f}%)</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with k4:
            komp_txt = f"Rp {harga_komp_satuan:,.0f}" if harga_komp_satuan > 0 else "Belum diisi"
            st.markdown(
                f"""
                <div class="kpi-card-blue">
                    <div class="kpi-label">Batas Max Iklan (Break-Even ACOS)</div>
                    <div class="kpi-value">{res['max_acos']:.1f}%</div>
                    <div class="kpi-sub">Kompetitor: <b>{komp_txt}</b> • Lewat Max ACOS = rugi.</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        if ma["warna"] == "profit":
            st.success(f"**Strategi Harga:** {ma['saran']}")
        elif ma["warna"] == "warn":
            st.warning(f"**Strategi Harga:** {ma['saran']}")
        elif ma["warna"] == "loss":
            st.error(f"**Peringatan Perang Harga:** {ma['saran']}")
        else:
            st.info(ma["saran"])

        col_bedah, col_min = st.columns([1.05, 1.15])
        with col_bedah:
            st.markdown(
                '<div class="section-title-blue">3. Bedah Biaya per 1 Pcs (di Harga Target)</div>',
                unsafe_allow_html=True,
            )
            hj = res["harga_jual"] if res["harga_jual"] > 0 else 1.0
            rincian_rows = [
                ("Harga Jual ke Pembeli", 100.0, res["harga_jual"]),
                ("(-) HPP / Modal Produk", hpp_satuan / hj * 100, -hpp_satuan),
                ("(-) Biaya Packing", biaya_packing_calc / hj * 100, -biaya_packing_calc),
                (
                    f"(-) Biaya Proses (Rp {biaya_proses:,.0f} ÷ {min_beli_satuan} pcs)",
                    res["biaya_proses_pcs"] / hj * 100,
                    -res["biaya_proses_pcs"],
                ),
                (
                    f"(-) Cadangan Retur (÷ {min_beli_satuan} pcs)",
                    res["cadangan_retur_pcs"] / hj * 100,
                    -res["cadangan_retur_pcs"],
                ),
                ("(-) Biaya Admin Shopee", persen_admin, -res["rp_admin"]),
                ("(-) Biaya GOX / Gratis Ongkir Xtra", persen_gox, -res["rp_gox"]),
                ("(-) Pajak Shopee / PPh 22", persen_pajak, -res["rp_pajak"]),
                ("(-) Komisi Affiliate", persen_affiliate, -res["rp_aff"]),
                ("(-) Budget Iklan / ACOS", persen_iklan_calc, -res["rp_iklan"]),
                ("(-) Voucher Toko", persen_voucher_calc, -res["rp_voucher"]),
                ("(=) SISA PROFIT BERSIH / PCS", res["margin_persen"], res["profit_bersih"]),
            ]
            st.dataframe(
                pd.DataFrame(rincian_rows, columns=["Komponen", "% Harga", "Nominal (Rp)"]).style.format(
                    {"% Harga": "{:.2f}%", "Nominal (Rp)": "Rp {:,.0f}"}
                ),
                use_container_width=True,
                hide_index=True,
            )

        with col_min:
            st.markdown(
                '<div class="section-title-blue">Simulasi Beda Min. Beli (Biar Gak Berat di Rp 1.250)</div>',
                unsafe_allow_html=True,
            )
            sim_min_rows = []
            for q_min in [1, 2, 3, 4, 5, 6, 10]:
                s_m = hitung_rincian_harga(
                    hpp=hpp_satuan,
                    biaya_packing=biaya_packing_calc,
                    biaya_proses_order=biaya_proses,
                    cadangan_retur_paket=cadangan_retur_paket_calc,
                    min_beli=q_min,
                    p_admin=persen_admin,
                    p_gox=persen_gox,
                    p_pajak=persen_pajak,
                    p_aff=persen_affiliate,
                    p_iklan=persen_iklan_calc,
                    p_voucher=persen_voucher_calc,
                    mode_target=mode_target,
                    nilai_target=nilai_target,
                    mode_bulat=mode_bulat_calc,
                )
                if not s_m["error"]:
                    ket_komp = "-"
                    if harga_komp_satuan > 0:
                        if s_m["harga_jual"] <= harga_komp_satuan:
                            ket_komp = "Menang dr Kompetitor"
                        elif s_m["harga_bep"] <= harga_komp_satuan:
                            ket_komp = "Masuk (Kompromi)"
                        else:
                            ket_komp = "Masih di atas pasar"
                    sim_min_rows.append(
                        {
                            "Min. Beli": f"{q_min} pcs",
                            "Beban 1.250/pcs": s_m["biaya_proses_pcs"],
                            "BEP / pcs": s_m["harga_bep"],
                            "Harga Jual / pcs": s_m["harga_jual"],
                            "vs Kompetitor": ket_komp,
                        }
                    )
            st.dataframe(
                pd.DataFrame(sim_min_rows).style.format(
                    {
                        "Beban 1.250/pcs": "Rp {:,.0f}",
                        "BEP / pcs": "Rp {:,.0f}",
                        "Harga Jual / pcs": "Rp {:,.0f}",
                    }
                ),
                use_container_width=True,
                hide_index=True,
            )

    # --- CEK HARGA SENDIRI ---
    st.divider()
    st.markdown(
        '<div class="section-title-blue">4. Cek Harga Sendiri: "Kalau gw jual Rp X, untung berapa & wajib Min. Beli berapa pcs?"</div>',
        unsafe_allow_html=True,
    )
    default_uji = (
        int(harga_komp_satuan)
        if harga_komp_satuan > 0
        else (int(res["harga_jual"]) if not res["error"] else int(hpp_satuan * 1.5))
    )
    s1, s2, s3 = st.columns([1.1, 1.45, 1.45])
    with s1:
        harga_uji = st.number_input(
            "Harga Jual yang Mau Dicek (Rp / pcs):",
            min_value=0,
            value=default_uji,
            step=500,
            key="calc_harga_uji",
        )

    prof_uji, marg_uji, acos_uji, pot_uji, min_beli_bep, kontrib_pcs = simulasi_harga_manual(
        harga_uji=harga_uji,
        hpp=hpp_satuan,
        biaya_packing=biaya_packing_calc,
        biaya_proses_order=biaya_proses,
        cadangan_retur_paket=cadangan_retur_paket_calc,
        min_beli=min_beli_satuan,
        p_admin=persen_admin,
        p_gox=persen_gox,
        p_pajak=persen_pajak,
        p_aff=persen_affiliate,
        p_iklan=persen_iklan_calc,
        p_voucher=persen_voucher_calc,
    )

    min_beli_target = None
    if mode_target == "Nominal Rupiah (Rp)" and nilai_target > 0:
        sisa_setelah_target = kontrib_pcs - nilai_target
        if sisa_setelah_target > 0:
            min_beli_target = max(
                1,
                math.ceil((biaya_proses + cadangan_retur_paket_calc) / sisa_setelah_target),
            )

    with s2:
        uji_cls = "kpi-profit" if prof_uji >= 0 else "kpi-loss"
        uji_badge = "badge-green" if prof_uji >= 0 else "badge-red"
        uji_lbl = "UNTUNG" if prof_uji >= 0 else "RUGI / BONCOS"
        st.markdown(
            f"""
            <div class="kpi-card-blue {uji_cls}">
                <div class="kpi-label">Hasil di Rp {harga_uji:,.0f} (Min. Beli {min_beli_satuan} pcs) — {uji_lbl}</div>
                <div class="kpi-value">Rp {prof_uji:,.0f} / pcs</div>
                <span class="kpi-badge {uji_badge}">Margin {marg_uji:.1f}% • Rp {(prof_uji * min_beli_satuan):,.0f}/order</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with s3:
        if min_beli_bep is None:
            st.markdown(
                f"""
                <div class="kpi-card-blue kpi-loss">
                    <div class="kpi-label">Rekomendasi Min. Beli di Rp {harga_uji:,.0f}</div>
                    <div class="kpi-value">TIDAK BISA UNTUNG</div>
                    <div class="kpi-sub">Harga di bawah modal + potongan %. Naikkan harga dulu!</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            info_tgt = (
                f" • Biar untung Rp {nilai_target:,.0f}/pcs: Min. <b>{min_beli_target} pcs</b>"
                if min_beli_target is not None
                else ""
            )
            st.markdown(
                f"""
                <div class="kpi-card-blue kpi-primary">
                    <div class="kpi-label">Wajib Pasang Min. Beli (Anti Rugi di Rp {harga_uji:,.0f})</div>
                    <div class="kpi-value">Minimal {min_beli_bep} Pcs</div>
                    <div class="kpi-sub">Max ACOS: {acos_uji:.1f}%{info_tgt}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    cek_qty_rows = []
    for q_uji in [1, 2, 3, 4, 5, 6, 10]:
        p_u, m_u, _, _, _, _ = simulasi_harga_manual(
            harga_uji=harga_uji,
            hpp=hpp_satuan,
            biaya_packing=biaya_packing_calc,
            biaya_proses_order=biaya_proses,
            cadangan_retur_paket=cadangan_retur_paket_calc,
            min_beli=q_uji,
            p_admin=persen_admin,
            p_gox=persen_gox,
            p_pajak=persen_pajak,
            p_aff=persen_affiliate,
            p_iklan=persen_iklan_calc,
            p_voucher=persen_voucher_calc,
        )
        cek_qty_rows.append(
            {
                "Jika Pembeli Beli": f"{q_uji} pcs",
                "Total Belanja": harga_uji * q_uji,
                "Beban 1.250 / pcs": biaya_proses / q_uji,
                "Profit / Pcs (Rp)": p_u,
                "Total Profit / Order (Rp)": p_u * q_uji,
                "Margin (%)": m_u,
                "Status": "AMAN (UNTUNG)" if p_u >= 0 else "RUGI",
            }
        )
    st.dataframe(
        pd.DataFrame(cek_qty_rows)
        .style.format(
            {
                "Total Belanja": "Rp {:,.0f}",
                "Beban 1.250 / pcs": "Rp {:,.0f}",
                "Profit / Pcs (Rp)": "Rp {:,.0f}",
                "Total Profit / Order (Rp)": "Rp {:,.0f}",
                "Margin (%)": "{:.1f}%",
            }
        )
        .apply(warna_profit, subset=["Profit / Pcs (Rp)", "Total Profit / Order (Rp)", "Margin (%)"]),
        use_container_width=True,
        hide_index=True,
    )


# =========================================================
# TAB 3: KALKULATOR HARGA JUAL MASSAL + UPLOAD FILE KOMPETITOR
# =========================================================
with tab_calc_massal:
    st.markdown(
        '<div class="section-title-blue">Hitung Harga Jual Massal + Bandingkan Harga Kompetitor</div>',
        unsafe_allow_html=True,
    )
    st.info(
        "Upload **Master HPP** di kotak #1 dan **File Harga Kompetitor** di kotak #2 (opsional), "
        "atau edit langsung daftar produk di tabel bawah."
    )

    um1, um2 = st.columns(2)
    with um1:
        file_massal = st.file_uploader(
            "1. Upload Master HPP (.xlsx / .csv) — Opsional",
            type=["xlsx", "csv"],
            key="massal_upload_hpp",
        )
    with um2:
        file_komp = st.file_uploader(
            "2. Upload File Harga Kompetitor (.xlsx / .csv) — Opsional",
            type=["xlsx", "csv"],
            key="massal_upload_komp",
        )

    b1, b2, b3, b4 = st.columns([0.9, 1.15, 0.95, 0.95])
    with b1:
        default_min_beli_massal = st.number_input(
            "Default Min. Beli (Pcs):",
            min_value=1,
            max_value=100,
            value=1,
            step=1,
            key="massal_def_minbeli",
        )
    with b2:
        mode_target_massal = st.radio(
            "Target Untung Massal:",
            ["Nominal Rupiah (Rp)", "Margin Bersih (%)"],
            horizontal=True,
            key="massal_mode_target",
        )
    with b3:
        if mode_target_massal == "Nominal Rupiah (Rp)":
            default_target_massal = st.number_input(
                "Default Untung / Pcs (Rp):",
                min_value=0,
                value=3000,
                step=500,
                key="massal_val_rp",
            )
        else:
            default_target_massal = st.number_input(
                "Default Margin (%):",
                min_value=0.0,
                max_value=80.0,
                value=20.0,
                step=1.0,
                key="massal_val_pct",
            )
    with b4:
        diskon_coret_massal = st.number_input(
            "Diskon Coret Massal (%):",
            min_value=0.0,
            max_value=90.0,
            value=0.0,
            step=5.0,
            key="massal_diskon_coret",
        )

    df_base = None
    if file_massal is not None:
        try:
            df_in = (
                pd.read_csv(file_massal)
                if file_massal.name.lower().endswith(".csv")
                else pd.read_excel(file_massal)
            )
            col_p = cari_kolom(df_in.columns, ["Nama Produk", "Produk"])
            col_v = cari_kolom(df_in.columns, ["Variasi", "Nama Variasi"])
            col_h = cari_kolom(df_in.columns, ["HPP / Pcs (Rp)", "HPP per Pcs (Rp)", "HPP", "Modal"])
            col_i = cari_kolom(df_in.columns, ["Iklan (%)", "Biaya Iklan (%)", "ACOS (%)"])
            col_a = cari_kolom(df_in.columns, ["Affiliate (%)", "Biaya Affiliate (%)"])
            col_m = cari_kolom(df_in.columns, ["Min. Beli (Pcs)", "Min. Beli", "Min Beli", "Minimal Beli"])
            col_k = cari_kolom(
                df_in.columns,
                ["Harga Kompetitor (Rp)", "Harga Kompetitor", "Kompetitor", "Harga Pasar"],
            )

            if not col_p or not col_h:
                st.error("File #1 harus punya minimal kolom 'Nama Produk' dan 'HPP / Pcs (Rp)'.")
            else:
                pakai_iklan_file = False
                if col_i:
                    pakai_iklan_file = st.checkbox(
                        "Gunakan kolom 'Iklan (%)' dari file (jika tidak dicentang, pakai setting sidebar)",
                        value=False,
                        key="massal_pakai_iklan_file",
                    )
                pakai_aff_file = False
                if col_a:
                    pakai_aff_file = st.checkbox(
                        "Gunakan kolom 'Affiliate (%)' dari file (jika tidak dicentang, pakai setting sidebar)",
                        value=False,
                        key="massal_pakai_aff_file",
                    )

                min_beli_col = (
                    parse_rupiah(df_in[col_m]).clip(lower=1).astype(int)
                    if col_m
                    else int(default_min_beli_massal)
                )
                komp_awal = parse_rupiah(df_in[col_k]) if col_k else 0.0

                df_base = pd.DataFrame(
                    {
                        "Nama Produk": df_in[col_p].fillna("").astype(str).str.strip(),
                        "Variasi": (
                            df_in[col_v].fillna("-").astype(str).str.strip() if col_v else "-"
                        ),
                        "HPP / Pcs (Rp)": parse_rupiah(df_in[col_h]),
                        "Harga Kompetitor (Rp)": komp_awal,
                        "Min. Beli (Pcs)": min_beli_col,
                        "Iklan (%)": (
                            parse_rupiah(df_in[col_i]) if (col_i and pakai_iklan_file) else float(persen_iklan_calc)
                        ),
                        "Affiliate (%)": (
                            parse_rupiah(df_in[col_a]) if (col_a and pakai_aff_file) else float(persen_affiliate)
                        ),
                        "Target Untung": float(default_target_massal),
                    }
                )
        except Exception as e:
            st.error(f"Gagal membaca file Master HPP: {e}")

    if df_base is None:
        df_base = pd.DataFrame(
            [
                {
                    "Nama Produk": "Sendok Takar / Barang Murah",
                    "Variasi": "Satuan",
                    "HPP / Pcs (Rp)": 2500.0,
                    "Harga Kompetitor (Rp)": 4500.0,
                    "Min. Beli (Pcs)": 3,
                    "Iklan (%)": float(persen_iklan_calc),
                    "Affiliate (%)": float(persen_affiliate),
                    "Target Untung": float(default_target_massal),
                },
                {
                    "Nama Produk": "Legging Anak",
                    "Variasi": "S - M",
                    "HPP / Pcs (Rp)": 7000.0,
                    "Harga Kompetitor (Rp)": 13500.0,
                    "Min. Beli (Pcs)": 2,
                    "Iklan (%)": float(persen_iklan_calc),
                    "Affiliate (%)": float(persen_affiliate),
                    "Target Untung": float(default_target_massal),
                },
                {
                    "Nama Produk": "Legging Dewasa Rayon",
                    "Variasi": "Jumbo",
                    "HPP / Pcs (Rp)": 15000.0,
                    "Harga Kompetitor (Rp)": 29000.0,
                    "Min. Beli (Pcs)": 1,
                    "Iklan (%)": float(persen_iklan_calc),
                    "Affiliate (%)": float(persen_affiliate),
                    "Target Untung": float(default_target_massal),
                },
            ]
        )

    mode_agregasi_komp = "Rata-rata Kompetitor"
    if file_komp is not None:
        try:
            df_k = (
                pd.read_csv(file_komp, dtype=str)
                if file_komp.name.lower().endswith(".csv")
                else pd.read_excel(file_komp, dtype=str)
            )
            df_k.columns = [str(c).strip() for c in df_k.columns]
            k_cols = list(df_k.columns)

            def_kp = cari_kolom(k_cols, ["Nama Produk", "Produk", "Product Name", "Title", "Judul"])
            def_kv = cari_kolom(k_cols, ["Variasi", "Nama Variasi", "Variation"])
            def_kh = cari_kolom(
                k_cols,
                [
                    "Harga Kompetitor (Rp)",
                    "Harga Kompetitor",
                    "Harga Pasar",
                    "Harga Jual",
                    "Harga",
                    "Price",
                ],
            )

            if not def_kp or not def_kh:
                st.error(
                    "File Harga Kompetitor harus punya kolom 'Nama Produk' dan 'Harga Kompetitor' (atau 'Harga')."
                )
                st.write("Kolom yang terbaca di file kompetitor:", k_cols)
            else:
                mode_agregasi_komp = st.radio(
                    "Jika 1 produk punya beberapa baris harga kompetitor di file, pakai:",
                    ["Rata-rata Kompetitor", "Harga Termurah Kompetitor", "Harga Tertinggi Kompetitor"],
                    horizontal=True,
                    key="massal_agg_komp",
                )
                with st.expander("Sesuaikan Kolom File Harga Kompetitor (Opsional)"):
                    kc1, kc2, kc3 = st.columns(3)
                    kol_kp = kc1.selectbox("Kolom Nama Produk:", k_cols, index=k_cols.index(def_kp), key="kp_sel")
                    kol_kv = (
                        kc2.selectbox("Kolom Variasi:", k_cols, index=k_cols.index(def_kv), key="kv_sel")
                        if def_kv
                        else None
                    )
                    kol_kh = kc3.selectbox("Kolom Harga Kompetitor:", k_cols, index=k_cols.index(def_kh), key="kh_sel")

                df_k["_p"] = df_k[kol_kp].fillna("").astype(str).map(norm_text)
                df_k["_h"] = parse_rupiah(df_k[kol_kh])
                df_k = df_k[(df_k["_p"] != "") & (df_k["_h"] > 0)].copy()

                agg_func = (
                    "min"
                    if "Termurah" in mode_agregasi_komp
                    else ("max" if "Tertinggi" in mode_agregasi_komp else "mean")
                )

                map_k_p = df_k.groupby("_p")["_h"].agg(agg_func).to_dict()
                map_k_pv = {}
                if kol_kv:
                    df_k["_v"] = (
                        df_k[kol_kv]
                        .fillna("-")
                        .astype(str)
                        .map(norm_text)
                        .replace({"": "-", "nan": "-", "none": "-"})
                    )
                    map_k_pv = df_k.groupby(["_p", "_v"])["_h"].agg(agg_func).to_dict()

                komp_matched = []
                jml_cocok = 0
                for i in range(len(df_base)):
                    p_key = norm_text(df_base.loc[i, "Nama Produk"])
                    v_key = norm_text(df_base.loc[i, "Variasi"])
                    val = None
                    if (p_key, v_key) in map_k_pv:
                        val = map_k_pv[(p_key, v_key)]
                    elif p_key in map_k_p:
                        val = map_k_p[p_key]
                    else:
                        for kp_exist, kh_exist in map_k_p.items():
                            if is_same_edited_title(p_key, kp_exist):
                                val = kh_exist
                                break
                    if val is not None and val > 0:
                        komp_matched.append(round(val, 0))
                        jml_cocok += 1
                    else:
                        komp_matched.append(float(df_base.loc[i, "Harga Kompetitor (Rp)"]))

                df_base["Harga Kompetitor (Rp)"] = komp_matched
                st.success(
                    f"File Harga Kompetitor terbaca ({mode_agregasi_komp})! "
                    f"**{jml_cocok} dari {len(df_base)} baris produk** otomatis terisi."
                )
        except Exception as e:
            st.error(f"Gagal membaca file Harga Kompetitor: {e}")

    buf_tpl_komp = io.BytesIO()
    df_tpl_komp = df_base[["Nama Produk", "Variasi", "Harga Kompetitor (Rp)"]].copy()
    with pd.ExcelWriter(buf_tpl_komp, engine="openpyxl") as writer:
        df_tpl_komp.to_excel(writer, index=False, sheet_name="Harga_Kompetitor")
    st.download_button(
        "Download Template Harga Kompetitor (.xlsx)",
        data=buf_tpl_komp.getvalue(),
        file_name="template_harga_kompetitor.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        key="btn_dl_tpl_komp",
    )

    label_target_col = (
        "Target Untung (Rp)"
        if mode_target_massal == "Nominal Rupiah (Rp)"
        else "Target Margin (%)"
    )
    df_base = df_base.rename(columns={"Target Untung": label_target_col})

    massal_key = (
        f"massal_{file_massal.name if file_massal else 'sample'}"
        f"_{file_komp.name if file_komp else 'nokomp'}_{mode_agregasi_komp}"
        f"_{default_min_beli_massal}_{mode_target_massal}_{default_target_massal}"
        f"_{persen_iklan_calc}_{persen_affiliate}"
    )
    edited_massal = st.data_editor(
        df_base,
        key=massal_key,
        num_rows="dynamic",
        column_config={
            "HPP / Pcs (Rp)": st.column_config.NumberColumn(min_value=0, step=500, format="Rp %d"),
            "Harga Kompetitor (Rp)": st.column_config.NumberColumn(min_value=0, step=500, format="Rp %d"),
            "Min. Beli (Pcs)": st.column_config.NumberColumn(min_value=1, max_value=100, step=1, format="%d pcs"),
            "Iklan (%)": st.column_config.NumberColumn(min_value=0.0, max_value=80.0, step=0.5, format="%.1f%%"),
            "Affiliate (%)": st.column_config.NumberColumn(min_value=0.0, max_value=50.0, step=0.5, format="%.1f%%"),
            label_target_col: st.column_config.NumberColumn(
                min_value=0.0,
                step=500 if mode_target_massal == "Nominal Rupiah (Rp)" else 1.0,
                format="Rp %d" if mode_target_massal == "Nominal Rupiah (Rp)" else "%.1f%%",
            ),
        },
        use_container_width=True,
        hide_index=True,
    )

    hasil_list = []
    for _, row in edited_massal.iterrows():
        hpp_r = float(row["HPP / Pcs (Rp)"]) if pd.notna(row["HPP / Pcs (Rp)"]) else 0.0
        komp_r = float(row["Harga Kompetitor (Rp)"]) if pd.notna(row["Harga Kompetitor (Rp)"]) else 0.0
        min_r = max(1, int(row["Min. Beli (Pcs)"])) if pd.notna(row["Min. Beli (Pcs)"]) else 1
        ikl_r = float(row["Iklan (%)"]) if pd.notna(row["Iklan (%)"]) else 0.0
        aff_r = float(row["Affiliate (%)"]) if pd.notna(row["Affiliate (%)"]) else 0.0
        tgt_r = float(row[label_target_col]) if pd.notna(row[label_target_col]) else 0.0

        r_calc = hitung_rincian_harga(
            hpp=hpp_r,
            biaya_packing=biaya_packing_calc,
            biaya_proses_order=biaya_proses,
            cadangan_retur_paket=cadangan_retur_paket_calc,
            min_beli=min_r,
            p_admin=persen_admin,
            p_gox=persen_gox,
            p_pajak=persen_pajak,
            p_aff=aff_r,
            p_iklan=ikl_r,
            p_voucher=persen_voucher_calc,
            mode_target=mode_target_massal,
            nilai_target=tgt_r,
            mode_bulat=mode_bulat_calc,
            persen_diskon_coret=diskon_coret_massal,
        )
        ma_r = hitung_harga_masuk_akal(
            harga_komp=komp_r,
            res_target=r_calc,
            hpp=hpp_r,
            biaya_packing=biaya_packing_calc,
            biaya_proses_order=biaya_proses,
            cadangan_retur_paket=cadangan_retur_paket_calc,
            min_beli=min_r,
            p_admin=persen_admin,
            p_gox=persen_gox,
            p_pajak=persen_pajak,
            p_aff=aff_r,
            p_iklan=ikl_r,
            p_voucher=persen_voucher_calc,
            mode_bulat=mode_bulat_calc,
        )

        if r_calc["error"]:
            hasil_list.append(
                {
                    "Nama Produk": row["Nama Produk"],
                    "Variasi": row["Variasi"],
                    "HPP (Rp)": hpp_r,
                    "Min. Beli": min_r,
                    "Harga Kompetitor": komp_r,
                    "Harga BEP / Pcs": 0.0,
                    "Harga Target": 0.0,
                    "Harga Masuk Akal": 0.0,
                    "Profit (Masuk Akal)": -1.0,
                    "Margin (%)": 0.0,
                    "Harga Coret": 0.0,
                    "Analisa Pasar": "Persen biaya+margin >= 100%",
                }
            )
        else:
            h_coret_ma = (
                bulatkan_harga(
                    ma_r["harga_masuk_akal"] / (1.0 - diskon_coret_massal / 100.0),
                    mode_bulat_calc,
                )
                if 0 < diskon_coret_massal < 99
                else ma_r["harga_masuk_akal"]
            )
            hasil_list.append(
                {
                    "Nama Produk": row["Nama Produk"],
                    "Variasi": row["Variasi"],
                    "HPP (Rp)": hpp_r,
                    "Min. Beli": min_r,
                    "Harga Kompetitor": komp_r,
                    "Harga BEP / Pcs": r_calc["harga_bep"],
                    "Harga Target": r_calc["harga_jual"],
                    "Harga Masuk Akal": ma_r["harga_masuk_akal"],
                    "Profit (Masuk Akal)": ma_r["profit_ma"],
                    "Margin (%)": ma_r["margin_ma"],
                    "Harga Coret": h_coret_ma,
                    "Analisa Pasar": ma_r["status_singkat"],
                }
            )

    df_hasil_massal = pd.DataFrame(hasil_list)

    st.markdown(
        '<div class="section-title-blue">Hasil Rekomendasi Harga Jual Masuk Akal (Massal)</div>',
        unsafe_allow_html=True,
    )
    st.dataframe(
        df_hasil_massal.style.format(
            {
                "HPP (Rp)": "Rp {:,.0f}",
                "Min. Beli": "{:d} pcs",
                "Harga Kompetitor": "Rp {:,.0f}",
                "Harga BEP / Pcs": "Rp {:,.0f}",
                "Harga Target": "Rp {:,.0f}",
                "Harga Masuk Akal": "Rp {:,.0f}",
                "Profit (Masuk Akal)": "Rp {:,.0f}",
                "Margin (%)": "{:.1f}%",
                "Harga Coret": "Rp {:,.0f}",
            }
        ).apply(warna_profit, subset=["Profit (Masuk Akal)", "Margin (%)"]),
        use_container_width=True,
        hide_index=True,
    )

    buf_out = io.BytesIO()
    with pd.ExcelWriter(buf_out, engine="openpyxl") as writer:
        df_hasil_massal.to_excel(writer, index=False, sheet_name="Rekomendasi_Harga_Jual")
    st.download_button(
        "Download Hasil Rekomendasi Harga Jual (.xlsx)",
        data=buf_out.getvalue(),
        file_name="rekomendasi_harga_jual_shopee.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        key="btn_dl_hasil_massal",
    )
