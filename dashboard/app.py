"""Commodex dashboard: membaca layer Silver dan Gold dari Neon (read-only)."""

import pandas as pd
import plotly.express as px
import streamlit as st
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

import styling
import komoditas
from styling import THEME

st.set_page_config(page_title="Commodex", page_icon="🪙", layout="wide")
styling.inject_css()

ASSET_LABELS = {
    "bitcoin": "Bitcoin",
    "ethereum": "Ethereum",
    "tether": "Tether",
    "solana": "Solana",
    "binancecoin": "BNB",
}
TZ = "Asia/Jakarta"


# ---------- koneksi & data ----------
@st.cache_resource
def get_engine():
    cfg = st.secrets["db"]
    url = URL.create(
        drivername="postgresql+psycopg2",
        username=cfg["user"],
        password=cfg["password"],
        host=cfg["host"],
        port=int(cfg.get("port", 5432)),
        database=cfg["name"],
        query={"sslmode": cfg.get("sslmode", "require")},
    )
    return create_engine(url, pool_pre_ping=True)


def run_query(sql: str) -> pd.DataFrame:
    with get_engine().connect() as conn:
        return pd.read_sql(text(sql), conn)


@st.cache_data(ttl=600, show_spinner="Mengambil data dari Neon...")
def load_prices() -> pd.DataFrame:
    df = run_query(
        """
        select asset_id, price_idr, price_usd, change_24h_pct,
               last_updated_at, ingested_at
        from public.stg_harga_pasar
        order by last_updated_at
        """
    )
    df["last_updated_at"] = pd.to_datetime(df["last_updated_at"], utc=True).dt.tz_convert(TZ)
    return df


@st.cache_data(ttl=600, show_spinner=False)
def load_commodity_prices() -> pd.DataFrame:
    df = run_query(
        """
        select asset_id, price_usd, change_24h_pct, unit,
               last_updated_at, ingested_at
        from public.stg_harga_komoditas
        order by last_updated_at
        """
    )
    df["last_updated_at"] = pd.to_datetime(df["last_updated_at"], utc=True).dt.tz_convert(TZ)
    return df


@st.cache_data(ttl=600, show_spinner=False)
def load_daily() -> pd.DataFrame:
    return run_query(
        """
        select asset_id, date_key, avg_price_idr, avg_price_usd,
               max_change_24h_pct, total_datapoints
        from public.fct_harga_harian
        order by date_key desc, asset_id
        """
    )


@st.cache_data(ttl=600, show_spinner=False)
def load_commodity_daily() -> pd.DataFrame:
    return run_query(
        """
        select asset_id, date_key, unit, avg_price_usd,
               max_change_24h_pct, total_datapoints
        from public.fct_harga_komoditas_harian
        order by date_key desc, asset_id
        """
    )


@st.cache_data(ttl=600, show_spinner=False)
def load_health():
    counts = run_query(
        """
        select
            (select count(*) from public.bronze_harga_pasar) as bronze,
            (select count(*) from public.stg_harga_pasar) as silver,
            (select count(*) from public.fct_harga_harian) as gold,
            (select max(ingested_at::timestamp) from public.bronze_harga_pasar) as last_ingest
        """
    ).iloc[0]
    per_day = run_query(
        """
        select ingested_at::timestamp::date as hari,
               count(*) as baris,
               count(distinct date_trunc('minute', ingested_at::timestamp)) as run
        from public.bronze_harga_pasar
        group by 1
        order by 1
        """
    )
    return counts, per_day


@st.cache_data(ttl=600, show_spinner=False)
def load_commodity_health():
    counts = run_query(
        """
        select
            (select count(*) from public.bronze_harga_komoditas) as bronze,
            (select count(*) from public.stg_harga_komoditas) as silver,
            (select count(*) from public.fct_harga_komoditas_harian) as gold,
            (select max(ingested_at::timestamp) from public.bronze_harga_komoditas) as last_ingest
        """
    ).iloc[0]
    per_day = run_query(
        """
        select ingested_at::timestamp::date as hari,
               count(*) as baris,
               count(distinct date_trunc('minute', ingested_at::timestamp)) as run
        from public.bronze_harga_komoditas
        group by 1
        order by 1
        """
    )
    return counts, per_day


