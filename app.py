import io
import math
import re
from difflib import SequenceMatcher
import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="FinShopee Pro — Dashboard Keuangan & Marketing",
    layout="wide",
    initial_sidebar_state="expanded",
)

# =========================================================
# CSS TEMA FINKAMI (SIDEBAR MERAH + KARTU PUTIH BERSIH)
# =========================================================
st.markdown(
    """
    <style>
        /* Latar utama bersih */
        [data-testid="stAppViewContainer"] {
            background-color: #F6F7FB;
        }
        [data-testid="stHeader"] {
            background-color: rgba(246, 247, 251, 0.85);
        }

        /* Sidebar Merah Gaya FinKami */
        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #DC2626 0%, #DF3B24 55%, #E3532B 100%) !important;
            border-right: none !important;
        }
        section[data-testid="stSidebar"] > div:first-child {
            padding-top: 1.1rem;
        }
        section[data-testid="stSidebar"] * {
            color: #FFFFFF;
        }
        section[data-testid="stSidebar"] .stButton > button {
            width: 100%;
            text-align: left !important;
            justify-content: flex-start !important;
            background-color: transparent !important;
            color: #FFFFFF !important;
            border: 1px solid transparent !important;
            border-radius: 9px !important;
            padding: 0.52rem 0.85rem !important;
            font-weight: 500 !important;
            font-size: 0.9rem !important;
            transition: all 0.15s ease;
            margin-bottom: 2px;
        }
        section[data-testid="stSidebar"] .stButton > button:hover {
            background-color: rgba(255, 255, 255, 0.14) !important;
        }
        section[data-testid="stSidebar"] .stButton > button[kind="primary"] {
            background-color: rgba(255, 255, 255, 0.22) !important;
            border: 1px solid rgba(255, 255, 255, 0.32) !important;
            font-weight: 700 !important;
            box-shadow: 0 2px 6px rgba(0, 0, 0, 0.08);
        }
        .fk-brand {
            display: flex;
            align-items: center;
            gap: 10px;
            padding: 4px 6px 14px 6px;
            border-bottom: 1px solid rgba(255, 255, 255, 0.18);
            margin-bottom: 14px;
        }
        .fk-logo-bars {
            display: flex;
            flex-direction: column;
            gap: 4px;
        }
        .fk-bar-1 { width: 16px; height: 5px; background: #FFFFFF; border-radius: 4px; }
        .fk-bar-2 { width: 24px; height: 5px; background: #FFFFFF; border-radius: 4px; }
        .fk-bar-3 { width: 28px; height: 5px; background: #FFFFFF; border-radius: 4px; }
        .fk-brand-name {
            font-size: 1.28rem;
            font-weight: 800;
            letter-spacing: -0.02em;
            color: #FFFFFF;
            line-height: 1.1;
        }
        .fk-brand-sub {
            font-size: 0.7rem;
            color: rgba(255, 255, 255, 0.8);
            font-weight: 600;
        }
        .fk-nav-group {
            font-size: 0.7rem;
            font-weight: 700;
            letter-spacing: 0.09em;
            color: rgba(255, 255, 255, 0.68) !important;
            text-transform: uppercase;
            margin: 14px 0 6px 8px;
        }
        .fk-profile-box {
            margin-top: 22px;
            padding: 10px 12px;
            border-radius: 10px;
            background: rgba(255, 255, 255, 0.14);
            border: 1px solid rgba(255, 255, 255, 0.2);
            display: flex;
            align-items: center;
            gap: 10px;
        }
        .fk-avatar {
            width: 34px;
            height: 34px;
            border-radius: 50%;
            background: rgba(255, 255, 255, 0.26);
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: 800;
            font-size: 0.82rem;
            color: #FFFFFF;
        }

        /* Tombol Utama di Area Konten */
        .main .stDownloadButton > button, .main .stButton > button {
            background-color: #DC2626 !important;
            color: #FFFFFF !important;
            border: none !important;
            border-radius: 8px !important;
            font-weight: 600 !important;
        }
        .main .stDownloadButton > button:hover, .main .stButton > button:hover {
            background-color: #B91C1C !important;
            color: #FFFFFF !important;
        }

        /* Top Page Header FinKami Style */
        .fk-topbar {
            background: #FFFFFF;
            border: 1px solid #E5E7EB;
            border-radius: 14px;
            padding: 16px 22px;
            margin-bottom: 18px;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 10px;
        }
        .fk-topbar h1 {
            margin: 0;
            font-size: 1.45rem;
            font-weight: 800;
            color: #111827 !important;
        }
        .fk-topbar p {
            margin: 3px 0 0 0;
            font-size: 0.88rem;
            color: #6B7280;
        }
        .fk-pill-row {
            display: flex;
            gap: 6px;
            flex-wrap: wrap;
        }
        .fk-pill {
            font-size: 0.75rem;
            font-weight: 700;
            padding: 4px 10px;
            border-radius: 999px;
            background: #F3F4F6;
            color: #4B5563;
            border: 1px solid #E5E7EB;
        }
        .fk-pill-ok {
            background: #ECFDF5;
            color: #065F46;
            border-color: #A7F3D0;
        }
        .fk-pill-beta {
            background: #EFF6FF;
            color: #1D4ED8;
            border-color: #BFDBFE;
        }

        /* Judul Seksi */
        .fk-section {
            color: #111827;
            font-size: 1.08rem;
            font-weight: 800;
            border-left: 4px solid #DC2626;
            padding-left: 10px;
            margin: 18px 0 10px 0;
        }
        .fk-section-blue {
            color: #1E3A8A;
            font-size: 1.08rem;
            font-weight: 800;
            border-left: 4px solid #2563EB;
            padding-left: 10px;
            margin: 18px 0 10px 0;
        }

        /* Kartu KPI Modern Putih */
        .kpi-card {
            background: #FFFFFF;
            padding: 16px 18px;
            border-radius: 14px;
            border: 1px solid #E5E7EB;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
            margin-bottom: 12px;
            min-height: 118px;
            position: relative;
        }
        .kpi-accent-red { border-top: 4px solid #DC2626; }
        .kpi-accent-blue { border-top: 4px solid #2563EB; }
        .kpi-accent-amber { border-top: 4px solid #F59E0B; }
        .kpi-accent-purple { border-top: 4px solid #7C3AED; }
        .kpi-accent-slate { border-top: 4px solid #475569; }
        .kpi-profit {
            background: linear-gradient(180deg, #F0FDF4 0%, #FFFFFF 100%);
            border: 1.5px solid #22C55E;
            border-top: 4px solid #16A34A;
        }
        .kpi-loss {
            background: linear-gradient(180deg, #FEF2F2 0%, #FFFFFF 100%);
            border: 1.5px solid #EF4444;
            border-top: 4px solid #DC2626;
        }
        .kpi-warn {
            background: linear-gradient(180deg, #FFFBEB 0%, #FFFFFF 100%);
            border: 1.5px solid #F59E0B;
        }
        .kpi-primary {
            background: linear-gradient(180deg, #EFF6FF 0%, #FFFFFF 100%);
            border: 1.5px solid #2563EB;
        }
        .kpi-label {
            font-size: 0.8rem;
            font-weight: 600;
            color: #6B7280;
            margin-bottom: 6px;
        }
        .kpi-value {
            font-size: 1.38rem;
            font-weight: 800;
            color: #111827;
            letter-spacing: -0.02em;
        }
        .kpi-profit .kpi-value { color: #15803D; }
        .kpi-loss .kpi-value { color: #DC2626; }
        .kpi-primary .kpi-value { color: #1D4ED8; }
        .kpi-sub {
            font-size: 0.76rem;
            color: #6B7280;
            margin-top: 6px;
            line-height: 1.35;
        }
        .kpi-badge {
            display: inline-block;
            margin-top: 6px;
            padding: 2px 10px;
            border-radius: 999px;
            font-size: 0.74rem;
            font-weight: 700;
        }
        .badge-green { background: #16A34A; color: #FFFFFF; }
        .badge-red { background: #DC2626; color: #FFFFFF; }
        .badge-blue { background: #2563EB; color: #FFFFFF; }
        .badge-amber { background: #D97706; color: #FFFFFF; }
    </style>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# INISIALISASI SESSION STATE (BIAR DATA AMAN SAAT PINDAH MENU)
# =========================================================
if "active_menu" not in st.session_state:
    st.session_state["active_menu"] = "Dashboard"

if "stored_files" not in st.session_state:
    st.session_state["stored_files"] = {}

if "cfg" not in st.session_state:
    st.session_state["cfg"] = {
        "biaya_proses": 1250,
        "persen_admin": 10.0,
        "persen_gox": 9.0,
        "persen_affiliate": 0.0,
        "persen_pajak": 0.5,
        "biaya_retur_default": 10000,
        "gabung_ganti_judul": True,
        "pisah_variasi": True,
        "masukkan_iklan_boncos": True,
        "masukkan_retur_tanpa_penjualan": True,
        "masukkan_aff_lain": True,
        "aff_fallback_nama": True,
        "kali_seribu_aff": False,
        "kali_seribu_order": None,
        "persen_iklan_calc": 10.0,
        "persen_voucher_calc": 0.0,
        "biaya_packing_calc": 500,
        "persen_retur_calc": 2.0,
        "mode_bulat_calc": "Naik ke Rp 100",
    }

if "manual_overrides" not in st.session_state:
    st.session_state["manual_overrides"] = {}

if "col_choices" not in st.session_state:
    st.session_state["col_choices"] = {}


# =========================================================
# FUNGSI PARSING & AUTO-GABUNG PRODUK
# =========================================================
def norm_text(s):
    return re.sub(r"\s+", " ", str(s).strip().lower())


def norm_order_id(s):
    txt = str(s).strip().lstrip("'").strip()
    return re.sub(r"[^A-Z0-9]", "", txt.upper())


def clean_ad_name(s):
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
    if not norm_a or not norm_b:
        return False
    if norm_a == norm_b:
        return True
    if extract_numbers(norm_a) != extract_numbers(norm_b):
        return False
    tok_a = extract_word_tokens(norm_a)
    tok_b = extract_word_tokens(norm_b)
    if min(len(tok_a), len(tok_b)) < 4:
        return False
    for w1, w2 in CONFLICT_PAIRS:
        if (w1 in tok_a and w2 in tok_b and w1 not in tok_b and w2 not in tok_a) or (
            w2 in tok_a and w1 in tok_b and w2 not in tok_b and w1 not in tok_a
        ):
            return False
    diff = tok_a ^ tok_b
    if (tok_a < tok_b or tok_b < tok_a) and len(diff) <= 2:
        return True
    union = tok_a | tok_b
    jaccard = len(tok_a & tok_b) / len(union) if union else 0.0
    seq_ratio = SequenceMatcher(None, norm_a, norm_b).ratio()
    if len(diff) <= 2 and jaccard >= 0.78 and seq_ratio >= 0.88:
        return True
    return False


def gabungkan_produk_ganti_judul(data_df, kol_sku_induk=None):
    df_out = data_df.copy()
    df_out["_produk_asli"] = df_out["_produk"]
    df_out["_pnorm_asli"] = df_out["_produk"].map(norm_text)

    merge_logs = []
    norm_to_canon_title = {}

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
                title_stats = grp.groupby("_produk")["_omzet"].sum().reset_index()
                title_stats["_len"] = title_stats["_produk"].str.len()
                canon_title = (
                    title_stats.sort_values(["_len", "_omzet"], ascending=[False, False])
                    .iloc[0]["_produk"]
                )
                for t in unique_titles:
                    tn = norm_text(t)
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

    if norm_to_canon_title:
        df_out["_produk"] = (
            df_out["_pnorm_asli"].map(lambda x: norm_to_canon_title.get(x, None)).fillna(df_out["_produk"])
        )

    stats_t2 = (
        df_out.groupby("_produk", as_index=False)
        .agg(
            Omzet=("_omzet", "sum"),
            Sku=("_sku_induk", lambda s: next((x for x in s if x != ""), "")),
        )
    )
    stats_t2["_norm"] = stats_t2["_produk"].map(norm_text)
    stats_t2["_len"] = stats_t2["_produk"].str.len()
    stats_t2 = stats_t2.sort_values(["_len", "Omzet"], ascending=[False, False]).reset_index(drop=True)

    canon_list = []
    t2_map = {}

    for _, row in stats_t2.iterrows():
        cur_title = row["_produk"]
        cur_norm = row["_norm"]
        cur_sku = row["Sku"]
        matched_canon = None

        for c_title, c_norm, c_sku in canon_list:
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

    norm_to_canon_norm = dict(zip(df_out["_pnorm_asli"], df_out["_pnorm"]))
    df_out.drop(columns=["_pnorm_step1"], inplace=True)
    return df_out, norm_to_canon_norm, merge_logs


def match_nama_ke_produk(raw_norm, ringkas_pnorms, norm_to_canon_norm=None):
    if not raw_norm:
        return None
    if raw_norm in ringkas_pnorms:
        return raw_norm
    if norm_to_canon_norm and raw_norm in norm_to_canon_norm:
        c = norm_to_canon_norm[raw_norm]
        if c in ringkas_pnorms:
            return c
    kandidat_edit = [p for p in ringkas_pnorms if is_same_edited_title(raw_norm, p)]
    if len(kandidat_edit) == 1:
        return kandidat_edit[0]
    if len(kandidat_edit) > 1:
        return max(kandidat_edit, key=lambda p: SequenceMatcher(None, raw_norm, p).ratio())
    if len(raw_norm) >= 25:
        pref_hits = [
            p
            for p in ringkas_pnorms
            if (p.startswith(raw_norm[:28]) or (len(p) >= 25 and raw_norm.startswith(p[:28])))
        ]
        if len(pref_hits) == 1:
            return pref_hits[0]
        if len(pref_hits) > 1:
            return max(pref_hits, key=lambda p: SequenceMatcher(None, raw_norm, p).ratio())
    return None


def clean_single_number(v):
    s = str(v).strip()
    if not s or s.lower() in ("nan", "none", "-", "n/a"):
        return 0.0
    if re.search(r"\d\s*[-–]\s*[^\s]", s):
        bagian = re.split(r"\s*[-–]\s*", s)
        angka_valid = [clean_single_number(b) for b in bagian if clean_single_number(b) > 0]
        if angka_valid:
            return min(angka_valid)

    # Cek singkatan rb / jt jika ada
    mult = 1.0
    s_low = s.lower()
    if "rb" in s_low:
        mult = 1000.0
    elif "jt" in s_low:
        mult = 1000000.0

    s = re.sub(r"[^\d.,-]", "", s)
    if not s or s in ("-", ".", ","):
        return 0.0
    if "." in s and "," in s:
        if s.rfind(",") > s.rfind("."):
            s = s.replace(".", "").replace(",", ".")
        else:
            s = s.replace(",", "")
    elif "." in s:
        parts = s.split(".")
        if len(parts) > 2:
            s = s.replace(".", "")
        elif len(parts) == 2:
            left = parts[0].lstrip("-")
            right = parts[1]
            if len(right) == 3 and 1 <= len(left) <= 3 and left != "0":
                s = s.replace(".", "")
    elif "," in s:
        parts = s.split(",")
        if len(parts) > 2:
            s = s.replace(",", "")
        elif len(parts) == 2:
            left = parts[0].lstrip("-")
            right = parts[1]
            if len(right) == 3 and 1 <= len(left) <= 3 and left != "0":
                s = s.replace(",", "")
            else:
                s = s.replace(",", ".")
    try:
        return float(s) * mult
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


def cari_kolom_penjualan_iklan(columns):
    cols_lower = {str(c).strip().lower(): c for c in columns}
    for k in ["omzet penjualan", "penjualan", "penjualan dari iklan", "gmv", "broad gmv", "sales"]:
        if k in cols_lower:
            return cols_lower[k]
    larangan = [
        "langsung", "direct", "produk", "terjual", "jumlah",
        "konversi", "per", "tingkat", "%", "biaya", "efektif",
    ]
    for cl, orig in cols_lower.items():
        if ("omzet" in cl or "penjualan" in cl or "gmv" in cl or "sales" in cl) and not any(
            x in cl for x in larangan
        ):
            return orig
    return None


def cari_kolom_komisi_affiliate(columns):
    cols_lower = {str(c).strip().lower(): c for c in columns}
    prioritas = [
        "biaya komisi ams",
        "ams commission fee",
        "estimasi komisi produk(rp)",
        "estimasi komisi produk",
        "komisi produk(rp)",
        "komisi produk",
        "komisi penjual(rp)",
        "komisi penjual",
        "total komisi produk(rp)",
        "total komisi produk",
        "estimasi komisi(rp)",
        "estimasi komisi",
        "estimasi komisi pesanan(rp)",
        "estimasi komisi pesanan",
        "total komisi pesanan(rp)",
        "total komisi pesanan",
        "total komisi(rp)",
        "total komisi",
        "komisi affiliate",
        "biaya affiliate",
        "pembayaran komisi",
        "est. commission",
        "estimated commission",
        "seller commission",
        "item commission",
        "komisi",
        "commission",
    ]
    for k in prioritas:
        if k in cols_lower:
            return cols_lower[k]
    larangan = ["%", "persen", "rate", "tingkat", "tarif", "rasio", "tipe", "jenis", "status", "mcn"]
    for cl, orig in cols_lower.items():
        if (
            "komisi" in cl
            or "ams" in cl
            or "affiliate" in cl
            or "commission" in cl
        ) and not any(x in cl for x in larangan):
            return orig
    return None


def cari_kolom_penjualan_affiliate(columns):
    cols_lower = {str(c).strip().lower(): c for c in columns}
    prioritas = [
        "nilai pembelian(rp)",
        "nilai pembelian",
        "total harga pembelian(rp)",
        "total harga pembelian",
        "jumlah pembelian(rp)",
        "jumlah pembelian",
        "penjualan(rp)",
        "penjualan",
        "omzet(rp)",
        "omzet",
        "purchase value",
        "order amount",
        "item price",
        "total sales",
        "gmv",
    ]
    for k in prioritas:
        if k in cols_lower:
            return cols_lower[k]
    larangan = ["komisi", "commission", "%", "persen", "jumlah produk", "qty", "kuantitas", "status"]
    for cl, orig in cols_lower.items():
        if ("nilai pembelian" in cl or "harga pembelian" in cl or "penjualan" in cl or "omzet" in cl or "purchase value" in cl) and not any(
            x in cl for x in larangan
        ):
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


def baca_file_tabel_umum(raw_bytes, filename):
    if filename.lower().endswith(".csv"):
        try:
            text = raw_bytes.decode("utf-8-sig")
        except UnicodeDecodeError:
            text = raw_bytes.decode("latin1")
        first = text.splitlines()[0] if text.splitlines() else ""
        sep = ";" if first.count(";") > first.count(",") else ","
        df = pd.read_csv(io.StringIO(text), sep=sep, dtype=str)
    else:
        df = pd.read_excel(io.BytesIO(raw_bytes), dtype=str)
    df.columns = [str(c).strip() for c in df.columns]
    return df


def baca_laporan_iklan_bytes(raw_bytes, filename):
    if filename.lower().endswith(".csv"):
        try:
            text = raw_bytes.decode("utf-8-sig")
        except UnicodeDecodeError:
            text = raw_bytes.decode("latin1")
        lines = text.splitlines()
        header_idx = 0
        for i, line in enumerate(lines[:35]):
            low = line.lower()
            if ("biaya" in low or "expense" in low or "pengeluaran" in low) and (
                "nama iklan" in low or "nama produk" in low or "kode produk" in low or "urutan" in low or "status" in low
            ):
                header_idx = i
                break
        header_line = lines[header_idx] if lines else ""
        sep = ";" if header_line.count(";") > header_line.count(",") else ","
        df_ads = pd.read_csv(io.StringIO("\n".join(lines[header_idx:])), sep=sep, dtype=str)
    else:
        raw_df = pd.read_excel(io.BytesIO(raw_bytes), header=None, dtype=str)
        header_idx = 0
        for i in range(min(35, len(raw_df))):
            row_txt = " ".join(raw_df.iloc[i].fillna("").astype(str).tolist()).lower()
            if ("biaya" in row_txt or "expense" in row_txt or "pengeluaran" in row_txt) and (
                "nama iklan" in row_txt or "nama produk" in row_txt or "kode produk" in row_txt or "urutan" in row_txt or "status" in row_txt
            ):
                header_idx = i
                break
        df_ads = raw_df.iloc[header_idx + 1 :].copy().reset_index(drop=True)
        df_ads.columns = [str(c).strip() for c in raw_df.iloc[header_idx].tolist()]
    df_ads.columns = [str(c).strip() for c in df_ads.columns]
    return df_ads


def baca_laporan_retur_bytes(raw_bytes, filename):
    if filename.lower().endswith(".csv"):
        try:
            text = raw_bytes.decode("utf-8-sig")
        except UnicodeDecodeError:
            text = raw_bytes.decode("latin1")
        lines = text.splitlines()
        header_idx = 0
        for i, line in enumerate(lines[:20]):
            low = line.lower()
            if "nama produk" in low or "product name" in low or "no. pesanan" in low or "order id" in low:
                header_idx = i
                break
        header_line = lines[header_idx] if lines else ""
        sep = ";" if header_line.count(";") > header_line.count(",") else ","
        df_ret = pd.read_csv(io.StringIO("\n".join(lines[header_idx:])), sep=sep, dtype=str)
    else:
        raw_df = pd.read_excel(io.BytesIO(raw_bytes), header=None, dtype=str)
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


def baca_laporan_affiliate_bytes(raw_bytes, filename):
    def is_header_aff(txt):
        has_id_or_prod = any(
            k in txt
            for k in ["no. pesanan", "id pesanan", "order id", "order sn", "nama produk", "product name", "nama item"]
        )
        has_comm = any(k in txt for k in ["komisi", "ams", "commission", "affiliate"])
        return has_id_or_prod and has_comm

    if filename.lower().endswith(".csv"):
        try:
            text = raw_bytes.decode("utf-8-sig")
        except UnicodeDecodeError:
            text = raw_bytes.decode("latin1")
        lines = text.splitlines()
        header_idx = 0
        for i, line in enumerate(lines[:40]):
            if is_header_aff(line.lower()):
                header_idx = i
                break
        header_line = lines[header_idx] if lines else ""
        sep = ";" if header_line.count(";") > header_line.count(",") else ","
        df_aff = pd.read_csv(io.StringIO("\n".join(lines[header_idx:])), sep=sep, dtype=str)
        df_aff.columns = [str(c).strip() for c in df_aff.columns]
        return df_aff

    excel_aff = pd.ExcelFile(io.BytesIO(raw_bytes))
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


def baca_laporan_roas_bytes(raw_bytes, filename):
    def is_header_roas(txt):
        has_val = any(
            k in txt
            for k in [
                "kompensasi", "compensation", "saldo gratis", "free ads",
                "kredit", "credit", "rebate", "perubahan saldo", "pengembalian", "nominal", "amount", "jumlah",
            ]
        )
        has_ctx = any(
            k in txt
            for k in [
                "nama iklan", "nama produk", "product name", "ad name",
                "kode produk", "id iklan", "tanggal", "waktu", "date", "time", "status", "transaksi", "periode", "urutan",
            ]
        )
        return has_val and has_ctx

    if filename.lower().endswith(".csv"):
        try:
            text = raw_bytes.decode("utf-8-sig")
        except UnicodeDecodeError:
            text = raw_bytes.decode("latin1")
        lines = text.splitlines()
        header_idx = 0
        for i, line in enumerate(lines[:40]):
            if is_header_roas(line.lower()):
                header_idx = i
                break
        header_line = lines[header_idx] if lines else ""
        sep = ";" if header_line.count(";") > header_line.count(",") else ","
        df_r = pd.read_csv(io.StringIO("\n".join(lines[header_idx:])), sep=sep, dtype=str)
        df_r.columns = [str(c).strip() for c in df_r.columns]
        return df_r

    excel_r = pd.ExcelFile(io.BytesIO(raw_bytes))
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


def warna_channel(col):
    styles = []
    for v in col:
        s = str(v)
        if "Affiliate" in s and "Iklan" in s:
            styles.append("background-color: #FEF3C7; color: #92400E; font-weight: 700;")
        elif "Affiliate" in s:
            styles.append("background-color: #F3E8FF; color: #6B21A8; font-weight: 700;")
        elif "Iklan" in s:
            styles.append("background-color: #DBEAFE; color: #1E40AF; font-weight: 700;")
        else:
            styles.append("background-color: #ECFDF5; color: #065F46; font-weight: 600;")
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
    hpp, biaya_packing, biaya_proses_order, cadangan_retur_paket, min_beli,
    p_admin, p_gox, p_pajak, p_aff, p_iklan, p_voucher,
    mode_target, nilai_target, mode_bulat, persen_diskon_coret=0.0,
):
    min_beli = max(1, int(min_beli))
    biaya_proses_pcs = biaya_proses_order / min_beli
    cadangan_retur_pcs = cadangan_retur_paket / min_beli
    biaya_tetap = hpp + biaya_packing + biaya_proses_pcs + cadangan_retur_pcs

    total_persen_biaya = p_admin + p_gox + p_pajak + p_aff + p_iklan + p_voucher
    r = total_persen_biaya / 100.0
    r_non_iklan = (p_admin + p_gox + p_pajak + p_aff + p_voucher) / 100.0

    if r >= 1.0:
        return {"error": f"Total potongan ({total_persen_biaya:.1f}%) mencapai 100% atau lebih."}

    harga_bep = biaya_tetap / (1.0 - r)
    if mode_target == "Nominal Rupiah (Rp)":
        harga_mentah = (biaya_tetap + nilai_target) / (1.0 - r)
    else:
        m = nilai_target / 100.0
        if (r + m) >= 1.0:
            return {"error": f"Total potongan + Target Margin = {total_persen_biaya + nilai_target:.1f}% (harus < 100%)."}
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
    margin_persen = (profit_bersih / harga_jual * 100.0) if harga_jual > 0 else 0.0
    max_acos = ((harga_jual * (1.0 - r_non_iklan) - biaya_tetap) / harga_jual * 100.0) if harga_jual > 0 else 0.0
    harga_coret = bulatkan_harga(harga_jual / (1.0 - persen_diskon_coret / 100.0), mode_bulat) if 0 < persen_diskon_coret < 99 else harga_jual

    return {
        "error": None,
        "min_beli": min_beli,
        "biaya_proses_pcs": biaya_proses_pcs,
        "cadangan_retur_pcs": cadangan_retur_pcs,
        "biaya_tetap": biaya_tetap,
        "harga_bep": math.ceil(harga_bep),
        "harga_bep_bulat": bulatkan_harga(harga_bep, mode_bulat),
        "harga_mentah": harga_mentah,
        "harga_jual": harga_jual,
        "harga_coret": harga_coret,
        "total_belanja_min": harga_jual * min_beli,
        "rp_admin": rp_admin,
        "rp_gox": rp_gox,
        "rp_pajak": rp_pajak,
        "rp_aff": rp_aff,
        "rp_iklan": rp_iklan,
        "rp_voucher": rp_voucher,
        "profit_bersih": profit_bersih,
        "profit_per_order": profit_per_order,
        "margin_persen": margin_persen,
        "max_acos": max_acos,
    }


def simulasi_harga_manual(
    harga_uji, hpp, biaya_packing, biaya_proses_order, cadangan_retur_paket, min_beli,
    p_admin, p_gox, p_pajak, p_aff, p_iklan, p_voucher,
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
    max_acos = ((harga_uji * (1.0 - r_non_iklan) - biaya_tetap) / harga_uji * 100.0) if harga_uji > 0 else 0.0

    biaya_paket_tetap = biaya_proses_order + cadangan_retur_paket
    kontribusi_per_pcs = harga_uji * (1.0 - r) - hpp - biaya_packing
    min_beli_bep = None if kontribusi_per_pcs <= 0 else max(1, math.ceil(biaya_paket_tetap / kontribusi_per_pcs))
    return profit, margin, max_acos, potongan_rp, min_beli_bep, kontribusi_per_pcs


def hitung_harga_masuk_akal(
    harga_komp, res_target, hpp, biaya_packing, biaya_proses_order, cadangan_retur_paket,
    min_beli, p_admin, p_gox, p_pajak, p_aff, p_iklan, p_voucher, mode_bulat,
):
    if res_target["error"]:
        return {"harga_masuk_akal": 0.0, "profit_ma": -1.0, "margin_ma": 0.0, "status_singkat": "ERROR", "saran": res_target["error"], "warna": "loss"}
    h_target = res_target["harga_jual"]
    h_bep = res_target["harga_bep"]
    h_bep_bulat = res_target["harga_bep_bulat"]

    if harga_komp <= 0:
        return {
            "harga_masuk_akal": h_target, "profit_ma": res_target["profit_bersih"],
            "margin_ma": res_target["margin_persen"], "status_singkat": "SESUAI TARGET",
            "saran": "Isi Harga Kompetitor untuk cek apakah harga ini masuk akal di pasaran.", "warna": "primary",
        }
    if h_target <= harga_komp:
        selisih = harga_komp - h_target
        status_s = "SANGAT KOMPETITIF" if selisih >= 2000 else ("UNGGUL DARI PASAR" if selisih > 0 else "SETARA PASAR")
        saran = (
            f"Lebih murah Rp {selisih:,.0f} dari kompetitor & tetap capai target untung."
            if selisih > 0 else "Harga target pas sama dengan kompetitor dan sudah sesuai target untung."
        )
        return {"harga_masuk_akal": h_target, "profit_ma": res_target["profit_bersih"], "margin_ma": res_target["margin_persen"], "status_singkat": status_s, "saran": saran, "warna": "profit"}
    if harga_komp >= h_bep:
        p_k, m_k, _, _, _, _ = simulasi_harga_manual(
            harga_komp, hpp, biaya_packing, biaya_proses_order, cadangan_retur_paket, min_beli,
            p_admin, p_gox, p_pajak, p_aff, p_iklan, p_voucher,
        )
        return {
            "harga_masuk_akal": harga_komp, "profit_ma": p_k, "margin_ma": m_k,
            "status_singkat": "KOMPROMI IKUT PASAR",
            "saran": f"Target Rp {h_target:,.0f} di atas pasar. Paling masuk akal ikut Rp {harga_komp:,.0f} (untung Rp {p_k:,.0f}/pcs, margin {m_k:.1f}%).",
            "warna": "warn",
        }

    _, _, _, _, min_beli_bep_komp, _ = simulasi_harga_manual(
        harga_komp, hpp, biaya_packing, biaya_proses_order, cadangan_retur_paket, min_beli,
        p_admin, p_gox, p_pajak, p_aff, p_iklan, p_voucher,
    )
    if min_beli_bep_komp is not None and min_beli_bep_komp <= 20:
        p_naik, m_naik, _, _, _, _ = simulasi_harga_manual(
            harga_komp, hpp, biaya_packing, biaya_proses_order, cadangan_retur_paket, min_beli_bep_komp,
            p_admin, p_gox, p_pajak, p_aff, p_iklan, p_voucher,
        )
        return {
            "harga_masuk_akal": harga_komp, "profit_ma": p_naik, "margin_ma": m_naik,
            "status_singkat": f"NAIKKAN MIN. BELI -> {min_beli_bep_komp} PCS",
            "saran": f"Ikut pasar Rp {harga_komp:,.0f} tetap aman jika pasang Min. Beli {min_beli_bep_komp} pcs (profit Rp {p_naik:,.0f}/pcs).",
            "warna": "warn",
        }

    p_bep, m_bep, _, _, _, _ = simulasi_harga_manual(
        h_bep_bulat, hpp, biaya_packing, biaya_proses_order, cadangan_retur_paket, min_beli,
        p_admin, p_gox, p_pajak, p_aff, p_iklan, p_voucher,
    )
    return {
        "harga_masuk_akal": h_bep_bulat, "profit_ma": p_bep, "margin_ma": m_bep,
        "status_singkat": "PERANG HARGA (JANGAN IKUT)",
        "saran": f"Kompetitor Rp {harga_komp:,.0f} di bawah BEP Rp {h_bep:,.0f}. Batas bawah aman tetap di Rp {h_bep_bulat:,.0f}.",
        "warna": "loss",
    }


# =========================================================
# MESIN UTAMA: PROSES SEMUA FILE & HITUNG PROFIT + MARKETING
# =========================================================
def proses_semua_laporan(stored_files, cfg, manual_overrides, col_choices):
    if "pesanan" not in stored_files:
        return None

    f_ord = stored_files["pesanan"]
    if f_ord["name"].lower().endswith(".csv"):
        df = baca_file_tabel_umum(f_ord["bytes"], f_ord["name"])
    else:
        excel_file = pd.ExcelFile(io.BytesIO(f_ord["bytes"]))
        sheet_sel = col_choices.get("ord_sheet", excel_file.sheet_names[0])
        if sheet_sel not in excel_file.sheet_names:
            sheet_sel = excel_file.sheet_names[0]
        header_row = int(col_choices.get("ord_header", 0))
        df = pd.read_excel(io.BytesIO(f_ord["bytes"]), sheet_name=sheet_sel, header=header_row, dtype=str)
        df.columns = [str(c).strip() for c in df.columns]

    cols = list(df.columns)
    def_order = cari_kolom(cols, ["No. Pesanan", "Order ID", "ID Pesanan"])
    def_status = cari_kolom(cols, ["Status Pesanan", "Order Status"])
    def_produk = cari_kolom(cols, ["Nama Produk", "Product Name"])
    def_sku_induk = cari_kolom(cols, ["SKU Induk", "Parent SKU", "Kode Produk", "Product ID"])
    def_variasi = cari_kolom(cols, ["Nama Variasi", "Variation Name", "Variasi"])
    def_qty = cari_kolom(cols, ["Jumlah", "Quantity", "Qty"])
    def_omzet = cari_kolom(
        cols, ["Total Harga Produk", "Subtotal Pesanan", "Harga Setelah Diskon", "Subtotal", "Total Pembayaran"]
    )

    if not def_produk or not def_qty or not def_omzet:
        return {"error": "File #1 bukan Laporan Pesanan Shopee (kolom Nama Produk / Jumlah / Total Harga Produk tidak ditemukan)."}

    kolom_order = col_choices.get("ord_order", def_order) if col_choices.get("ord_order") in cols else (def_order or cols[0])
    kolom_produk = col_choices.get("ord_produk", def_produk) if col_choices.get("ord_produk") in cols else def_produk
    kolom_sku_induk = col_choices.get("ord_sku", def_sku_induk)
    if kolom_sku_induk not in cols:
        kolom_sku_induk = def_sku_induk
    kolom_variasi = col_choices.get("ord_variasi", def_variasi)
    if kolom_variasi not in cols:
        kolom_variasi = def_variasi
    kolom_qty = col_choices.get("ord_qty", def_qty) if col_choices.get("ord_qty") in cols else def_qty
    kolom_omzet = col_choices.get("ord_omzet", def_omzet) if col_choices.get("ord_omzet") in cols else def_omzet
    kolom_status = def_status

    data = df.copy()
    if kolom_status:
        status_str = data[kolom_status].astype(str).str.lower()
        if status_str.str.contains("selesai|completed").any():
            data = data[status_str.str.contains("selesai|completed")].copy()

    if data.empty:
        return {"error": "Tidak ada pesanan berstatus 'Selesai' di file Pesanan."}

    data["_qty"] = parse_rupiah(data[kolom_qty])
    data["_omzet"] = parse_rupiah(data[kolom_omzet])
    data["_order"] = data[kolom_order].map(norm_order_id)
    data["_produk"] = data[kolom_produk].fillna("Tanpa Nama").astype(str).str.strip()

    total_qty_cek = data["_qty"].sum()
    rata2_harga = (data["_omzet"].sum() / total_qty_cek) if total_qty_cek > 0 else 0
    auto_kali_1000 = 0 < rata2_harga < 500
    kali_seribu = auto_kali_1000 if cfg.get("kali_seribu_order") is None else bool(cfg["kali_seribu_order"])
    if kali_seribu:
        data["_omzet"] = data["_omzet"] * 1000.0

    # --- AUTO-GABUNG PRODUK GANTI JUDUL / SKU INDUK SAMA ---
    merge_logs = []
    if cfg["gabung_ganti_judul"]:
        data, norm_to_canon_norm, merge_logs = gabungkan_produk_ganti_judul(data, kol_sku_induk=kolom_sku_induk)
    else:
        data["_pnorm"] = data["_produk"].map(norm_text)
        data["_sku_induk"] = (
            data[kolom_sku_induk].fillna("").astype(str).str.strip()
            if kolom_sku_induk and kolom_sku_induk in data.columns else ""
        )
        norm_to_canon_norm = dict(zip(data["_pnorm"], data["_pnorm"]))

    sku_to_pnorm = {}
    for sku_v, p_n in zip(data["_sku_induk"], data["_pnorm"]):
        if sku_v and sku_v not in ("-", "0", "nan", "none"):
            sku_to_pnorm[sku_v] = p_n

    jumlah_baris_per_order = data.groupby("_order")["_order"].transform("count")
    data["_biaya_proses"] = cfg["biaya_proses"] / jumlah_baris_per_order

    pakai_variasi = cfg["pisah_variasi"] and (kolom_variasi is not None)
    if pakai_variasi:
        data["_variasi"] = (
            data[kolom_variasi].fillna("-").astype(str).str.strip().replace({"": "-", "nan": "-", "None": "-"})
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
        .sort_values(["Omzet_Rp"], ascending=[False])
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
    ringkas["Omzet Iklan (Rp)"] = 0.0
    ringkas["Proteksi ROAS (Rp)"] = 0.0
    ringkas["Affiliate (%)"] = float(cfg["persen_affiliate"])
    ringkas["Omzet Affiliate (Rp)"] = 0.0
    ringkas["Retur (Pcs)"] = 0.0
    ringkas["Biaya Retur (Rp)"] = 0.0

    ringkas_pnorms_set = set(ringkas["Nama Produk"].map(norm_text).unique())
    status_pesan = []

    # --- 1. MUAT MASTER HPP ---
    if "hpp" in stored_files:
        try:
            f_h = stored_files["hpp"]
            df_hpp = baca_file_tabel_umum(f_h["bytes"], f_h["name"])
            col_p = cari_kolom(df_hpp.columns, ["Nama Produk", "Produk"])
            col_v = cari_kolom(df_hpp.columns, ["Variasi", "Nama Variasi"])
            col_h = cari_kolom(df_hpp.columns, ["HPP / Pcs (Rp)", "HPP per Pcs (Rp)", "HPP"])
            col_i = cari_kolom(df_hpp.columns, ["Iklan (%)", "Biaya Iklan (%)", "Iklan"])
            col_a = cari_kolom(df_hpp.columns, ["Affiliate (%)", "Biaya Affiliate (%)", "Affiliate"])

            if col_p and col_h:
                df_hpp["_p"] = df_hpp[col_p].fillna("").astype(str).map(norm_text).map(lambda x: norm_to_canon_norm.get(x, x))
                df_hpp["_h"] = parse_rupiah(df_hpp[col_h])
                df_hpp["_i"] = parse_rupiah(df_hpp[col_i]) if col_i else 0.0
                df_hpp["_a"] = parse_rupiah(df_hpp[col_a]) if col_a else 0.0
                pakai_aff_m = bool(col_a and (df_hpp["_a"] > 0).any())
                df_hpp_s = df_hpp.sort_values("_h", ascending=True)

                if pakai_variasi and col_v:
                    df_hpp_s["_v"] = df_hpp_s[col_v].fillna("-").astype(str).map(norm_text).replace({"": "-", "nan": "-"})
                    map_h = dict(zip(zip(df_hpp_s["_p"], df_hpp_s["_v"]), df_hpp_s["_h"]))
                    map_i = dict(zip(zip(df_hpp_s["_p"], df_hpp_s["_v"]), df_hpp_s["_i"]))
                    map_a = dict(zip(zip(df_hpp_s["_p"], df_hpp_s["_v"]), df_hpp_s["_a"]))
                    kunci = list(zip(ringkas["Nama Produk"].map(norm_text), ringkas["Variasi"].map(norm_text)))
                    ringkas["HPP / Pcs (Rp)"] = [map_h.get(k, 0.0) for k in kunci]
                    ringkas["Iklan (%)"] = [map_i.get(k, 0.0) for k in kunci]
                    if pakai_aff_m:
                        ringkas["Affiliate (%)"] = [map_a.get(k, float(cfg["persen_affiliate"])) for k in kunci]
                else:
                    map_h = dict(zip(df_hpp_s["_p"], df_hpp_s["_h"]))
                    map_i = dict(zip(df_hpp_s["_p"], df_hpp_s["_i"]))
                    map_a = dict(zip(df_hpp_s["_p"], df_hpp_s["_a"]))
                    ringkas["HPP / Pcs (Rp)"] = ringkas["Nama Produk"].map(norm_text).map(map_h).fillna(0.0)
                    ringkas["Iklan (%)"] = ringkas["Nama Produk"].map(norm_text).map(map_i).fillna(0.0)
                    if pakai_aff_m:
                        ringkas["Affiliate (%)"] = ringkas["Nama Produk"].map(norm_text).map(map_a).fillna(float(cfg["persen_affiliate"]))
                status_pesan.append(("ok", f"Master HPP dimuat ({f_h['name']})."))
        except Exception as e:
            status_pesan.append(("err", f"Gagal baca Master HPP: {e}"))

    # --- 2. LAPORAN IKLAN SHOPEE (BIAYA + OMZET IKLAN) ---
    total_iklan_boncos = 0.0
    df_iklan_boncos = pd.DataFrame()
    iklan_aktif = False

    if "iklan" in stored_files:
        try:
            f_a = stored_files["iklan"]
            df_ads = baca_laporan_iklan_bytes(f_a["bytes"], f_a["name"])
            ads_cols = list(df_ads.columns)
            def_ads_nama = cari_kolom(ads_cols, ["Nama Iklan", "Nama Produk", "Product Name", "Ad Name"])
            def_ads_kode = cari_kolom(ads_cols, ["Kode Produk", "Product ID", "SKU Induk"])
            def_ads_biaya = cari_kolom_biaya_iklan(ads_cols)
            def_ads_omzet = cari_kolom_penjualan_iklan(ads_cols)

            if def_ads_nama and def_ads_biaya:
                ads_c = df_ads.copy()
                ads_c["_nama_asli"] = ads_c[def_ads_nama].fillna("").astype(str).str.strip()
                ads_c["_norm"] = ads_c["_nama_asli"].map(lambda x: norm_text(clean_ad_name(x)))
                ads_c["_kode"] = ads_c[def_ads_kode].fillna("").astype(str).str.strip() if def_ads_kode else ""
                ads_c["_biaya"] = parse_rupiah(ads_c[def_ads_biaya])
                ads_c["_omzet_ads"] = parse_rupiah(ads_c[def_ads_omzet]) if def_ads_omzet else 0.0

                ads_c = ads_c[
                    (ads_c["_norm"] != "")
                    & (~ads_c["_norm"].isin(["total", "ringkasan", "keseluruhan", "jumlah", "-", "nan"]))
                    & ((ads_c["_biaya"] > 0) | (ads_c["_omzet_ads"] > 0))
                ]
                ads_grp = ads_c.groupby("_norm", as_index=False).agg(
                    Nama_Iklan=("_nama_asli", "first"),
                    Kode=("_kode", "first"),
                    Biaya_Rp=("_biaya", "sum"),
                    Omzet_Ads=("_omzet_ads", "sum"),
                )

                prod_biaya_ads = {}
                prod_omzet_ads = {}
                unmatched_ads = []
                jml_cocok_ads = 0

                for _, arow in ads_grp.iterrows():
                    target_p = None
                    if arow["Kode"] and arow["Kode"] in sku_to_pnorm:
                        cand = sku_to_pnorm[arow["Kode"]]
                        if cand in ringkas_pnorms_set:
                            target_p = cand
                    if target_p is None:
                        target_p = match_nama_ke_produk(arow["_norm"], ringkas_pnorms_set, norm_to_canon_norm)

                    if target_p is not None:
                        prod_biaya_ads[target_p] = prod_biaya_ads.get(target_p, 0.0) + arow["Biaya_Rp"]
                        prod_omzet_ads[target_p] = prod_omzet_ads.get(target_p, 0.0) + arow["Omzet_Ads"]
                        jml_cocok_ads += 1
                    elif arow["Biaya_Rp"] > 0:
                        unmatched_ads.append({"Nama Iklan (0 Penjualan / Nama Beda)": arow["Nama_Iklan"], "Biaya Iklan (Rp)": arow["Biaya_Rp"]})

                ringkas["_pnorm"] = ringkas["Nama Produk"].map(norm_text)
                omz_prod = ringkas.groupby("_pnorm")["Omzet (Rp)"].transform("sum")
                b_ads_row = ringkas["_pnorm"].map(prod_biaya_ads).fillna(0.0)
                o_ads_row = ringkas["_pnorm"].map(prod_omzet_ads).fillna(0.0)

                pct_iklan = []
                omz_ads_prop = []
                for idx in range(len(ringkas)):
                    op = omz_prod.iloc[idx]
                    orow = ringkas.loc[idx, "Omzet (Rp)"]
                    bp = b_ads_row.iloc[idx]
                    oa = o_ads_row.iloc[idx]
                    pct_iklan.append(round((bp / op) * 100.0, 2) if (op > 0 and bp > 0) else 0.0)
                    omz_ads_prop.append(round(oa * (orow / op), 0) if (op > 0 and oa > 0) else 0.0)

                ringkas["Iklan (%)"] = pct_iklan
                ringkas["Omzet Iklan (Rp)"] = omz_ads_prop
                ringkas.drop(columns=["_pnorm"], inplace=True)
                iklan_aktif = True

                if unmatched_ads:
                    df_iklan_boncos = pd.DataFrame(unmatched_ads)
                    total_iklan_boncos = df_iklan_boncos["Biaya Iklan (Rp)"].sum()
                status_pesan.append(("ok", f"Iklan terbaca: {jml_cocok_ads} iklan cocok (Total kotor Rp {ads_grp['Biaya_Rp'].sum():,.0f})."))
            else:
                status_pesan.append(("err", f"Kolom Nama Iklan / Biaya tidak ditemukan di file Iklan. Kolom: {ads_cols}"))
        except Exception as e:
            status_pesan.append(("err", f"Gagal baca Iklan: {e}"))

    # --- 3. PROTEKSI ROAS (#5) ---
    total_roas_tambahan = 0.0
    df_roas_detail = pd.DataFrame()
    if "roas" in stored_files:
        try:
            f_r = stored_files["roas"]
            df_roas_raw = baca_laporan_roas_bytes(f_r["bytes"], f_r["name"])
            rcols = list(df_roas_raw.columns)
            def_rnom = cari_kolom_kompensasi_roas(rcols)
            def_rnama = cari_kolom(rcols, ["Nama Iklan", "Nama Produk", "Product Name", "Ad Name", "Judul Produk"])
            def_rkode = cari_kolom(rcols, ["Kode Produk", "Product ID", "SKU Induk"])
            def_rst = cari_kolom(rcols, ["Status", "Status Kompensasi", "Status Klaim"])
            def_rtp = cari_kolom(rcols, ["Jenis Transaksi", "Tipe Transaksi", "Deskripsi", "Keterangan", "Type"])

            if def_rnom:
                rc = df_roas_raw.copy()
                rc = rc[~rc[rcols[0]].fillna("").astype(str).map(norm_text).isin(["total", "ringkasan", "keseluruhan", "jumlah"])].copy()
                if def_rtp:
                    tpl = rc[def_rtp].fillna("").astype(str).str.lower()
                    mask_r = tpl.str.contains("proteksi|roas|kompensasi|compensation|rebate|gratis|pengembalian|klaim")
                    if mask_r.any():
                        rc = rc[mask_r].copy()
                if def_rst:
                    stl = rc[def_rst].fillna("").astype(str).str.lower()
                    rc = rc[~stl.str.contains("gagal|ditolak|batal|cancel|tidak memenuhi|ineligible|rejected|failed|kedaluwarsa|expired")].copy()
                rc["_roas_rp"] = parse_rupiah(rc[def_rnom]).abs()
                rc = rc[rc["_roas_rp"] > 0].copy()

                if not rc.empty:
                    tot_r_file = rc["_roas_rp"].sum()
                    dcols = [c for c in [def_rnama, def_rtp, def_rst] if c]
                    df_roas_detail = rc[dcols + ["_roas_rp"]].rename(columns={"_roas_rp": "Kompensasi Proteksi ROAS (Rp)"})

                    if def_rnama:
                        rc["_norm"] = rc[def_rnama].fillna("").astype(str).map(lambda x: norm_text(clean_ad_name(x)))
                        rc["_kode"] = rc[def_rkode].fillna("").astype(str).str.strip() if def_rkode else ""
                        rc_v = rc[(rc["_norm"] != "") & (~rc["_norm"].isin(["total", "ringkasan", "jumlah", "-", "nan"]))]
                        rg = rc_v.groupby("_norm", as_index=False).agg(Kode=("_kode", "first"), Kom=("_roas_rp", "sum"))
                        prod_roas = {}
                        for _, rrow in rg.iterrows():
                            tp = sku_to_pnorm.get(rrow["Kode"]) if rrow["Kode"] in sku_to_pnorm else None
                            if tp not in ringkas_pnorms_set:
                                tp = match_nama_ke_produk(rrow["_norm"], ringkas_pnorms_set, norm_to_canon_norm)
                            if tp:
                                prod_roas[tp] = prod_roas.get(tp, 0.0) + rrow["Kom"]
                        ringkas["_pnorm"] = ringkas["Nama Produk"].map(norm_text)
                        omz_p = ringkas.groupby("_pnorm")["Omzet (Rp)"].transform("sum")
                        roas_rows = []
                        for i in range(len(ringkas)):
                            rp = prod_roas.get(ringkas.loc[i, "_pnorm"], 0.0)
                            ot = omz_p.iloc[i]
                            orw = ringkas.loc[i, "Omzet (Rp)"]
                            roas_rows.append(round(rp * (orw / ot), 0) if (rp > 0 and ot > 0) else 0.0)
                        ringkas["Proteksi ROAS (Rp)"] = roas_rows
                        ringkas.drop(columns=["_pnorm"], inplace=True)
                        total_roas_tambahan = max(0.0, tot_r_file - sum(roas_rows))
                    else:
                        total_roas_tambahan = float(tot_r_file)
                    status_pesan.append(("ok", f"Proteksi ROAS terbaca: Total kompensasi Rp {tot_r_file:,.0f}."))
            else:
                status_pesan.append(("err", f"Kolom kompensasi Proteksi ROAS tidak ketemu. Kolom: {rcols}"))
        except Exception as e:
            status_pesan.append(("err", f"Gagal baca Proteksi ROAS: {e}"))

    # --- 4. LAPORAN RETUR (#3) ---
    total_retur_tanpa_penjualan = 0.0
    df_retur_tanpa_penjualan = pd.DataFrame()
    if "retur" in stored_files:
        try:
            f_rt = stored_files["retur"]
            df_ret = baca_laporan_retur_bytes(f_rt["bytes"], f_rt["name"])
            rt_cols = list(df_ret.columns)
            def_rt_ord = cari_kolom(rt_cols, ["No. Pesanan", "No. Pengembalian", "Order ID", "Return SN"])
            def_rt_prod = cari_kolom(rt_cols, ["Nama Produk", "Product Name"])
            def_rt_var = cari_kolom(rt_cols, ["Nama Variasi", "Variation Name", "Variasi"])
            def_rt_qty = cari_kolom(rt_cols, ["Jumlah Produk Dikembalikan", "Jumlah Dikembalikan", "Return Quantity", "Jumlah", "Qty"])
            def_rt_biaya = cari_kolom(rt_cols, ["Biaya Pengiriman Pengembalian", "Biaya Ongkir Pengembalian", "Biaya Retur", "Return Shipping Fee"])

            if def_rt_prod:
                rtc = df_ret.copy()
                rtc["_nama_asli"] = rtc[def_rt_prod].fillna("").astype(str).str.strip()
                rtc["_pnorm_raw"] = rtc["_nama_asli"].map(norm_text)
                rtc = rtc[(rtc["_pnorm_raw"] != "") & (~rtc["_pnorm_raw"].isin(["total", "jumlah", "-", "nan"]))].copy()
                rtc["_pnorm"] = rtc["_pnorm_raw"].map(lambda x: match_nama_ke_produk(x, ringkas_pnorms_set, norm_to_canon_norm) or x)
                rtc["_var_asli"] = rtc[def_rt_var].fillna("-").astype(str).str.strip().replace({"": "-", "nan": "-"}) if def_rt_var else "-"
                rtc["_vnorm"] = rtc["_var_asli"].map(norm_text)
                rtc["_qty_ret"] = parse_rupiah(rtc[def_rt_qty]).clip(lower=1.0) if def_rt_qty else 1.0

                pakai_b_file = False
                if def_rt_biaya:
                    bf = parse_rupiah(rtc[def_rt_biaya]).abs()
                    if bf.sum() > 0:
                        rtc["_biaya_ret"] = bf
                        pakai_b_file = True
                if not pakai_b_file:
                    if def_rt_ord:
                        rtc["_ord_ret"] = rtc[def_rt_ord].map(norm_order_id)
                        bpo = rtc.groupby("_ord_ret")["_ord_ret"].transform("count")
                        rtc["_biaya_ret"] = cfg["biaya_retur_default"] / bpo
                    else:
                        rtc["_biaya_ret"] = rtc["_qty_ret"] * cfg["biaya_retur_default"]

                ringkas["_pnorm"] = ringkas["Nama Produk"].map(norm_text)
                if pakai_variasi:
                    ringkas["_vnorm"] = ringkas["Variasi"].map(norm_text)
                qty_r = [0.0] * len(ringkas)
                biaya_r = [0.0] * len(ringkas)
                unm_r = []

                idx_p_map = {}
                for i in range(len(ringkas)):
                    idx_p_map.setdefault(ringkas.loc[i, "_pnorm"], []).append(i)
                idx_pv = {(ringkas.loc[i, "_pnorm"], ringkas.loc[i, "_vnorm"]): i for i in range(len(ringkas))} if pakai_variasi else {}

                grp_cols_rt = ["_pnorm", "_vnorm"] if (pakai_variasi and def_rt_var) else ["_pnorm"]
                rt_grp = rtc.groupby(grp_cols_rt, as_index=False).agg(
                    Nama_Produk=("_nama_asli", "first"),
                    Retur_Pcs=("_qty_ret", "sum"),
                    Biaya_Retur=("_biaya_ret", "sum"),
                )
                for _, rrow in rt_grp.iterrows():
                    if pakai_variasi and def_rt_var and (rrow["_pnorm"], rrow["_vnorm"]) in idx_pv:
                        i = idx_pv[(rrow["_pnorm"], rrow["_vnorm"])]
                        qty_r[i] += rrow["Retur_Pcs"]
                        biaya_r[i] += rrow["Biaya_Retur"]
                    elif rrow["_pnorm"] in idx_p_map:
                        idxs = idx_p_map[rrow["_pnorm"]]
                        tot_o = sum(ringkas.loc[i, "Omzet (Rp)"] for i in idxs)
                        qty_r[idxs[0]] += rrow["Retur_Pcs"]
                        for i in idxs:
                            prop = (ringkas.loc[i, "Omzet (Rp)"] / tot_o) if tot_o > 0 else (1.0 / len(idxs))
                            biaya_r[i] += rrow["Biaya_Retur"] * prop
                    else:
                        unm_r.append({"Nama Produk (0 Penjualan)": rrow["Nama_Produk"], "Retur (Pcs)": rrow["Retur_Pcs"], "Biaya Retur (Rp)": rrow["Biaya_Retur"]})

                ringkas["Retur (Pcs)"] = qty_r
                ringkas["Biaya Retur (Rp)"] = [round(v, 0) for v in biaya_r]
                ringkas.drop(columns=[c for c in ["_pnorm", "_vnorm"] if c in ringkas.columns], inplace=True)
                if unm_r:
                    df_retur_tanpa_penjualan = pd.DataFrame(unm_r)
                    total_retur_tanpa_penjualan = df_retur_tanpa_penjualan["Biaya Retur (Rp)"].sum()
                status_pesan.append(("ok", f"Retur terbaca: Total biaya retur Rp {rtc['_biaya_ret'].sum():,.0f}."))
        except Exception as e:
            status_pesan.append(("err", f"Gagal baca Retur: {e}"))

    # --- 5. LAPORAN AFFILIATE / AMS (#4) — FIX TOTAL BUG 16K + HYBRID MATCH ---
    total_aff_lain = 0.0
    df_aff_lain = pd.DataFrame()
    aff_diag = None

    if "affiliate" in stored_files:
        try:
            f_af = stored_files["affiliate"]
            df_aff = baca_laporan_affiliate_bytes(f_af["bytes"], f_af["name"])
            aff_cols = list(df_aff.columns)

            def_aff_ord = cari_kolom(aff_cols, ["No. Pesanan", "ID Pesanan", "Order ID", "Order SN", "No Pesanan"])
            def_aff_prod = cari_kolom(aff_cols, ["Nama Produk", "Product Name", "Nama Item", "Item Name"])
            def_aff_kom = cari_kolom_komisi_affiliate(aff_cols)
            def_aff_jual = cari_kolom_penjualan_affiliate(aff_cols)
            def_aff_st = cari_kolom(aff_cols, ["Status Pesanan", "Status Pesanan Affiliate", "Order Status", "Status"])

            kol_aff_kom = col_choices.get("aff_komisi", def_aff_kom)
            if kol_aff_kom not in aff_cols:
                kol_aff_kom = def_aff_kom
            kol_aff_jual = col_choices.get("aff_jual", def_aff_jual)
            if kol_aff_jual not in aff_cols:
                kol_aff_jual = def_aff_jual

            if kol_aff_kom and (def_aff_ord or def_aff_prod):
                ac = df_aff.copy()
                # Buang baris ringkasan Total
                ac = ac[~ac[aff_cols[0]].fillna("").astype(str).map(norm_text).isin(["total", "ringkasan", "keseluruhan", "jumlah"])].copy()

                # Hanya buang yang benar-benar batal/tidak sah (Selesai & Tertunda tetap dihitung biar cocok Metrik Utama!)
                jml_sebelum_status = len(ac)
                if def_aff_st:
                    stl = ac[def_aff_st].fillna("").astype(str).str.lower()
                    ac = ac[~stl.str.contains("batal|cancel|tidak sah|invalid|gagal|failed|ditolak|rejected")].copy()
                jml_dibuang_batal = jml_sebelum_status - len(ac)

                ac["_komisi"] = parse_rupiah(ac[kol_aff_kom]).abs()
                if cfg.get("kali_seribu_aff", False):
                    ac["_komisi"] = ac["_komisi"] * 1000.0
                ac["_jual_aff"] = parse_rupiah(ac[kol_aff_jual]).abs() if kol_aff_jual else 0.0
                if cfg.get("kali_seribu_aff", False) and kol_aff_jual:
                    ac["_jual_aff"] = ac["_jual_aff"] * 1000.0

                ac = ac[ac["_komisi"] > 0].copy()

                # Jika kolom yang dipilih level pesanan ("Total Komisi Pesanan"), hindari double-count per No. Pesanan
                kol_kom_low = str(kol_aff_kom).lower()
                if def_aff_ord and ("pesanan" in kol_kom_low or "order" in kol_kom_low) and ("produk" not in kol_kom_low and "item" not in kol_kom_low):
                    ac["_ord_tmp"] = ac[def_aff_ord].map(norm_order_id)
                    cnt_ord = ac.groupby("_ord_tmp")["_ord_tmp"].transform("count")
                    # Cek apakah semua baris di order yang sama punya nominal komisi identik (tanda nilai order-level diulang)
                    std_ord = ac.groupby("_ord_tmp")["_komisi"].transform("nunique")
                    mask_repeat = (cnt_ord > 1) & (std_ord == 1)
                    ac.loc[mask_repeat, "_komisi"] = ac.loc[mask_repeat, "_komisi"] / cnt_ord[mask_repeat]

                if def_aff_ord:
                    ac["_order_aff"] = ac[def_aff_ord].map(norm_order_id)
                else:
                    ac["_order_aff"] = ""

                if def_aff_prod:
                    ac["_nama_aff"] = ac[def_aff_prod].fillna("").astype(str).str.strip()
                    ac["_pnorm_aff"] = ac["_nama_aff"].map(norm_text).map(
                        lambda x: match_nama_ke_produk(x, ringkas_pnorms_set, norm_to_canon_norm) or x
                    )
                else:
                    ac["_nama_aff"] = ""
                    ac["_pnorm_aff"] = ""

                total_komisi_file_raw = ac["_komisi"].sum()
                rata2_komisi_baris = ac["_komisi"].mean() if len(ac) > 0 else 0.0

                order_set_selesai = set(data["_order"].unique())
                order_to_idxs = {}
                for idx_d, ord_id in data["_order"].items():
                    order_to_idxs.setdefault(ord_id, []).append(idx_d)

                # TAHAP A: Cocokkan lewat No. Pesanan (presisi 100%)
                data["_biaya_aff"] = 0.0
                data["_omzet_aff"] = 0.0
                matched_by_order_rp = 0.0
                matched_by_name_rp = 0.0
                matched_by_order_cnt = 0
                matched_by_name_cnt = 0
                unmatched_aff_rows = []

                in_ord = ac[ac["_order_aff"].isin(order_set_selesai)].copy() if def_aff_ord else pd.DataFrame()
                out_ord = ac[~ac["_order_aff"].isin(order_set_selesai)].copy() if def_aff_ord else ac.copy()

                if not in_ord.empty:
                    matched_by_order_cnt = len(in_ord)
                    matched_by_order_rp = in_ord["_komisi"].sum()
                    if def_aff_prod:
                        grp_op = in_ord.groupby(["_order_aff", "_pnorm_aff"], as_index=False).agg(
                            _komisi=("_komisi", "sum"), _jual_aff=("_jual_aff", "sum")
                        )
                        for _, arow in grp_op.iterrows():
                            idxs_ord = order_to_idxs.get(arow["_order_aff"], [])
                            if not idxs_ord:
                                continue
                            idxs_prod = [i for i in idxs_ord if data.at[i, "_pnorm"] == arow["_pnorm_aff"]]
                            t_idxs = idxs_prod if idxs_prod else idxs_ord
                            tot_o = sum(data.at[i, "_omzet"] for i in t_idxs)
                            for i in t_idxs:
                                prop = (data.at[i, "_omzet"] / tot_o) if tot_o > 0 else (1.0 / len(t_idxs))
                                data.at[i, "_biaya_aff"] += arow["_komisi"] * prop
                                data.at[i, "_omzet_aff"] += data.at[i, "_omzet"]
                    else:
                        grp_o = in_ord.groupby("_order_aff")["_komisi"].sum()
                        for ord_id, kom in grp_o.items():
                            t_idxs = order_to_idxs.get(ord_id, [])
                            tot_o = sum(data.at[i, "_omzet"] for i in t_idxs)
                            for i in t_idxs:
                                prop = (data.at[i, "_omzet"] / tot_o) if tot_o > 0 else (1.0 / len(t_idxs))
                                data.at[i, "_biaya_aff"] += kom * prop
                                data.at[i, "_omzet_aff"] += data.at[i, "_omzet"]

                # Rekap dari Tahap A ke ringkas
                aff_b_map = data.groupby(group_cols)["_biaya_aff"].sum().to_dict()
                aff_o_map = data.groupby(group_cols)["_omzet_aff"].sum().to_dict()

                biaya_aff_row = []
                omzet_aff_row = []
                for i in range(len(ringkas)):
                    kg = (ringkas.loc[i, "Nama Produk"], ringkas.loc[i, "Variasi"]) if pakai_variasi else ringkas.loc[i, "Nama Produk"]
                    biaya_aff_row.append(float(aff_b_map.get(kg, 0.0)))
                    omzet_aff_row.append(float(aff_o_map.get(kg, 0.0)))

                # TAHAP B (FIX BUG 16K!): Baris yang No. Pesanan-nya belum masuk File #1 tetap dicocokkan via Nama Produk!
                if not out_ord.empty:
                    ringkas["_pnorm"] = ringkas["Nama Produk"].map(norm_text)
                    omz_per_prod = ringkas.groupby("_pnorm")["Omzet (Rp)"].transform("sum")

                    if def_aff_prod and cfg.get("aff_fallback_nama", True):
                        out_grp = out_ord.groupby("_pnorm_aff", as_index=False).agg(
                            Nama=("_nama_aff", "first"),
                            Kom=("_komisi", "sum"),
                            Jual=("_jual_aff", "sum"),
                            Cnt=("_komisi", "count"),
                        )
                        prod_extra_b = {}
                        prod_extra_o = {}
                        for _, urow in out_grp.iterrows():
                            tp = urow["_pnorm_aff"]
                            if tp in ringkas_pnorms_set:
                                prod_extra_b[tp] = prod_extra_b.get(tp, 0.0) + urow["Kom"]
                                prod_extra_o[tp] = prod_extra_o.get(tp, 0.0) + urow["Jual"]
                                matched_by_name_rp += urow["Kom"]
                                matched_by_name_cnt += int(urow["Cnt"])
                            else:
                                unmatched_aff_rows.append(
                                    {"Produk / Pesanan (0 Penjualan di File #1)": urow["Nama"], "Biaya Affiliate (Rp)": urow["Kom"]}
                                )

                        for i in range(len(ringkas)):
                            pn = ringkas.loc[i, "_pnorm"]
                            ex_b = prod_extra_b.get(pn, 0.0)
                            ex_o = prod_extra_o.get(pn, 0.0)
                            ot = omz_per_prod.iloc[i]
                            orw = ringkas.loc[i, "Omzet (Rp)"]
                            if ex_b > 0 and ot > 0:
                                prop = orw / ot
                                biaya_aff_row[i] += ex_b * prop
                                omzet_aff_row[i] += ex_o * prop
                    else:
                        for _, urow in out_ord.iterrows():
                            lbl = f"{urow['_order_aff']} — {urow['_nama_aff']}" if def_aff_prod else urow["_order_aff"]
                            unmatched_aff_rows.append({"Produk / Pesanan (Di Luar File #1)": lbl, "Biaya Affiliate (Rp)": urow["_komisi"]})

                    ringkas.drop(columns=["_pnorm"], inplace=True)

                # Batasi Omzet Affiliate tidak melebihi Omzet Total jika overlap beda periode, tapi tetap simpan nominalnya
                persen_aff_auto = []
                for i in range(len(ringkas)):
                    orw = ringkas.loc[i, "Omzet (Rp)"]
                    ba = biaya_aff_row[i]
                    persen_aff_auto.append(round((ba / orw) * 100.0, 2) if (orw > 0 and ba > 0) else 0.0)

                ringkas["Affiliate (%)"] = persen_aff_auto
                ringkas["Omzet Affiliate (Rp)"] = [round(v, 0) for v in omzet_aff_row]

                if unmatched_aff_rows:
                    df_aff_lain = pd.DataFrame(unmatched_aff_rows)
                    total_aff_lain = df_aff_lain["Biaya Affiliate (Rp)"].sum()

                aff_diag = {
                    "cols": aff_cols,
                    "kol_komisi": kol_aff_kom,
                    "kol_jual": kol_aff_jual,
                    "total_raw": total_komisi_file_raw,
                    "baris_valid": len(ac),
                    "baris_batal": jml_dibuang_batal,
                    "match_order_cnt": matched_by_order_cnt,
                    "match_order_rp": matched_by_order_rp,
                    "match_name_cnt": matched_by_name_cnt,
                    "match_name_rp": matched_by_name_rp,
                    "unmatched_rp": total_aff_lain,
                    "rata2_komisi": rata2_komisi_baris,
                    "curiga_kecil": (0 < rata2_komisi_baris < 50 and not cfg.get("kali_seribu_aff", False)),
                }
                status_pesan.append(
                    ("ok", f"Affiliate terbaca ({kol_aff_kom}): Total di file Rp {total_komisi_file_raw:,.0f} (Cocok via Order Rp {matched_by_order_rp:,.0f} + via Nama Produk Rp {matched_by_name_rp:,.0f}).")
                )
            else:
                aff_diag = {"cols": aff_cols, "error": "Kolom Komisi atau No. Pesanan/Nama Produk tidak ketemu."}
                status_pesan.append(("err", f"Kolom Komisi Affiliate tidak ditemukan. Kolom terbaca: {aff_cols}"))
        except Exception as e:
            status_pesan.append(("err", f"Gagal baca Affiliate: {e}"))

    # --- 6. TERAPKAN EDIT MANUAL USER (DARI HALAMAN PRODUK & HPP GLOBAL) ---
    if manual_overrides:
        for i in range(len(ringkas)):
            k = (ringkas.loc[i, "Nama Produk"], ringkas.loc[i, "Variasi"]) if pakai_variasi else ringkas.loc[i, "Nama Produk"]
            if k in manual_overrides:
                ov = manual_overrides[k]
                for col_ov in ["HPP / Pcs (Rp)", "Iklan (%)", "Affiliate (%)", "Retur (Pcs)", "Biaya Retur (Rp)"]:
                    if col_ov in ov:
                        ringkas.at[i, col_ov] = ov[col_ov]

    # --- 7. HITUNG PROFIT BERSIH & ANALISA CHANNEL (AFFILIATE VS IKLAN) ---
    hasil = ringkas.copy()
    hasil["Total HPP (Rp)"] = hasil["Terjual"] * hasil["HPP / Pcs (Rp)"]
    hasil["Biaya Iklan (Rp)"] = hasil["Omzet (Rp)"] * (hasil["Iklan (%)"] / 100.0)
    hasil["Biaya Affiliate (Rp)"] = hasil["Omzet (Rp)"] * (hasil["Affiliate (%)"] / 100.0)
    hasil["Biaya Admin (Rp)"] = hasil["Omzet (Rp)"] * (cfg["persen_admin"] / 100.0)
    hasil["Biaya GOX (Rp)"] = hasil["Omzet (Rp)"] * (cfg["persen_gox"] / 100.0)
    hasil["Pajak Shopee (Rp)"] = hasil["Omzet (Rp)"] * (cfg["persen_pajak"] / 100.0)
    hasil["Total Potongan Shopee (Rp)"] = (
        hasil["Biaya Admin (Rp)"] + hasil["Biaya GOX (Rp)"] + hasil["Biaya Proses (Rp)"] + hasil["Pajak Shopee (Rp)"]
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
        lambda r: (r["Profit Bersih (Rp)"] / r["Omzet (Rp)"] * 100.0) if r["Omzet (Rp)"] > 0 else 0.0, axis=1
    )

    # Porsi Laku Affiliate (%) dan Laku Iklan (%) per produk
    hasil["Laku Affiliate (%)"] = hasil.apply(
        lambda r: min(100.0, (r["Omzet Affiliate (Rp)"] / r["Omzet (Rp)"] * 100.0)) if r["Omzet (Rp)"] > 0 else 0.0, axis=1
    )
    hasil["Laku Iklan (%)"] = hasil.apply(
        lambda r: min(100.0, (r["Omzet Iklan (Rp)"] / r["Omzet (Rp)"] * 100.0)) if r["Omzet (Rp)"] > 0 else 0.0, axis=1
    )

    def label_channel(r):
        has_aff = r["Biaya Affiliate (Rp)"] > 0 or r["Omzet Affiliate (Rp)"] > 0
        has_ads = r["Biaya Iklan (Rp)"] > 0 or r["Omzet Iklan (Rp)"] > 0
        p_aff = r["Laku Affiliate (%)"]
        p_ads = r["Laku Iklan (%)"]
        if not has_aff and not has_ads:
            return "Organik"
        if has_aff and not has_ads:
            return "Kuat di Affiliate"
        if has_ads and not has_aff:
            return "Kuat di Iklan"
        # Keduanya ada
        if p_aff > 0 or p_ads > 0:
            if p_aff >= 20 and p_ads >= 20:
                return "Iklan + Affiliate"
            if p_aff > p_ads * 1.25:
                return "Kuat di Affiliate"
            if p_ads > p_aff * 1.25:
                return "Kuat di Iklan"
            return "Iklan + Affiliate"
        return "Iklan + Affiliate"

    hasil["Channel Dominan"] = hasil.apply(label_channel, axis=1)

    # KPI Global
    total_pesanan = data["_order"].nunique()
    total_omzet = hasil["Omzet (Rp)"].sum()
    total_hpp = hasil["Total HPP (Rp)"].sum()
    iklan_tambahan = total_iklan_boncos if cfg["masukkan_iklan_boncos"] else 0.0
    retur_tambahan = total_retur_tanpa_penjualan if cfg["masukkan_retur_tanpa_penjualan"] else 0.0
    aff_tambahan = total_aff_lain if cfg["masukkan_aff_lain"] else 0.0
    retur_pcs_tambahan = (
        df_retur_tanpa_penjualan["Retur (Pcs)"].sum()
        if (cfg["masukkan_retur_tanpa_penjualan"] and not df_retur_tanpa_penjualan.empty) else 0.0
    )

    total_iklan_kotor = hasil["Biaya Iklan (Rp)"].sum() + iklan_tambahan
    total_proteksi_roas = hasil["Proteksi ROAS (Rp)"].sum() + total_roas_tambahan
    total_iklan_bersih = total_iklan_kotor - total_proteksi_roas
    total_affiliate = hasil["Biaya Affiliate (Rp)"].sum() + aff_tambahan
    total_retur = hasil["Biaya Retur (Rp)"].sum() + retur_tambahan
    total_retur_pcs = hasil["Retur (Pcs)"].sum() + retur_pcs_tambahan
    total_pot_shopee = hasil["Total Potongan Shopee (Rp)"].sum()
    total_profit = (
        hasil["Profit Bersih (Rp)"].sum() - iklan_tambahan - retur_tambahan - aff_tambahan + total_roas_tambahan
    )
    total_margin = (total_profit / total_omzet * 100.0) if total_omzet > 0 else 0.0

    return {
        "error": None,
        "pakai_variasi": pakai_variasi,
        "kali_seribu": kali_seribu,
        "ringkas": ringkas,
        "hasil": hasil,
        "merge_logs": merge_logs,
        "status_pesan": status_pesan,
        "aff_diag": aff_diag,
        "df_iklan_boncos": df_iklan_boncos,
        "total_iklan_boncos": total_iklan_boncos,
        "df_retur_tanpa_penjualan": df_retur_tanpa_penjualan,
        "total_retur_tanpa_penjualan": total_retur_tanpa_penjualan,
        "df_aff_lain": df_aff_lain,
        "total_aff_lain": total_aff_lain,
        "df_roas_detail": df_roas_detail,
        "kpi": {
            "total_pesanan": total_pesanan,
            "total_pcs": hasil["Terjual"].sum(),
            "total_omzet": total_omzet,
            "total_hpp": total_hpp,
            "total_iklan_kotor": total_iklan_kotor,
            "total_proteksi_roas": total_proteksi_roas,
            "total_iklan_bersih": total_iklan_bersih,
            "total_affiliate": total_affiliate,
            "total_retur": total_retur,
            "total_retur_pcs": total_retur_pcs,
            "total_pot_shopee": total_pot_shopee,
            "total_profit": total_profit,
            "total_margin": total_margin,
        },
    }


# =========================================================
# SIDEBAR NAVIGASI GAYA FINKAMI
# =========================================================
with st.sidebar:
    st.markdown(
        """
        <div class="fk-brand">
            <div class="fk-logo-bars">
                <div class="fk-bar-1"></div>
                <div class="fk-bar-2"></div>
                <div class="fk-bar-3"></div>
            </div>
            <div>
                <div class="fk-brand-name">FinShopee</div>
                <div class="fk-brand-sub">PRO • ANALITIK & PROFIT</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<div class="fk-nav-group">TRANSAKSI</div>', unsafe_allow_html=True)

    nav_items_top = [
        ("Dashboard", "📊  Dashboard & Upload"),
        ("Produk", "📦  Produk & HPP Global"),
        ("Marketing", "📣  Marketing Dashboard  [BETA]"),
        ("Kalkulator", "🧮  Hitung Harga Produk  [UPDATED]"),
    ]
    for key_nav, label_nav in nav_items_top:
        btn_type = "primary" if st.session_state["active_menu"] == key_nav else "secondary"
        if st.button(label_nav, key=f"nav_{key_nav}", type=btn_type, use_container_width=True):
            st.session_state["active_menu"] = key_nav
            st.rerun()

    st.markdown('<div class="fk-nav-group">LAPORAN</div>', unsafe_allow_html=True)

    nav_items_bot = [
        ("Laporan", "📄  Laporan Keuangan"),
        ("Pengaturan", "⚙️  Pengaturan Biaya"),
    ]
    for key_nav, label_nav in nav_items_bot:
        btn_type = "primary" if st.session_state["active_menu"] == key_nav else "secondary"
        if st.button(label_nav, key=f"nav_{key_nav}", type=btn_type, use_container_width=True):
            st.session_state["active_menu"] = key_nav
            st.rerun()

    # Ringkasan status file di sidebar
    st.markdown('<div class="fk-nav-group">STATUS DATA</div>', unsafe_allow_html=True)
    sf = st.session_state["stored_files"]
    jml_file = len([k for k in ["pesanan", "iklan", "retur", "affiliate", "roas", "hpp"] if k in sf])
    st.caption(f"File aktif: **{jml_file} / 6 file**")
    if jml_file > 0:
        if st.button("🗑️  Reset Semua File", key="btn_reset_all", use_container_width=True):
            st.session_state["stored_files"] = {}
            st.session_state["manual_overrides"] = {}
            st.rerun()

    st.markdown(
        """
        <div class="fk-profile-box">
            <div class="fk-avatar">DJ</div>
            <div>
                <div style="font-weight:700; font-size:0.86rem; line-height:1.1;">DJIBRIL</div>
                <div style="font-size:0.72rem; color:rgba(255,255,255,0.78);">Shopee Pro • Gratis Selamanya</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# =========================================================
# PROSES DATA AKTIF (TERSEDIA DI SEMUA HALAMAN)
# =========================================================
cfg = st.session_state["cfg"]
res_data = proses_semua_laporan(
    st.session_state["stored_files"],
    cfg,
    st.session_state["manual_overrides"],
    st.session_state["col_choices"],
)


def render_topbar(judul, subjudul):
    sf = st.session_state["stored_files"]
    pills = []
    for k, lbl in [
        ("pesanan", "Pesanan"),
        ("iklan", "Iklan"),
        ("affiliate", "Affiliate"),
        ("retur", "Retur"),
        ("roas", "Proteksi ROAS"),
        ("hpp", "Master HPP"),
    ]:
        cls = "fk-pill fk-pill-ok" if k in sf else "fk-pill"
        icon = "✓ " if k in sf else ""
        pills.append(f'<span class="{cls}">{icon}{lbl}</span>')
    st.markdown(
        f"""
        <div class="fk-topbar">
            <div>
                <h1>{judul}</h1>
                <p>{subjudul}</p>
            </div>
            <div class="fk-pill-row">{''.join(pills)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# =========================================================
# HALAMAN 1: DASHBOARD & UPLOAD
# =========================================================
if st.session_state["active_menu"] == "Dashboard":
    render_topbar(
        "Dashboard Keuangan Shopee",
        "Upload file laporan sekali di sini — data otomatis sinkron ke Produk, Marketing Dashboard, dan Laporan Keuangan.",
    )

    buka_upload = "pesanan" not in st.session_state["stored_files"]
    with st.expander("Upload File Laporan Shopee (Pesanan, Iklan, Retur, Affiliate, Proteksi ROAS & Master HPP)", expanded=buka_upload):
        u1, u2, u3 = st.columns(3)
        with u1:
            up_ord = st.file_uploader("1. Laporan Pesanan Selesai (Wajib)", type=["xlsx", "csv"], key="up_ord")
            if up_ord is not None:
                st.session_state["stored_files"]["pesanan"] = {"name": up_ord.name, "bytes": up_ord.getvalue()}
            up_ret = st.file_uploader("3. Laporan Retur (Opsional)", type=["xlsx", "csv"], key="up_ret")
            if up_ret is not None:
                st.session_state["stored_files"]["retur"] = {"name": up_ret.name, "bytes": up_ret.getvalue()}
        with u2:
            up_ads = st.file_uploader("2. Laporan Iklan Shopee (Opsional)", type=["csv", "xlsx"], key="up_ads")
            if up_ads is not None:
                st.session_state["stored_files"]["iklan"] = {"name": up_ads.name, "bytes": up_ads.getvalue()}
            up_aff = st.file_uploader("4. Laporan Affiliate / AMS (Opsional)", type=["xlsx", "csv"], key="up_aff")
            if up_aff is not None:
                st.session_state["stored_files"]["affiliate"] = {"name": up_aff.name, "bytes": up_aff.getvalue()}
        with u3:
            up_roas = st.file_uploader("5. File Proteksi ROAS (Opsional)", type=["xlsx", "csv"], key="up_roas")
            if up_roas is not None:
                st.session_state["stored_files"]["roas"] = {"name": up_roas.name, "bytes": up_roas.getvalue()}
            up_hpp = st.file_uploader("6. Master HPP (.xlsx / .csv)", type=["xlsx", "csv"], key="up_hpp")
            if up_hpp is not None:
                st.session_state["stored_files"]["hpp"] = {"name": up_hpp.name, "bytes": up_hpp.getvalue()}

        # Re-proses langsung jika ada file baru yang barusan masuk
        res_data = proses_semua_laporan(
            st.session_state["stored_files"],
            cfg,
            st.session_state["manual_overrides"],
            st.session_state["col_choices"],
        )

    if res_data is None:
        st.info("Upload **Laporan Pesanan Selesai (#1)** di atas untuk melihat Dashboard Profit, atau langsung klik **Hitung Harga Produk** di sidebar merah untuk pakai kalkulator harga jual.")
    elif res_data.get("error"):
        st.error(res_data["error"])
    else:
        kpi = res_data["kpi"]
        hasil = res_data["hasil"]
        tot_omz = kpi["total_omzet"] if kpi["total_omzet"] > 0 else 1.0

        for tipe, msg in res_data["status_pesan"]:
            if tipe == "err":
                st.error(msg)

        if res_data["aff_diag"] and res_data["aff_diag"].get("curiga_kecil"):
            st.warning(
                f"Rata-rata komisi Affiliate terbaca sangat kecil (Rp {res_data['aff_diag']['rata2_komisi']:,.1f}/baris). "
                "Buka menu **Marketing Dashboard** di sidebar untuk cek kolom komisi atau aktifkan koreksi `x1.000`."
            )

        st.markdown(
            f'<div class="fk-section">Ringkasan Keuangan ({kpi["total_pesanan"]:,} Pesanan Selesai • {kpi["total_pcs"]:,.0f} Pcs)</div>',
            unsafe_allow_html=True,
        )

        # Baris 1 KPI (4 kartu)
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            st.markdown(
                f"""
                <div class="kpi-card kpi-accent-red">
                    <div class="kpi-label">Total Omzet (Selesai)</div>
                    <div class="kpi-value">Rp {kpi['total_omzet']:,.0f}</div>
                    <div class="kpi-sub">{kpi['total_pesanan']:,} pesanan • {kpi['total_pcs']:,.0f} pcs terjual</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with c2:
            st.markdown(
                f"""
                <div class="kpi-card kpi-accent-slate">
                    <div class="kpi-label">Total HPP (Modal Produk)</div>
                    <div class="kpi-value">Rp {kpi['total_hpp']:,.0f}</div>
                    <div class="kpi-sub">{kpi['total_hpp']/tot_omz*100:.1f}% dari omzet</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with c3:
            sub_ikl = (
                f"{kpi['total_iklan_bersih']/tot_omz*100:.1f}% omzet • Kotor Rp {kpi['total_iklan_kotor']:,.0f} - ROAS Rp {kpi['total_proteksi_roas']:,.0f}"
                if kpi["total_proteksi_roas"] > 0
                else f"{kpi['total_iklan_bersih']/tot_omz*100:.1f}% dari omzet"
            )
            st.markdown(
                f"""
                <div class="kpi-card kpi-accent-blue">
                    <div class="kpi-label">Biaya Iklan {'(Bersih)' if kpi['total_proteksi_roas'] > 0 else ''}</div>
                    <div class="kpi-value">Rp {kpi['total_iklan_bersih']:,.0f}</div>
                    <div class="kpi-sub">{sub_ikl}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with c4:
            jml_aff_p = int((hasil["Biaya Affiliate (Rp)"] > 0).sum())
            st.markdown(
                f"""
                <div class="kpi-card kpi-accent-purple">
                    <div class="kpi-label">Total Biaya Affiliate</div>
                    <div class="kpi-value">Rp {kpi['total_affiliate']:,.0f}</div>
                    <div class="kpi-sub">{kpi['total_affiliate']/tot_omz*100:.2f}% omzet • {jml_aff_p:,} baris kena affiliate</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        # Baris 2 KPI (3 kartu)
        r2c1, r2c2, r2c3 = st.columns(3)
        with r2c1:
            st.markdown(
                f"""
                <div class="kpi-card kpi-accent-amber">
                    <div class="kpi-label">Total Biaya Retur</div>
                    <div class="kpi-value">Rp {kpi['total_retur']:,.0f}</div>
                    <div class="kpi-sub">{kpi['total_retur_pcs']:,.0f} pcs retur • {kpi['total_retur']/tot_omz*100:.1f}% dari omzet</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with r2c2:
            st.markdown(
                f"""
                <div class="kpi-card kpi-accent-slate">
                    <div class="kpi-label">Potongan Shopee (Admin+GOX+Proses+Pajak)</div>
                    <div class="kpi-value">Rp {kpi['total_pot_shopee']:,.0f}</div>
                    <div class="kpi-sub">{kpi['total_pot_shopee']/tot_omz*100:.1f}% dari omzet</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with r2c3:
            p_cls = "kpi-profit" if kpi["total_profit"] >= 0 else "kpi-loss"
            b_cls = "badge-green" if kpi["total_profit"] >= 0 else "badge-red"
            lbl_st = "UNTUNG" if kpi["total_profit"] >= 0 else "RUGI / MINUS"
            st.markdown(
                f"""
                <div class="kpi-card {p_cls}">
                    <div class="kpi-label">Profit Bersih ({lbl_st})</div>
                    <div class="kpi-value">Rp {kpi['total_profit']:,.0f}</div>
                    <span class="kpi-badge {b_cls}">Margin {kpi['total_margin']:.1f}%</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

        # Grafik Komposisi & Top Produk
        g1, g2 = st.columns([1.05, 1.15])
        with g1:
            st.markdown('<div class="fk-section">Struktur Keuangan (Rp)</div>', unsafe_allow_html=True)
            df_chart_biaya = pd.DataFrame(
                {
                    "Nominal (Rp)": [
                        kpi["total_hpp"],
                        kpi["total_pot_shopee"],
                        max(0.0, kpi["total_iklan_bersih"]),
                        kpi["total_affiliate"],
                        kpi["total_retur"],
                        max(0.0, kpi["total_profit"]),
                    ]
                },
                index=["1. HPP", "2. Pot. Shopee", "3. Iklan", "4. Affiliate", "5. Retur", "6. Profit"],
            )
            st.bar_chart(df_chart_biaya, color="#DC2626", height=270)

        with g2:
            st.markdown('<div class="fk-section">Top 8 Produk Berdasarkan Omzet</div>', unsafe_allow_html=True)
            top8 = hasil.head(8).copy()
            kol_t8 = (["Nama Produk", "Variasi"] if res_data["pakai_variasi"] else ["Nama Produk"]) + [
                "Omzet (Rp)", "Iklan (%)", "Affiliate (%)", "Profit Bersih (Rp)", "Channel Dominan"
            ]
            st.dataframe(
                top8[kol_t8]
                .style.format({"Omzet (Rp)": "Rp {:,.0f}", "Iklan (%)": "{:.1f}%", "Affiliate (%)": "{:.2f}%", "Profit Bersih (Rp)": "Rp {:,.0f}"})
                .apply(warna_profit, subset=["Profit Bersih (Rp)"])
                .apply(warna_channel, subset=["Channel Dominan"]),
                use_container_width=True,
                hide_index=True,
            )


# =========================================================
# HALAMAN 2: PRODUK & HPP GLOBAL
# =========================================================
elif st.session_state["active_menu"] == "Produk":
    render_topbar(
        "Produk & HPP Global",
        "Isi atau edit HPP, Iklan (%), Affiliate (%), dan Retur — otomatis tersimpan ke seluruh Dashboard & Laporan.",
    )
    if res_data is None:
        st.info("Upload dulu **Laporan Pesanan Selesai** di menu **Dashboard & Upload**.")
    elif res_data.get("error"):
        st.error(res_data["error"])
    else:
        pakai_variasi = res_data["pakai_variasi"]
        ringkas = res_data["ringkas"]

        if res_data["merge_logs"]:
            with st.expander(f"Auto-Gabung Produk: {len(res_data['merge_logs'])} judul terpecah otomatis disatukan"):
                st.dataframe(pd.DataFrame(res_data["merge_logs"]), use_container_width=True, hide_index=True)

        kolom_edit = (
            ["Nama Produk", "Variasi", "Terjual", "Omzet (Rp)", "HPP / Pcs (Rp)", "Iklan (%)", "Affiliate (%)", "Retur (Pcs)", "Biaya Retur (Rp)"]
            if pakai_variasi
            else ["Nama Produk", "Terjual", "Omzet (Rp)", "HPP / Pcs (Rp)", "Iklan (%)", "Affiliate (%)", "Retur (Pcs)", "Biaya Retur (Rp)"]
        )
        kolom_kunci = ["Nama Produk", "Variasi", "Terjual", "Omzet (Rp)"] if pakai_variasi else ["Nama Produk", "Terjual", "Omzet (Rp)"]

        edited = st.data_editor(
            ringkas[kolom_edit],
            key="editor_produk_global",
            disabled=kolom_kunci,
            column_config={
                "Terjual": st.column_config.NumberColumn(format="%d"),
                "Omzet (Rp)": st.column_config.NumberColumn(format="Rp %d"),
                "HPP / Pcs (Rp)": st.column_config.NumberColumn(min_value=0, step=500, format="Rp %d"),
                "Iklan (%)": st.column_config.NumberColumn(min_value=0.0, max_value=10000.0, step=0.5, format="%.2f%%"),
                "Affiliate (%)": st.column_config.NumberColumn(min_value=0.0, max_value=100.0, step=0.5, format="%.2f%%"),
                "Retur (Pcs)": st.column_config.NumberColumn(min_value=0, step=1, format="%d"),
                "Biaya Retur (Rp)": st.column_config.NumberColumn(min_value=0, step=1000, format="Rp %d"),
            },
            use_container_width=True,
            hide_index=True,
        )

        bc1, bc2 = st.columns([1.0, 1.5])
        with bc1:
            if st.button("Simpan Perubahan HPP & Biaya ke Dashboard", key="btn_save_ov"):
                ov_dict = {}
                for _, r in edited.iterrows():
                    k = (r["Nama Produk"], r["Variasi"]) if pakai_variasi else r["Nama Produk"]
                    ov_dict[k] = {
                        "HPP / Pcs (Rp)": float(r["HPP / Pcs (Rp)"]),
                        "Iklan (%)": float(r["Iklan (%)"]),
                        "Affiliate (%)": float(r["Affiliate (%)"]),
                        "Retur (Pcs)": float(r["Retur (Pcs)"]),
                        "Biaya Retur (Rp)": float(r["Biaya Retur (Rp)"]),
                    }
                st.session_state["manual_overrides"] = ov_dict
                st.success("Perubahan disimpan! Profit di Dashboard & Laporan Keuangan sudah ikut terupdate.")
                st.rerun()

        with bc2:
            kol_m = (
                ["Nama Produk", "Variasi", "HPP / Pcs (Rp)", "Iklan (%)", "Affiliate (%)"]
                if pakai_variasi
                else ["Nama Produk", "HPP / Pcs (Rp)", "Iklan (%)", "Affiliate (%)"]
            )
            buf_hpp = io.BytesIO()
            with pd.ExcelWriter(buf_hpp, engine="openpyxl") as writer:
                edited[kol_m].to_excel(writer, index=False, sheet_name="Master_HPP")
            st.download_button(
                "Download Master HPP (.xlsx)",
                data=buf_hpp.getvalue(),
                file_name="master_hpp_shopee.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )


# =========================================================
# HALAMAN 3: MARKETING DASHBOARD (TEST AFFILIATE VS IKLAN + DIAGNOSTIK AFFILIATE)
# =========================================================
elif st.session_state["active_menu"] == "Marketing":
    render_topbar(
        "Marketing Dashboard — Affiliate vs Iklan",
        "Cek tiap produk lebih laku di Affiliate atau Iklan, berapa % kontribusinya, plus diagnostik akurasi file Affiliate.",
    )
    if res_data is None:
        st.info("Upload dulu **Laporan Pesanan Selesai**, **Laporan Iklan**, dan **Laporan Affiliate** di menu **Dashboard & Upload**.")
    elif res_data.get("error"):
        st.error(res_data["error"])
    else:
        hasil = res_data["hasil"]
        kpi = res_data["kpi"]
        tot_omz = kpi["total_omzet"] if kpi["total_omzet"] > 0 else 1.0

        # KPI Marketing
        tot_omz_aff = hasil["Omzet Affiliate (Rp)"].sum()
        tot_omz_ads = hasil["Omzet Iklan (Rp)"].sum()
        jml_kuat_aff = int((hasil["Channel Dominan"] == "Kuat di Affiliate").sum())
        jml_kuat_ads = int((hasil["Channel Dominan"] == "Kuat di Iklan").sum())
        jml_gabung = int((hasil["Channel Dominan"] == "Iklan + Affiliate").sum())
        jml_org = int((hasil["Channel Dominan"] == "Organik").sum())

        m1, m2, m3, m4 = st.columns(4)
        with m1:
            st.markdown(
                f"""
                <div class="kpi-card kpi-accent-purple">
                    <div class="kpi-label">Total Biaya Affiliate</div>
                    <div class="kpi-value">Rp {kpi['total_affiliate']:,.0f}</div>
                    <div class="kpi-sub">{kpi['total_affiliate']/tot_omz*100:.2f}% dari omzet • Omzet Aff: Rp {tot_omz_aff:,.0f}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with m2:
            st.markdown(
                f"""
                <div class="kpi-card kpi-accent-blue">
                    <div class="kpi-label">Total Biaya Iklan Bersih</div>
                    <div class="kpi-value">Rp {kpi['total_iklan_bersih']:,.0f}</div>
                    <div class="kpi-sub">{kpi['total_iklan_bersih']/tot_omz*100:.1f}% omzet • Proteksi ROAS: -Rp {kpi['total_proteksi_roas']:,.0f}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with m3:
            st.markdown(
                f"""
                <div class="kpi-card kpi-accent-red">
                    <div class="kpi-label">Produk Dominan Affiliate / Iklan</div>
                    <div class="kpi-value">{jml_kuat_aff} Aff / {jml_kuat_ads} Iklan</div>
                    <div class="kpi-sub">Gabungan: <b>{jml_gabung}</b> • Organik: <b>{jml_org}</b></div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with m4:
            roas_aff = (tot_omz_aff / kpi["total_affiliate"]) if kpi["total_affiliate"] > 0 else 0.0
            roas_ads = (tot_omz_ads / kpi["total_iklan_bersih"]) if kpi["total_iklan_bersih"] > 0 else 0.0
            st.markdown(
                f"""
                <div class="kpi-card kpi-accent-amber">
                    <div class="kpi-label">Efektivitas ROI (Affiliate vs Iklan)</div>
                    <div class="kpi-value">{roas_aff:.1f}x vs {roas_ads:.1f}x</div>
                    <div class="kpi-sub">ROI Affiliate <b>{roas_aff:.1f}x</b> • ROAS Iklan <b>{roas_ads:.1f}x</b></div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        # --- PANEL DIAGNOSTIK FILE AFFILIATE (BIAR BISA CEK LANGSUNG KALAU ANGKA KURANG PAS) ---
        aff_diag = res_data["aff_diag"]
        if aff_diag:
            st.markdown('<div class="fk-section">Diagnostik File Affiliate (Cek Akurasi Pembacaan File #4)</div>', unsafe_allow_html=True)
            if "error" in aff_diag:
                st.error(aff_diag["error"])
                st.write("Kolom yang ada di file:", aff_diag.get("cols", []))
            else:
                st.success(
                    f"Kolom komisi aktif: **`{aff_diag['kol_komisi']}`** • "
                    f"Total di file: **Rp {aff_diag['total_raw']:,.0f}** ({aff_diag['baris_valid']:,} baris valid, {aff_diag['baris_batal']:,} batal dibuang) • "
                    f"Cocok via No. Pesanan: **Rp {aff_diag['match_order_rp']:,.0f}** ({aff_diag['match_order_cnt']:,} baris) + "
                    f"Cocok via Nama Produk: **Rp {aff_diag['match_name_rp']:,.0f}** ({aff_diag['match_name_cnt']:,} baris) + "
                    f"Produk 0 Jual: **Rp {aff_diag['unmatched_rp']:,.0f}**."
                )
                with st.expander("Ganti Kolom Komisi / Penjualan Affiliate (Jika Shopee Pakai Nama Kolom Berbeda)"):
                    dc1, dc2, dc3 = st.columns([1.2, 1.2, 1.0])
                    aff_cols = aff_diag["cols"]
                    sel_k = dc1.selectbox(
                        "Kolom Nominal Komisi Affiliate (Rp):",
                        aff_cols,
                        index=aff_cols.index(aff_diag["kol_komisi"]) if aff_diag["kol_komisi"] in aff_cols else 0,
                    )
                    opsi_j = ["(Otomatis dari Omzet Pesanan Selesai)"] + aff_cols
                    idx_j = opsi_j.index(aff_diag["kol_jual"]) if aff_diag["kol_jual"] in opsi_j else 0
                    sel_j = dc2.selectbox("Kolom Nilai Pembelian / Penjualan Affiliate:", opsi_j, index=idx_j)
                    chk_k1000 = dc3.checkbox(
                        "Koreksi Affiliate x1.000 (jika Excel potong 000)",
                        value=bool(cfg.get("kali_seribu_aff", False)),
                    )
                    if st.button("Terapkan Pengaturan File Affiliate", key="btn_apply_aff_cols"):
                        st.session_state["col_choices"]["aff_komisi"] = sel_k
                        st.session_state["col_choices"]["aff_jual"] = None if sel_j.startswith("(Otomatis") else sel_j
                        st.session_state["cfg"]["kali_seribu_aff"] = chk_k1000
                        st.rerun()

        # --- TABEL PERBANDINGAN PER PRODUK: AFFILIATE VS IKLAN ---
        st.markdown('<div class="fk-section">Tes Performa Channel per Produk: Laku di Affiliate atau Iklan?</div>', unsafe_allow_html=True)
        filter_ch = st.radio(
            "Filter Channel Produk:",
            ["Semua Produk", "Kuat di Affiliate", "Kuat di Iklan", "Iklan + Affiliate", "Organik"],
            horizontal=True,
        )

        df_mkt = hasil.copy()
        if filter_ch != "Semua Produk":
            df_mkt = df_mkt[df_mkt["Channel Dominan"] == filter_ch].copy()

        kol_mkt = (["Nama Produk", "Variasi"] if res_data["pakai_variasi"] else ["Nama Produk"]) + [
            "Terjual",
            "Omzet (Rp)",
            "Omzet Affiliate (Rp)",
            "Laku Affiliate (%)",
            "Affiliate (%)",
            "Biaya Affiliate (Rp)",
            "Omzet Iklan (Rp)",
            "Laku Iklan (%)",
            "Iklan (%)",
            "Biaya Iklan (Rp)",
            "Profit Bersih (Rp)",
            "Channel Dominan",
        ]
        st.dataframe(
            df_mkt[kol_mkt]
            .style.format(
                {
                    "Terjual": "{:,.0f}",
                    "Omzet (Rp)": "Rp {:,.0f}",
                    "Omzet Affiliate (Rp)": "Rp {:,.0f}",
                    "Laku Affiliate (%)": "{:.1f}%",
                    "Affiliate (%)": "{:.2f}%",
                    "Biaya Affiliate (Rp)": "Rp {:,.0f}",
                    "Omzet Iklan (Rp)": "Rp {:,.0f}",
                    "Laku Iklan (%)": "{:.1f}%",
                    "Iklan (%)": "{:.2f}%",
                    "Biaya Iklan (Rp)": "Rp {:,.0f}",
                    "Profit Bersih (Rp)": "Rp {:,.0f}",
                }
            )
            .apply(warna_profit, subset=["Profit Bersih (Rp)"])
            .apply(warna_channel, subset=["Channel Dominan"]),
            use_container_width=True,
            hide_index=True,
        )
        st.caption(
            "**Cara baca cepat:** **`Laku Affiliate (%)`** = persentase omzet produk yang datang dari Affiliate; "
            "**`Affiliate (%)`** = persentase biaya komisi affiliate dari total omzet produk. Bandingkan dengan **`Laku Iklan (%)`** dan **`Iklan (%)`** untuk tahu produk ini lebih cocok digas di Affiliate atau Iklan."
        )

        # Expander detail Proteksi ROAS & Iklan 0 Jual
        if not res_data["df_roas_detail"].empty:
            with st.expander(f"Detail File Proteksi ROAS ({len(res_data['df_roas_detail'])} baris — Rp {kpi['total_proteksi_roas']:,.0f})"):
                st.dataframe(
                    res_data["df_roas_detail"].style.format({"Kompensasi Proteksi ROAS (Rp)": "Rp {:,.0f}"}),
                    use_container_width=True,
                    hide_index=True,
                )
        if not res_data["df_iklan_boncos"].empty:
            with st.expander(f"Iklan dengan 0 Penjualan / Nama Beda ({len(res_data['df_iklan_boncos'])} iklan — Rp {res_data['total_iklan_boncos']:,.0f})"):
                st.dataframe(
                    res_data["df_iklan_boncos"].style.format({"Biaya Iklan (Rp)": "Rp {:,.0f}"}),
                    use_container_width=True,
                    hide_index=True,
                )
        if not res_data["df_aff_lain"].empty:
            with st.expander(f"Baris Affiliate Produk 0 Penjualan di File #1 ({len(res_data['df_aff_lain'])} baris — Rp {res_data['total_aff_lain']:,.0f})"):
                st.dataframe(
                    res_data["df_aff_lain"].style.format({"Biaya Affiliate (Rp)": "Rp {:,.0f}"}),
                    use_container_width=True,
                    hide_index=True,
                )


# =========================================================
# HALAMAN 4: HITUNG HARGA PRODUK (KALKULATOR SATUAN & MASSAL)
# =========================================================
elif st.session_state["active_menu"] == "Kalkulator":
    render_topbar(
        "Hitung Harga Produk (Anti Rugi, Min. Beli & Kompetitor)",
        "Tentukan harga jual masuk akal tanpa bolak-balik tab — setting biaya otomatis sinkron dari Pengaturan Biaya.",
    )

    cadangan_retur_paket_calc = cfg["biaya_retur_default"] * (cfg["persen_retur_calc"] / 100.0)
    st.caption(
        f"Tarif aktif: Admin **{cfg['persen_admin']:.1f}%** • GOX **{cfg['persen_gox']:.1f}%** • "
        f"Pajak **{cfg['persen_pajak']:.1f}%** • Affiliate **{cfg['persen_affiliate']:.1f}%** • "
        f"Budget Iklan **{cfg['persen_iklan_calc']:.1f}%** • Proses **Rp {cfg['biaya_proses']:,.0f}/order** • "
        f"Packing **Rp {cfg['biaya_packing_calc']:,.0f}/pcs** (ubah di menu Pengaturan Biaya)."
    )

    t_sat, t_mas = st.tabs(["1. Hitung Satuan & Min. Beli", "2. Hitung Massal (Upload Excel + Kompetitor)"])

    with t_sat:
        st.markdown('<div class="fk-section-blue">Input Modal (HPP), Harga Kompetitor, Min. Beli & Target Untung</div>', unsafe_allow_html=True)
        in1, in2, in3 = st.columns([1.1, 1.1, 0.9])
        with in1:
            hpp_s = st.number_input("HPP / Modal per Pcs (Rp)", min_value=0, value=5000, step=500, key="c_hpp")
        with in2:
            komp_s = st.number_input("Harga Kompetitor di Shopee (Rp)", min_value=0, value=10500, step=500, key="c_komp")
        with in3:
            minb_s = st.number_input("Min. Beli (Pcs)", min_value=1, max_value=100, value=2, step=1, key="c_minb")

        in4, in5, in6 = st.columns([1.1, 1.1, 0.9])
        with in4:
            m_tgt = st.radio("Target untung pakai:", ["Nominal Rupiah (Rp)", "Margin Bersih (%)"], horizontal=True, key="c_mtgt")
        with in5:
            if m_tgt == "Nominal Rupiah (Rp)":
                n_tgt = st.number_input("Target Untung / Pcs (Rp)", min_value=0, value=2000, step=500, key="c_ntgt_rp")
            else:
                n_tgt = st.number_input("Target Margin Bersih (%)", min_value=0.0, max_value=80.0, value=20.0, step=1.0, key="c_ntgt_p")
        with in6:
            d_coret = st.number_input("Diskon Coret (%)", min_value=0.0, max_value=90.0, value=0.0, step=5.0, key="c_coret")

        res = hitung_rincian_harga(
            hpp_s, cfg["biaya_packing_calc"], cfg["biaya_proses"], cadangan_retur_paket_calc, minb_s,
            cfg["persen_admin"], cfg["persen_gox"], cfg["persen_pajak"], cfg["persen_affiliate"],
            cfg["persen_iklan_calc"], cfg["persen_voucher_calc"], m_tgt, n_tgt, cfg["mode_bulat_calc"], d_coret,
        )
        ma = hitung_harga_masuk_akal(
            komp_s, res, hpp_s, cfg["biaya_packing_calc"], cfg["biaya_proses"], cadangan_retur_paket_calc, minb_s,
            cfg["persen_admin"], cfg["persen_gox"], cfg["persen_pajak"], cfg["persen_affiliate"],
            cfg["persen_iklan_calc"], cfg["persen_voucher_calc"], cfg["mode_bulat_calc"],
        )

        if res["error"]:
            st.error(res["error"])
        else:
            wmap = {"profit": ("kpi-profit", "badge-green"), "primary": ("kpi-primary", "badge-blue"), "warn": ("kpi-warn", "badge-amber"), "loss": ("kpi-loss", "badge-red")}
            mc_cls, mb_cls = wmap[ma["warna"]]
            k1, k2, k3, k4 = st.columns(4)
            with k1:
                st.markdown(
                    f'<div class="kpi-card kpi-warn"><div class="kpi-label">Harga BEP / Pcs (Anti Rugi)</div>'
                    f'<div class="kpi-value">Rp {res["harga_bep"]:,.0f}</div>'
                    f'<div class="kpi-sub">Beban Rp {cfg["biaya_proses"]:,.0f} ÷ {minb_s} = <b>Rp {res["biaya_proses_pcs"]:,.0f}/pcs</b></div></div>',
                    unsafe_allow_html=True,
                )
            with k2:
                sc = f"Coret Rp {res['harga_coret']:,.0f} (diskon {d_coret:.0f}%)" if d_coret > 0 else f"Profit: Rp {res['profit_bersih']:,.0f}/pcs ({res['margin_persen']:.1f}%)"
                st.markdown(
                    f'<div class="kpi-card kpi-accent-blue"><div class="kpi-label">Harga Sesuai Target</div>'
                    f'<div class="kpi-value">Rp {res["harga_jual"]:,.0f}</div><div class="kpi-sub">{sc}</div></div>',
                    unsafe_allow_html=True,
                )
            with k3:
                st.markdown(
                    f'<div class="kpi-card {mc_cls}"><div class="kpi-label">Harga Masuk Akal (vs Pasar)</div>'
                    f'<div class="kpi-value">Rp {ma["harga_masuk_akal"]:,.0f}</div>'
                    f'<span class="kpi-badge {mb_cls}">{ma["status_singkat"]}</span>'
                    f'<div class="kpi-sub">Profit: <b>Rp {ma["profit_ma"]:,.0f}/pcs</b> ({ma["margin_ma"]:.1f}%)</div></div>',
                    unsafe_allow_html=True,
                )
            with k4:
                st.markdown(
                    f'<div class="kpi-card kpi-accent-red"><div class="kpi-label">Batas Max Iklan (ACOS)</div>'
                    f'<div class="kpi-value">{res["max_acos"]:.1f}%</div>'
                    f'<div class="kpi-sub">Kompetitor: <b>Rp {komp_s:,.0f}</b> • Lewat ini rugi.</div></div>',
                    unsafe_allow_html=True,
                )

            if ma["warna"] == "profit":
                st.success(ma["saran"])
            elif ma["warna"] == "warn":
                st.warning(ma["saran"])
            elif ma["warna"] == "loss":
                st.error(ma["saran"])
            else:
                st.info(ma["saran"])

            # Simulasi Min. Beli & Cek Harga Sendiri
            col_a, col_b = st.columns([1.05, 1.15])
            with col_a:
                st.markdown('<div class="fk-section-blue">Simulasi Beda Min. Beli (Bagi Beban Rp 1.250)</div>', unsafe_allow_html=True)
                sm_rows = []
                for q in [1, 2, 3, 4, 5, 6, 10]:
                    sm = hitung_rincian_harga(
                        hpp_s, cfg["biaya_packing_calc"], cfg["biaya_proses"], cadangan_retur_paket_calc, q,
                        cfg["persen_admin"], cfg["persen_gox"], cfg["persen_pajak"], cfg["persen_affiliate"],
                        cfg["persen_iklan_calc"], cfg["persen_voucher_calc"], m_tgt, n_tgt, cfg["mode_bulat_calc"],
                    )
                    if not sm["error"]:
                        sm_rows.append({"Min. Beli": f"{q} pcs", "Beban 1.250/pcs": sm["biaya_proses_pcs"], "BEP / pcs": sm["harga_bep"], "Harga Jual": sm["harga_jual"], "Profit/Order": sm["profit_per_order"]})
                st.dataframe(
                    pd.DataFrame(sm_rows).style.format({"Beban 1.250/pcs": "Rp {:,.0f}", "BEP / pcs": "Rp {:,.0f}", "Harga Jual": "Rp {:,.0f}", "Profit/Order": "Rp {:,.0f}"}),
                    use_container_width=True, hide_index=True,
                )

            with col_b:
                st.markdown('<div class="fk-section-blue">Cek Harga Sendiri (Wajib Min. Beli Berapa?)</div>', unsafe_allow_html=True)
                def_u = int(komp_s) if komp_s > 0 else int(res["harga_jual"])
                h_uji = st.number_input("Harga Jual yang Mau Dicek (Rp/pcs):", min_value=0, value=def_u, step=500, key="c_huji")
                p_u, m_u, a_u, _, min_bep_u, _ = simulasi_harga_manual(
                    h_uji, hpp_s, cfg["biaya_packing_calc"], cfg["biaya_proses"], cadangan_retur_paket_calc, minb_s,
                    cfg["persen_admin"], cfg["persen_gox"], cfg["persen_pajak"], cfg["persen_affiliate"],
                    cfg["persen_iklan_calc"], cfg["persen_voucher_calc"],
                )
                if min_bep_u is None:
                    st.error(f"Di harga Rp {h_uji:,.0f}, profit **{p_u:,.0f}/pcs** (rugi terus berapapun pcs-nya). Naikkan harga dulu!")
                elif p_u < 0:
                    st.warning(f"Di harga Rp {h_uji:,.0f} (Min. {minb_s} pcs) masih **RUGI Rp {abs(p_u):,.0f}/pcs**. Wajib pasang **Min. Beli {min_bep_u} pcs** agar aman!")
                else:
                    st.success(f"Di harga Rp {h_uji:,.0f} (Min. {minb_s} pcs) **UNTUNG Rp {p_u:,.0f}/pcs** (Margin {m_u:.1f}% • Max ACOS {a_u:.1f}% • Min. Beli BEP: {min_bep_u} pcs).")

                cq_rows = []
                for q in [1, 2, 3, 4, 5, 6]:
                    pu, mu, _, _, _, _ = simulasi_harga_manual(
                        h_uji, hpp_s, cfg["biaya_packing_calc"], cfg["biaya_proses"], cadangan_retur_paket_calc, q,
                        cfg["persen_admin"], cfg["persen_gox"], cfg["persen_pajak"], cfg["persen_affiliate"],
                        cfg["persen_iklan_calc"], cfg["persen_voucher_calc"],
                    )
                    cq_rows.append({"Qty Beli": f"{q} pcs", "Beban 1.250": cfg["biaya_proses"] / q, "Profit / Pcs": pu, "Profit / Order": pu * q, "Margin": mu})
                st.dataframe(
                    pd.DataFrame(cq_rows).style.format({"Beban 1.250": "Rp {:,.0f}", "Profit / Pcs": "Rp {:,.0f}", "Profit / Order": "Rp {:,.0f}", "Margin": "{:.1f}%"}).apply(warna_profit, subset=["Profit / Pcs", "Profit / Order"]),
                    use_container_width=True, hide_index=True,
                )

    with t_mas:
        st.markdown('<div class="fk-section-blue">Hitung Harga Jual Massal + Bandingkan Harga Kompetitor</div>', unsafe_allow_html=True)
        um1, um2 = st.columns(2)
        f_ms = um1.file_uploader("1. Upload Master HPP (.xlsx/.csv)", type=["xlsx", "csv"], key="ms_hpp")
        f_km = um2.file_uploader("2. Upload File Harga Kompetitor (.xlsx/.csv)", type=["xlsx", "csv"], key="ms_komp")

        b1, b2, b3 = st.columns([0.9, 1.2, 1.0])
        def_min_m = b1.number_input("Default Min. Beli:", min_value=1, max_value=100, value=1, step=1, key="ms_minb")
        mode_tm = b2.radio("Target Untung:", ["Nominal Rupiah (Rp)", "Margin Bersih (%)"], horizontal=True, key="ms_mtgt")
        val_tm = (
            b3.number_input("Default Untung/Pcs (Rp):", min_value=0, value=3000, step=500, key="ms_vrp")
            if mode_tm == "Nominal Rupiah (Rp)"
            else b3.number_input("Default Margin (%):", min_value=0.0, max_value=80.0, value=20.0, step=1.0, key="ms_vpct")
        )

        if f_ms is not None:
            df_in = baca_file_tabel_umum(f_ms.getvalue(), f_ms.name)
            cp = cari_kolom(df_in.columns, ["Nama Produk", "Produk"])
            cv = cari_kolom(df_in.columns, ["Variasi", "Nama Variasi"])
            ch = cari_kolom(df_in.columns, ["HPP / Pcs (Rp)", "HPP per Pcs (Rp)", "HPP", "Modal"])
            ck = cari_kolom(df_in.columns, ["Harga Kompetitor (Rp)", "Harga Kompetitor", "Kompetitor"])
            df_bm = pd.DataFrame({
                "Nama Produk": df_in[cp].fillna("").astype(str).str.strip() if cp else "",
                "Variasi": df_in[cv].fillna("-").astype(str).str.strip() if cv else "-",
                "HPP / Pcs (Rp)": parse_rupiah(df_in[ch]) if ch else 0.0,
                "Harga Kompetitor (Rp)": parse_rupiah(df_in[ck]) if ck else 0.0,
                "Min. Beli (Pcs)": int(def_min_m),
                "Iklan (%)": float(cfg["persen_iklan_calc"]),
                "Affiliate (%)": float(cfg["persen_affiliate"]),
                "Target": float(val_tm),
            })
        else:
            df_bm = pd.DataFrame([
                {"Nama Produk": "Sendok Takar / Barang Murah", "Variasi": "Satuan", "HPP / Pcs (Rp)": 2500.0, "Harga Kompetitor (Rp)": 4500.0, "Min. Beli (Pcs)": 3, "Iklan (%)": float(cfg["persen_iklan_calc"]), "Affiliate (%)": float(cfg["persen_affiliate"]), "Target": float(val_tm)},
                {"Nama Produk": "Legging Anak", "Variasi": "S - M", "HPP / Pcs (Rp)": 7000.0, "Harga Kompetitor (Rp)": 13500.0, "Min. Beli (Pcs)": 2, "Iklan (%)": float(cfg["persen_iklan_calc"]), "Affiliate (%)": float(cfg["persen_affiliate"]), "Target": float(val_tm)},
                {"Nama Produk": "Legging Dewasa Rayon", "Variasi": "Jumbo", "HPP / Pcs (Rp)": 15000.0, "Harga Kompetitor (Rp)": 29000.0, "Min. Beli (Pcs)": 1, "Iklan (%)": float(cfg["persen_iklan_calc"]), "Affiliate (%)": float(cfg["persen_affiliate"]), "Target": float(val_tm)},
            ])

        if f_km is not None:
            df_k = baca_file_tabel_umum(f_km.getvalue(), f_km.name)
            kp = cari_kolom(df_k.columns, ["Nama Produk", "Produk", "Title", "Judul"])
            kh = cari_kolom(df_k.columns, ["Harga Kompetitor (Rp)", "Harga Kompetitor", "Harga", "Price"])
            if kp and kh:
                df_k["_p"] = df_k[kp].fillna("").astype(str).map(norm_text)
                df_k["_h"] = parse_rupiah(df_k[kh])
                map_kp = df_k[df_k["_h"] > 0].groupby("_p")["_h"].mean().to_dict()
                df_bm["Harga Kompetitor (Rp)"] = [
                    round(map_kp.get(norm_text(p), old_k), 0)
                    for p, old_k in zip(df_bm["Nama Produk"], df_bm["Harga Kompetitor (Rp)"])
                ]

        ed_m = st.data_editor(df_bm, num_rows="dynamic", use_container_width=True, hide_index=True, key="ed_massal_calc")
        out_m = []
        for _, rw in ed_m.iterrows():
            rc = hitung_rincian_harga(
                float(rw["HPP / Pcs (Rp)"]), cfg["biaya_packing_calc"], cfg["biaya_proses"], cadangan_retur_paket_calc,
                max(1, int(rw["Min. Beli (Pcs)"])), cfg["persen_admin"], cfg["persen_gox"], cfg["persen_pajak"],
                float(rw["Affiliate (%)"]), float(rw["Iklan (%)"]), cfg["persen_voucher_calc"], mode_tm, float(rw["Target"]), cfg["mode_bulat_calc"],
            )
            mar = hitung_harga_masuk_akal(
                float(rw["Harga Kompetitor (Rp)"]), rc, float(rw["HPP / Pcs (Rp)"]), cfg["biaya_packing_calc"],
                cfg["biaya_proses"], cadangan_retur_paket_calc, max(1, int(rw["Min. Beli (Pcs)"])),
                cfg["persen_admin"], cfg["persen_gox"], cfg["persen_pajak"], float(rw["Affiliate (%)"]),
                float(rw["Iklan (%)"]), cfg["persen_voucher_calc"], cfg["mode_bulat_calc"],
            )
            out_m.append({
                "Nama Produk": rw["Nama Produk"], "Variasi": rw["Variasi"], "HPP (Rp)": float(rw["HPP / Pcs (Rp)"]),
                "Min. Beli": int(rw["Min. Beli (Pcs)"]), "Kompetitor": float(rw["Harga Kompetitor (Rp)"]),
                "BEP / Pcs": 0.0 if rc["error"] else rc["harga_bep"],
                "Harga Target": 0.0 if rc["error"] else rc["harga_jual"],
                "Harga Masuk Akal": mar["harga_masuk_akal"], "Profit Masuk Akal": mar["profit_ma"],
                "Margin (%)": mar["margin_ma"], "Analisa": mar["status_singkat"],
            })
        df_om = pd.DataFrame(out_m)
        st.dataframe(
            df_om.style.format({"HPP (Rp)": "Rp {:,.0f}", "Kompetitor": "Rp {:,.0f}", "BEP / Pcs": "Rp {:,.0f}", "Harga Target": "Rp {:,.0f}", "Harga Masuk Akal": "Rp {:,.0f}", "Profit Masuk Akal": "Rp {:,.0f}", "Margin (%)": "{:.1f}%"}).apply(warna_profit, subset=["Profit Masuk Akal", "Margin (%)"]),
            use_container_width=True, hide_index=True,
        )


# =========================================================
# HALAMAN 5: LAPORAN KEUANGAN LENGKAP + EXPORT EXCEL
# =========================================================
elif st.session_state["active_menu"] == "Laporan":
    render_topbar(
        "Laporan Keuangan Lengkap",
        "Rincian penuh per produk & variasi (Omzet, HPP, Iklan, Proteksi ROAS, Affiliate, Retur, Potongan Shopee, Profit Bersih) + Export Excel.",
    )
    if res_data is None:
        st.info("Upload dulu **Laporan Pesanan Selesai** di menu **Dashboard & Upload**.")
    elif res_data.get("error"):
        st.error(res_data["error"])
    else:
        hasil = res_data["hasil"]
        kpi = res_data["kpi"]
        ada_roas_baris = (hasil["Proteksi ROAS (Rp)"] > 0).any()

        kolom_tampil = (["Nama Produk", "Variasi"] if res_data["pakai_variasi"] else ["Nama Produk"]) + [
            "Terjual", "Omzet (Rp)", "Total HPP (Rp)",
            "Iklan (%)", "Biaya Iklan (Rp)",
        ]
        if ada_roas_baris:
            kolom_tampil.append("Proteksi ROAS (Rp)")
        kolom_tampil += [
            "Laku Affiliate (%)", "Affiliate (%)", "Biaya Affiliate (Rp)",
            "Retur (Pcs)", "Biaya Retur (Rp)",
            "Biaya Admin (Rp)", "Biaya GOX (Rp)", "Biaya Proses (Rp)", "Pajak Shopee (Rp)",
            "Profit Bersih (Rp)", "Margin (%)", "Channel Dominan",
        ]

        fmt = {
            "Terjual": "{:,.0f}", "Omzet (Rp)": "Rp {:,.0f}", "Total HPP (Rp)": "Rp {:,.0f}",
            "Iklan (%)": "{:.2f}%", "Biaya Iklan (Rp)": "Rp {:,.0f}", "Proteksi ROAS (Rp)": "Rp {:,.0f}",
            "Laku Affiliate (%)": "{:.1f}%", "Affiliate (%)": "{:.2f}%", "Biaya Affiliate (Rp)": "Rp {:,.0f}",
            "Retur (Pcs)": "{:,.0f}", "Biaya Retur (Rp)": "Rp {:,.0f}",
            "Biaya Admin (Rp)": "Rp {:,.0f}", "Biaya GOX (Rp)": "Rp {:,.0f}",
            "Biaya Proses (Rp)": "Rp {:,.0f}", "Pajak Shopee (Rp)": "Rp {:,.0f}",
            "Profit Bersih (Rp)": "Rp {:,.0f}", "Margin (%)": "{:.1f}%",
        }
        fmt_aktif = {k: v for k, v in fmt.items() if k in kolom_tampil}

        st.dataframe(
            hasil[kolom_tampil]
            .style.format(fmt_aktif)
            .apply(warna_profit, subset=["Profit Bersih (Rp)", "Margin (%)"])
            .apply(warna_channel, subset=["Channel Dominan"]),
            use_container_width=True,
            hide_index=True,
        )

        df_ring_kpi = pd.DataFrame(
            [
                ("Total Pesanan Selesai", kpi["total_pesanan"]),
                ("Total Omzet (Rp)", kpi["total_omzet"]),
                ("Total HPP (Rp)", kpi["total_hpp"]),
                ("Total Biaya Iklan Kotor (Rp)", kpi["total_iklan_kotor"]),
                ("Pengurangan Proteksi ROAS (Rp)", -kpi["total_proteksi_roas"]),
                ("Total Biaya Iklan Bersih (Rp)", kpi["total_iklan_bersih"]),
                ("Total Biaya Affiliate (Rp)", kpi["total_affiliate"]),
                ("Total Biaya Retur (Rp)", kpi["total_retur"]),
                ("Total Potongan Shopee (Rp)", kpi["total_pot_shopee"]),
                ("Profit Bersih (Rp)", kpi["total_profit"]),
                ("Margin Bersih (%)", round(kpi["total_margin"], 2)),
            ],
            columns=["Komponen", "Nilai"],
        )

        buf = io.BytesIO()
        with pd.ExcelWriter(buf, engine="openpyxl") as writer:
            df_ring_kpi.to_excel(writer, index=False, sheet_name="Ringkasan_KPI")
            hasil.to_excel(writer, index=False, sheet_name="Laporan_Per_Produk")
            if res_data["merge_logs"]:
                pd.DataFrame(res_data["merge_logs"]).to_excel(writer, index=False, sheet_name="Log_Gabung_Judul")
            if not res_data["df_roas_detail"].empty:
                res_data["df_roas_detail"].to_excel(writer, index=False, sheet_name="Detail_Proteksi_ROAS")
            if not res_data["df_iklan_boncos"].empty:
                res_data["df_iklan_boncos"].to_excel(writer, index=False, sheet_name="Iklan_0_Penjualan")
            if not res_data["df_aff_lain"].empty:
                res_data["df_aff_lain"].to_excel(writer, index=False, sheet_name="Affiliate_Lain")
            if not res_data["df_retur_tanpa_penjualan"].empty:
                res_data["df_retur_tanpa_penjualan"].to_excel(writer, index=False, sheet_name="Retur_0_Penjualan")

        st.download_button(
            "Download Laporan Keuangan Lengkap (.xlsx)",
            data=buf.getvalue(),
            file_name="laporan_keuangan_shopee_pro.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )


# =========================================================
# HALAMAN 6: PENGATURAN BIAYA SHOPEE & KALKULATOR
# =========================================================
elif st.session_state["active_menu"] == "Pengaturan":
    render_topbar(
        "Pengaturan Biaya Shopee & Sistem",
        "Semua tarif di sini otomatis dipakai di Dashboard Profit, Marketing Dashboard, Laporan Keuangan, dan Hitung Harga Produk.",
    )

    p1, p2 = st.columns(2)
    with p1:
        st.markdown('<div class="fk-section">Potongan Resmi Shopee</div>', unsafe_allow_html=True)
        n_proses = st.number_input("Biaya Proses per Pesanan Selesai (Rp)", min_value=0, value=int(cfg["biaya_proses"]), step=50)
        n_admin = st.number_input("Biaya Admin Shopee (%)", min_value=0.0, max_value=100.0, value=float(cfg["persen_admin"]), step=0.5)
        n_gox = st.number_input("Biaya GOX / Gratis Ongkir Xtra (%)", min_value=0.0, max_value=100.0, value=float(cfg["persen_gox"]), step=0.5)
        n_pajak = st.number_input("Pajak Shopee / PPh 22 (%)", min_value=0.0, max_value=100.0, value=float(cfg["persen_pajak"]), step=0.1)
        n_aff_def = st.number_input("Biaya Affiliate Default (%)", min_value=0.0, max_value=100.0, value=float(cfg["persen_affiliate"]), step=0.5)
        n_ret_def = st.number_input("Biaya Retur per Paket (Rp)", min_value=0, value=int(cfg["biaya_retur_default"]), step=500)

    with p2:
        st.markdown('<div class="fk-section">Pengaturan Laporan & Kalkulator Harga</div>', unsafe_allow_html=True)
        n_gabung = st.checkbox("Auto-Gabung produk ganti judul / SKU Induk sama", value=bool(cfg["gabung_ganti_judul"]))
        n_var = st.checkbox("Pisahkan per Variasi (STD, Jumbo, dll)", value=bool(cfg["pisah_variasi"]))
        n_aff_fb = st.checkbox("Cocokkan Affiliate via Nama Produk jika No. Pesanan di luar File #1 (Fix Bug Affiliate Kecil)", value=bool(cfg["aff_fallback_nama"]))
        n_aff_lain = st.checkbox("Hitung komisi affiliate produk 0 penjualan ke Total Profit", value=bool(cfg["masukkan_aff_lain"]))
        n_ikl_b = st.checkbox("Potong iklan produk 0 penjualan dari Total Profit", value=bool(cfg["masukkan_iklan_boncos"]))
        n_ret_b = st.checkbox("Potong retur produk 0 penjualan dari Total Profit", value=bool(cfg["masukkan_retur_tanpa_penjualan"]))
        st.divider()
        n_ikl_c = st.number_input("Kalkulator: Budget Iklan / Target ACOS (%)", min_value=0.0, max_value=80.0, value=float(cfg["persen_iklan_calc"]), step=0.5)
        n_vch_c = st.number_input("Kalkulator: Voucher Toko (%)", min_value=0.0, max_value=50.0, value=float(cfg["persen_voucher_calc"]), step=0.5)
        n_pck_c = st.number_input("Kalkulator: Biaya Packing / Pcs (Rp)", min_value=0, value=int(cfg["biaya_packing_calc"]), step=100)
        n_rsk_c = st.number_input("Kalkulator: Estimasi Risiko Retur (%)", min_value=0.0, max_value=50.0, value=float(cfg["persen_retur_calc"]), step=0.5)
        opsi_blt = ["Naik ke Rp 100", "Naik ke Rp 500", "Naik ke Rp 1.000", "Harga Psikologis (...900)", "Tanpa Pembulatan"]
        n_blt_c = st.selectbox("Kalkulator: Pembulatan Harga", opsi_blt, index=opsi_blt.index(cfg["mode_bulat_calc"]))

    if st.button("Simpan Semua Pengaturan", key="btn_save_cfg"):
        st.session_state["cfg"].update({
            "biaya_proses": n_proses,
            "persen_admin": n_admin,
            "persen_gox": n_gox,
            "persen_pajak": n_pajak,
            "persen_affiliate": n_aff_def,
            "biaya_retur_default": n_ret_def,
            "gabung_ganti_judul": n_gabung,
            "pisah_variasi": n_var,
            "aff_fallback_nama": n_aff_fb,
            "masukkan_aff_lain": n_aff_lain,
            "masukkan_iklan_boncos": n_ikl_b,
            "masukkan_retur_tanpa_penjualan": n_ret_b,
            "persen_iklan_calc": n_ikl_c,
            "persen_voucher_calc": n_vch_c,
            "biaya_packing_calc": n_pck_c,
            "persen_retur_calc": n_rsk_c,
            "mode_bulat_calc": n_blt_c,
        })
        st.success("Pengaturan berhasil disimpan!")
        st.rerun()
