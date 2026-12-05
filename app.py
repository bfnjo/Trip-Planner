import calendar
import pandas as pd
import plotly.express as px
import streamlit as st

from config import CLEAN_DIR, WEIGHTS, IDEAL_TEMP
from scoring import temp_score, total_score

st.set_page_config(page_title="Best Time to Visit Europe", layout="wide")


@st.cache_data
def load_scores():
    return pd.read_csv(CLEAN_DIR / "scores.csv")


df = load_scores()

# ---------- Sidebar with user preferences ----------
with st.sidebar:
    st.header("What matters to you?")
    ideal = st.slider("Ideal average temperature (°C)", 10, 28, IDEAL_TEMP)
    st.caption("How much should each factor count? (0 = ignore)")
    weights = {
        "temp_score":  st.slider("Temperature", 0, 10, 6),
        "rain_score":  st.slider("Avoiding rain", 0, 10, 4),
        "price_score": st.slider("Low prices", 0, 10, 5),
        "crowd_score": st.slider("Avoiding crowds", 0, 10, 4),
        "fx_score":    st.slider("Exchange rate", 0, 10, 1),
    }

if sum(weights.values()) == 0:
    st.warning("Set at least one slider above 0.")
    st.stop()

# ---------- Rescore with the user's settings ----------
df["temp_score"] = temp_score(df["temp_avg"], ideal)
df["total_score"] = total_score(df, weights)

# ---------- Page ----------
st.title("Best time to visit Europe")
st.caption("Move the sliders on the left and the scores update instantly.")

grid = df.pivot(index="city", columns="month", values="total_score")
grid = grid.loc[grid.max(axis=1).sort_values(ascending=False).index]
grid.columns = [calendar.month_abbr[m] for m in grid.columns]

fig = px.imshow(
    grid,
    text_auto=".0f",
    aspect="auto",
    color_continuous_scale=["#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"],
    labels={"x": "Month", "y": "", "color": "Score"},
)
fig.update_traces(xgap=2, ygap=2,
                  hovertemplate="%{y}, %{x}: %{z:.0f}<extra></extra>")
st.plotly_chart(fig)

st.subheader("Best month for each city")
best = df.loc[df.groupby("city")["total_score"].idxmax(),
              ["city", "month_name", "total_score", "temp_avg",
               "rainy_day_pct", "est_price_sgd"]]
st.dataframe(best.sort_values("total_score", ascending=False), hide_index=True)

st.caption("London has no crowd data (not covered by Eurostat); its score uses the other factors. "
           "Scores are relative to these six cities.")