def fmt_price(value: float, currency: str) -> str:
    if currency == "IDR":
        return f"Rp {value:,.0f}"
    return f"${value:,.4f}" if value < 10 else f"${value:,.2f}"


# ---------- muat data ----------
prices, daily, comm_prices, load_error = None, None, None, None
try:
    prices, daily = load_prices(), load_daily()
    comm_prices = load_commodity_prices()
except Exception as exc:
    load_error = type(exc).__name__

status = None
if prices is not None and not prices.empty:
    status = f"Pipeline online &nbsp;|&nbsp; data terakhir {prices['last_updated_at'].max().strftime('%d %b %H:%M')} WIB"

styling.hero(
    "Commodex",
    "Harga kripto (CoinGecko) dan komoditas (API Ninjas), diproses lewat Bronze, Silver, dan Gold di PostgreSQL (Neon).",
    status,
)

if load_error:
    st.error("Tidak bisa mengambil data dari database. Periksa konfigurasi secrets.")
    st.caption(f"Detail teknis: {load_error}")
    st.stop()
if prices.empty:
    st.info("Belum ada data di layer Silver. Jalankan pipeline terlebih dahulu.")
    st.stop()

# ---------- sidebar ----------
with st.sidebar:
    st.markdown("**Filter**")
    kind = st.radio("Jenis aset", ["Kripto", "Komoditas"], horizontal=True)
    if kind == "Kripto":
        asset = st.selectbox("Aset", list(ASSET_LABELS), format_func=lambda a: ASSET_LABELS.get(a, a))
        currency = st.radio("Mata uang", ["IDR", "USD"], horizontal=True)
    else:
        asset = st.selectbox("Aset", list(komoditas.LABELS), format_func=lambda a: komoditas.LABELS.get(a, a))
        currency = "USD"
        st.caption("Komoditas hanya tersedia dalam USD.")
    st.divider()
    st.caption("Data di-cache 10 menit.")
    if st.button("Muat ulang data"):
        st.cache_data.clear()
        st.rerun()

is_komoditas = kind == "Komoditas"
price_col = "price_usd" if is_komoditas else f"price_{currency.lower()}"
source_df = comm_prices if is_komoditas else prices
asset_df = source_df[source_df["asset_id"] == asset]
asset_name = komoditas.LABELS.get(asset, asset) if is_komoditas else ASSET_LABELS.get(asset, asset)
if asset_df.empty:
    st.warning(f"Belum ada data untuk {asset_name}.")
    st.stop()
latest = asset_df.iloc[-1]

# ---------- ticker ----------
ticker_labels = komoditas.LABELS if is_komoditas else ASSET_LABELS
ticker_df = comm_prices if is_komoditas else prices
items = []
for key, name in ticker_labels.items():
    sub = ticker_df[ticker_df["asset_id"] == key]
    if sub.empty:
        continue
    last = sub.iloc[-1]
    items.append(
        dict(
            key=key,
            name=name,
            price=fmt_price(last[price_col], currency),
            change=float(last["change_24h_pct"]),
            spark=sub[price_col].tail(30).tolist(),
        )
    )
styling.ticker(items, active=asset)

# ---------- KPI ----------
c1, c2, c3, c4 = st.columns(4)
c1.metric(
    f"Harga terakhir ({currency})",
    fmt_price(latest[price_col], currency),
    delta=f"{latest['change_24h_pct']:+.2f}% (24 jam)",
)
c2.metric("Jumlah snapshot", f"{len(asset_df):,}")
c3.metric("Data pertama", asset_df["last_updated_at"].min().strftime("%d %b %Y"))
c4.metric("Update terakhir (WIB)", latest["last_updated_at"].strftime("%d %b %H:%M"))

st.markdown("<br>", unsafe_allow_html=True)
tab_price, tab_daily, tab_all, tab_health = st.tabs(
    ["Harga", "Ringkasan harian", "Semua aset", "Pipeline health"]
)

