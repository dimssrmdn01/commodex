"""Tab komoditas: membaca Gold fct_harga_komoditas_harian."""

import plotly.express as px
import streamlit as st

import styling
from styling import THEME

LABELS = {
    "gold": "Emas",
    "silver": "Perak",
    "crude_oil": "Minyak mentah",
    "brent_crude_oil": "Minyak Brent",
}
def render(run_query) -> None:
    try:
        df = run_query(
            """
            select asset_id, date_key, unit, avg_price_usd,
                   max_change_24h_pct, total_datapoints
            from public.fct_harga_komoditas_harian
            order by date_key, asset_id
            """
        )
    except Exception as exc:
        st.warning(f"Data komoditas belum bisa dimuat ({type(exc).__name__}).")
        return

    if df.empty:
        st.info("Belum ada data komoditas.")
        return

    asset = st.selectbox(
        "Komoditas",
        sorted(df["asset_id"].unique()),
        format_func=lambda a: LABELS.get(a, a),
    )
    sub = df[df["asset_id"] == asset]
    last = sub.iloc[-1]
    name = LABELS.get(asset, asset)
    unit = last["unit"].replace("_", " ")

    c1, c2 = st.columns(2)
    c1.metric(f"Rata-rata harian terakhir (USD per {unit})", f"${last['avg_price_usd']:,.2f}")
    c2.metric("Tanggal", f"{last['date_key']:%d %b %Y}")

    fig = px.line(
        sub,
        x="date_key",
        y="avg_price_usd",
        markers=True,
        labels={"date_key": "Tanggal", "avg_price_usd": "Harga (USD)"},
        title=f"Harga {name} per hari",
    )
    fig.update_traces(line_color=THEME["gold"])
    fig = styling.style_fig(fig)
    fig.update_xaxes(dtick=86400000, tickformat="%d %b")
    st.plotly_chart(fig, use_container_width=True)

    st.dataframe(
        sub.sort_values("date_key", ascending=False),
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