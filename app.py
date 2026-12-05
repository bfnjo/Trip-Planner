import calendar
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from config import CLEAN_DIR, IDEAL_TEMP
from scoring import temp_score, total_score

st.set_page_config(page_title="Best Time to Visit Europe", page_icon="✈️", layout="wide")

# ---------- Constants ----------
BLUE = "#338ced"
# Dark-mode ramp: low scores sit close to the background, high scores glow brighter
BLUES = ["#13233a", "#0f4a96", "#1b64be", "#2b7fe0", "#4a9bf0"]
TEXT, TEXT_2, GRID = "#e6edf3", "#8b98a9", "#243042"
FONT = "'Space Grotesk', system-ui, sans-serif"

FACTOR_LABELS = {
    "temp_score": "Temperature",
    "rain_score": "Rain",
    "price_score": "Price",
    "crowd_score": "Crowds",
    "fx_score": "Exchange rate",
}
PRESETS = {
    "Balanced":     {"temp_score": 6, "rain_score": 4, "price_score": 5, "crowd_score": 4, "fx_score": 1},
    "Budget":       {"temp_score": 4, "rain_score": 2, "price_score": 10, "crowd_score": 3, "fx_score": 1},
    "Sun-seeker":   {"temp_score": 10, "rain_score": 6, "price_score": 2, "crowd_score": 2, "fx_score": 0},
    "Avoid crowds": {"temp_score": 5, "rain_score": 3, "price_score": 4, "crowd_score": 10, "fx_score": 0},
}
PRESET_TEMP = {"Balanced": IDEAL_TEMP, "Budget": IDEAL_TEMP, "Sun-seeker": 25, "Avoid crowds": IDEAL_TEMP}
PLOT_LAYOUT = dict(
    font=dict(family=FONT, size=13, color=TEXT),
    margin=dict(l=0, r=0, t=10, b=0),
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    hoverlabel=dict(bgcolor="#131a24", bordercolor=GRID, font=dict(family=FONT, color=TEXT)),
)
CHART_CONFIG = {"displayModeBar": False}


@st.cache_data
def load_scores():
    return pd.read_csv(CLEAN_DIR / "scores.csv")


df = load_scores()

# ---------- Sidebar (shared by every page) ----------
with st.sidebar:
    st.header("Your priorities")
    preset = st.selectbox("Start from a traveller type", list(PRESETS))
    defaults = PRESETS[preset]

    ideal = st.slider("Ideal average temperature (°C)", 10, 28,
                      PRESET_TEMP[preset], key=f"ideal_{preset}")
    st.caption("How much each factor counts (0 = ignore)")
    weights = {
        col: st.slider(label, 0, 10, defaults[col], key=f"{col}_{preset}")
        for col, label in FACTOR_LABELS.items()
    }
    st.divider()
    st.caption("Data: Open-Meteo · Frankfurter/ECB · Inside Airbnb · Eurostat. Fonts via Google Fonts.")

if sum(weights.values()) == 0:
    st.warning("Set at least one priority above 0.")
    st.stop()

# ---------- Rescore with the user's settings ----------
df["temp_score"] = temp_score(df["temp_avg"], ideal)
df["total_score"] = total_score(df, weights)
order = df.groupby("city")["total_score"].max().sort_values(ascending=False).index