with tab_price:
    fig = px.area(
        asset_df,
        x="last_updated_at",
        y=price_col,
        labels={"last_updated_at": "Waktu (WIB)", price_col: f"Harga ({currency})"},
        title=f"Harga {asset_name} dari waktu ke waktu",
    )
    fig.update_traces(
        line=dict(color=THEME["gold"], width=3),
        fillcolor="rgba(255,216,102,0.10)",
        mode="lines+markers",
        marker=dict(size=6, color=THEME["gold"]),
    )
    lo, hi = asset_df[price_col].min(), asset_df[price_col].max()
    pad = (hi - lo) * 0.15 or hi * 0.01
    fig = styling.style_fig(fig)
    fig.update_yaxes(range=[lo - pad, hi + pad])
    st.plotly_chart(fig, use_container_width=True)
    if len(asset_df) < 10:
        st.caption("Grafik masih pendek karena histori baru mulai terkumpul. Pipeline menambah snapshot secara berkala.")
    if is_komoditas:
        st.caption(
            "Harga komoditas berupa kontrak berjangka. Pasar tutup di akhir pekan, dan API mengirim data per sesi "
            "perdagangan (penutupan sekitar 22:00 UTC)."
        )

with tab_daily:
    if is_komoditas:
        st.caption("Tabel Gold `fct_harga_komoditas_harian`: satu baris per komoditas per hari.")
        comm_daily = load_commodity_daily()
        st.dataframe(
            comm_daily[comm_daily["asset_id"] == asset],
            hide_index=True,
            use_container_width=True,
            column_config={
                "asset_id": "Komoditas",
                "date_key": "Tanggal",
                "unit": "Satuan",
                "avg_price_usd": st.column_config.NumberColumn("Rata-rata (USD)", format="$%.2f"),
                "max_change_24h_pct": st.column_config.NumberColumn("Perubahan 24j maks (%)", format="%.2f"),
                "total_datapoints": "Jumlah datapoint",
            },
        )
        st.caption(
            "Hari tanpa sesi perdagangan atau tanpa pengambilan data tidak muncul di tabel ini."
        )
    else:
        st.caption("Tabel Gold `fct_harga_harian`: satu baris per aset per hari.")
        st.dataframe(
            daily[daily["asset_id"] == asset],
            hide_index=True,
            use_container_width=True,
            column_config={
                "asset_id": "Aset",
                "date_key": "Tanggal",
                "avg_price_idr": st.column_config.NumberColumn("Rata-rata (IDR)", format="Rp %.0f"),
                "avg_price_usd": st.column_config.NumberColumn("Rata-rata (USD)", format="$%.4f"),
                "max_change_24h_pct": st.column_config.NumberColumn("Perubahan 24j maks (%)", format="%.2f"),
                "total_datapoints": "Jumlah datapoint",
            },
        )

with tab_all:
    if is_komoditas:
        st.caption("Snapshot terbaru untuk semua komoditas.")
        latest_c = comm_prices.sort_values("last_updated_at").groupby("asset_id").tail(1).copy()
        latest_c["Komoditas"] = latest_c["asset_id"].map(komoditas.LABELS).fillna(latest_c["asset_id"])
        latest_c["Satuan"] = latest_c["unit"].str.replace("_", " ")
        latest_c["Waktu (WIB)"] = latest_c["last_updated_at"].dt.strftime("%d %b %Y %H:%M")
        latest_c = latest_c.rename(columns={"price_usd": "Harga (USD)", "change_24h_pct": "Perubahan 24j (%)"})
        st.dataframe(
            latest_c[["Komoditas", "Harga (USD)", "Satuan", "Perubahan 24j (%)", "Waktu (WIB)"]],
            hide_index=True,
            use_container_width=True,
            column_config={
                "Harga (USD)": st.column_config.NumberColumn(format="$%.2f"),
                "Perubahan 24j (%)": st.column_config.NumberColumn(format="%.2f"),
            },
        )
    else:
        st.caption("Snapshot terbaru untuk semua aset.")
        latest_all = prices.sort_values("last_updated_at").groupby("asset_id").tail(1).copy()
        latest_all["Aset"] = latest_all["asset_id"].map(ASSET_LABELS).fillna(latest_all["asset_id"])
        latest_all["Waktu (WIB)"] = latest_all["last_updated_at"].dt.strftime("%d %b %Y %H:%M")
        latest_all = latest_all.rename(
            columns={"price_idr": "Harga (IDR)", "price_usd": "Harga (USD)", "change_24h_pct": "Perubahan 24j (%)"}
        )
        st.dataframe(
            latest_all[["Aset", "Harga (IDR)", "Harga (USD)", "Perubahan 24j (%)", "Waktu (WIB)"]],
            hide_index=True,
            use_container_width=True,
            column_config={
                "Harga (IDR)": st.column_config.NumberColumn(format="localized"),
                "Harga (USD)": st.column_config.NumberColumn(format="$%.4f"),
                "Perubahan 24j (%)": st.column_config.NumberColumn(format="%.2f"),
            },
        )