# ---------- Page 1: Best time to visit ----------
def page_overview():
    st.title("Best time to visit Europe")
    st.markdown("Every month in six European cities, scored on weather, price and crowds. "
                "Set your priorities in the sidebar and everything updates instantly.")

    top = df.loc[df["total_score"].idxmax()]
    cheap = df.loc[df["est_price_sgd"].idxmin()]
    weather = df.loc[(0.6 * df["temp_score"] + 0.4 * df["rain_score"]).idxmax()]

    c1, c2, c3 = st.columns(3)
    c1.metric(f"Top pick · score {top.total_score:.0f}", f"{top.city}, {top.month_name}", border=True)
    c2.metric(f"Cheapest stay · ~S${cheap.est_price_sgd:.0f}/night", f"{cheap.city}, {cheap.month_name}", border=True)
    c3.metric(f"Best weather · {weather.temp_avg:.0f}°C avg", f"{weather.city}, {weather.month_name}", border=True)

    st.subheader("Score by city and month")

    def grid_of(col):
        return df.pivot(index="city", columns="month", values=col).loc[order]

    score = grid_of("total_score")
    hover = np.dstack([grid_of("temp_avg").values,
                       grid_of("rainy_day_pct").values,
                       grid_of("est_price_sgd").values])

    heat = go.Figure(go.Heatmap(
        z=score.values,
        x=[calendar.month_abbr[m] for m in score.columns],
        y=[f"{c}*" if c == "London" else c for c in order],
        colorscale=BLUES, zmin=0, zmax=100, showscale=False,
        xgap=3, ygap=3,
        text=score.round(0).astype(int).values, texttemplate="%{text}",
        textfont=dict(family=FONT, size=14, color="#ffffff"),
        customdata=hover,
        hovertemplate=("<b>%{y}, %{x}</b><br>Score: %{z:.0f}"
                       "<br>Avg temp: %{customdata[0]:.1f}°C"
                       "<br>Rainy days: %{customdata[1]:.0f}%"
                       "<br>Est. price: S$%{customdata[2]:.0f}/night<extra></extra>"),
    ))
    heat.update_layout(**PLOT_LAYOUT, height=380)
    heat.update_yaxes(autorange="reversed", color=TEXT_2)
    heat.update_xaxes(color=TEXT_2)
    st.plotly_chart(heat, config=CHART_CONFIG)
    st.caption("Hover over a cell for details. * London has no crowd data (not covered by Eurostat).")

    st.subheader("Best month for each city")
    best = (df.loc[df.groupby("city")["total_score"].idxmax()]
              .sort_values("total_score", ascending=False)
              [["city", "month_name", "total_score", "temp_avg", "rainy_day_pct", "est_price_sgd"]])
    st.dataframe(
        best,
        hide_index=True,
        column_config={
            "city": "City",
            "month_name": "Best month",
            "total_score": st.column_config.ProgressColumn("Score", min_value=0, max_value=100, format="%.0f"),
            "temp_avg": st.column_config.NumberColumn("Avg temp", format="%.1f °C"),
            "rainy_day_pct": st.column_config.NumberColumn("Rainy days", format="%.0f%%"),
            "est_price_sgd": st.column_config.NumberColumn("Est. price / night", format="S$%.0f"),
        },
    )


# ---------- Page 2: City explorer ----------
def page_city():
    st.title("City explorer")
    st.markdown("How one city changes through the year, and what drives its score each month.")

    city = st.selectbox("City", list(order))
    cdf = df[df["city"] == city].sort_values("month")
    best_month = cdf.loc[cdf["total_score"].idxmax(), "month_name"]

    left, right = st.columns([3, 2], gap="large")
    with left:
        st.markdown(f"**{city}: score through the year**")
        line = px.line(cdf, x="month_name", y="total_score", markers=True)
        line.update_traces(line=dict(color=BLUE, width=2), marker=dict(size=8),
                           hovertemplate="%{x}: %{y:.0f}<extra></extra>")
        line.update_layout(**PLOT_LAYOUT, height=320)
        line.update_yaxes(range=[0, 100], title="Score", gridcolor=GRID, zeroline=False, color=TEXT_2)
        line.update_xaxes(title=None, showgrid=False, color=TEXT_2)
        st.plotly_chart(line, config=CHART_CONFIG)

    with right:
        month = st.select_slider("Month", options=list(cdf["month_name"]), value=best_month)
        row = cdf[cdf["month_name"] == month].iloc[0]

        m1, m2 = st.columns(2)
        m1.metric("Avg temp", f"{row.temp_avg:.1f}°C", border=True)
        m2.metric("Rainy days", f"{row.rainy_day_pct:.0f}%", border=True)
        m3, m4 = st.columns(2)
        m3.metric("Est. price", f"S${row.est_price_sgd:.0f}/night", border=True)
        m4.metric("Crowds vs avg", "n/a" if pd.isna(row.crowd_index) else f"{row.crowd_index:.2f}×", border=True)

        factors = pd.DataFrame({
            "Factor": list(FACTOR_LABELS.values()),
            "Score": [row[c] for c in FACTOR_LABELS],
        }).dropna()
        bar = px.bar(factors, x="Score", y="Factor", orientation="h", text="Score")
        bar.update_traces(marker_color=BLUE, texttemplate="%{x:.0f}", textposition="outside",
                          textfont=dict(color=TEXT), hovertemplate="%{y}: %{x:.0f}<extra></extra>")
        bar.update_layout(**PLOT_LAYOUT, height=230)
        bar.update_xaxes(range=[0, 115], visible=False)
        bar.update_yaxes(title=None, autorange="reversed", color=TEXT_2)
        st.markdown(f"**Factor scores in {month}** (0–100)")
        st.plotly_chart(bar, config=CHART_CONFIG)


# ---------- Navigation bar ----------
pages = [
    st.Page(page_overview, title="Best time to visit", icon=":material/calendar_month:", default=True),
    st.Page(page_city, title="City explorer", icon=":material/location_city:"),
]
st.navigation(pages, position="top").run()