with tab_health:
    try:
        counts, per_day = load_commodity_health() if is_komoditas else load_health()
        sumber = "API Ninjas" if is_komoditas else "CoinGecko"
        n_aset = 4 if is_komoditas else 5
        bronze, silver, gold = int(counts["bronze"]), int(counts["silver"]), int(counts["gold"])
        dropped = bronze - silver
        last_ingest = pd.Timestamp(counts["last_ingest"]).tz_localize("UTC").tz_convert(TZ)
        age_h = (pd.Timestamp.now(tz=TZ) - last_ingest).total_seconds() / 3600

        h1, h2, h3, h4 = st.columns(4)
        h1.metric("Bronze (baris mentah)", f"{bronze:,}")
        h2.metric("Silver (setelah dedup)", f"{silver:,}")
        h3.metric(
            "Duplikat dibuang",
            f"{dropped:,}",
            help=f"{dropped / bronze * 100:.1f}% dari Bronze" if bronze else None,
        )
        h4.metric("Gold (baris harian)", f"{gold:,}")
        st.caption(
            f"Angka di atas untuk data {kind.lower()}. Silver membuang baris yang sama persis "
            f"(aset dan timestamp dari {sumber}). Nilai 0 berarti setiap run membawa data baru."
        )

        msg = f"Ingestion terakhir: {last_ingest:%d %b %Y %H:%M} WIB ({age_h:.1f} jam lalu)."
        if age_h < 26:
            st.success(msg)
        else:
            st.warning(msg + " Pipeline seharusnya berjalan tiap 6 jam.")

        fig_h = px.bar(
            per_day,
            x="hari",
            y="run",
            labels={"hari": "Tanggal", "run": "Run ingestion"},
            title="Run ingestion per hari",
        )
        fig_h.update_traces(marker_color=THEME["gold"])
        fig_h.update_xaxes(dtick=86400000, tickformat="%d %b")
        st.plotly_chart(styling.style_fig(fig_h, height=300), use_container_width=True)
        st.caption(
            f"Satu run menulis {n_aset} baris {kind.lower()} ke Bronze (satu per aset). "
            "Setiap push ke `main` juga memicu ingestion, jadi lebih dari satu run per hari itu normal."
        )
        st.dataframe(
            per_day,
            hide_index=True,
            use_container_width=True,
            column_config={"hari": "Tanggal", "baris": "Baris di Bronze", "run": "Run ingestion"},
        )
    except Exception as exc:
        st.warning(f"Data pipeline health belum bisa dimuat ({type(exc).__name__}).")

with st.expander("Tentang data ini"):
    st.markdown(
        "- **Sumber:** CoinGecko API (kripto) dan API Ninjas (komoditas).\n"
        "- **Silver (`stg_harga_pasar`, `stg_harga_komoditas`):** data bersih dan terdeduplikasi, untuk grafik harga.\n"
        "- **Gold (`fct_harga_harian`, `fct_harga_komoditas_harian`):** agregasi harian per aset.\n"
        "- **Akses:** dashboard memakai user database read-only.\n"
        "- Bukan saran investasi."
    )