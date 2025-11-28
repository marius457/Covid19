import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import plotly.express as px   

df = pd.read_csv("WHO-COVID-19-global-table-data.csv")

df = df.rename(columns={
    "Name": "COUNTRY",
    "WHO Region": "REGION",
    "Cases - cumulative total": "CASE_TOTAL",
    "Cases - cumulative total per 100000 population": "CASE_TOTAL_100",
    "Cases - newly reported in last 7 days": "CASE7",
    "Cases - newly reported in last 7 days per 100000 population": "CASE7_100",
    "Cases - newly reported in last 24 hours": "CASE24",
    "Deaths - cumulative total": "DEATH_TOTAL",
    "Deaths - cumulative total per 100000 population": "DEATH_TOTAL_100",
    "Deaths - newly reported in last 7 days": "DEATH7",
    "Deaths - newly reported in last 7 days per 100000 population": "DEATH7_100",
    "Deaths - newly reported in last 24 hours": "DEATH24"
})

num_cols = [
    "CASE_TOTAL", "CASE_TOTAL_100", "CASE7", "CASE7_100", "CASE24",
    "DEATH_TOTAL", "DEATH_TOTAL_100", "DEATH7", "DEATH7_100", "DEATH24"
]

for col in num_cols:
    df[col] = (
        df[col]
        .astype(str)
        .str.replace(",", "", regex=False)
        .str.replace(" ", "", regex=False)
    )
    df[col] = pd.to_numeric(df[col], errors="coerce")

df = df.dropna(subset=["COUNTRY"])


st.set_page_config(
    page_title="COVID-19 Global Dashboard",
    layout="wide"
)

plt.style.use("default")

CUSTOM_BG = "#1E1E2F"
TEXT_COLOR = "#EDEDED"
GRID_COLOR = "#3B3B4F"
CASE_COLOR = "#FACC15"     
DEATH_COLOR = "#F87171"     

def style_axes(ax, title, xlabel=""):
    """Apply the same visual style to all charts."""
    ax.set_facecolor(CUSTOM_BG)
    ax.set_title(title, color=TEXT_COLOR, fontsize=12, pad=10)
    ax.set_xlabel(xlabel, color=TEXT_COLOR)
    ax.tick_params(colors=TEXT_COLOR)
    for spine in ax.spines.values():
        spine.set_color(GRID_COLOR)
    ax.grid(axis="x", color=GRID_COLOR, linestyle="--", alpha=0.4)


st.sidebar.header("Filters")

all_regions = sorted(df["REGION"].dropna().unique().tolist())
selected_regions = st.sidebar.multiselect(
    "Regions to include:",
    options=all_regions,
    default=all_regions
)

top_n = st.sidebar.slider(
    "Countries in TOP ranking:",
    min_value=5,
    max_value=15,
    value=10
)

fdf = df[df["REGION"].isin(selected_regions)].copy()


st.title("COVID-19 Global Overview")
st.markdown(
    "A clean and concise dashboard built from WHO global data, "
    "providing an overview of COVID-19 cases and deaths across countries and regions."
)
st.markdown("---")

CHART_SIZE = (7, 4)


st.subheader("Global Indicators")
k1, k2, k3, k4 = st.columns(4)

with k1:
    st.metric("Total cases", f"{int(df['CASE_TOTAL'].sum()):,}".replace(",", " "))
with k2:
    st.metric("Total deaths", f"{int(df['DEATH_TOTAL'].sum()):,}".replace(",", " "))
with k3:
    st.metric("Cases (last 7 days)", f"{int(df['CASE7'].sum()):,}".replace(",", " "))
with k4:
    st.metric("Deaths (last 7 days)", f"{int(df['DEATH7'].sum()):,}".replace(",", " "))

st.markdown("---")


st.subheader("World Map - Cases (Last 7 Days)")

map_fig = px.choropleth(
    fdf,
    locations="COUNTRY",
    locationmode="country names",
    color="CASE7",
    color_continuous_scale="YlOrRd",
    title="Cases (Last 7 Days) by Country",
)

map_fig.update_layout(
    template=None,   
    paper_bgcolor="white",   
    plot_bgcolor="white",    
    font_color="black",      
    margin=dict(l=0, r=0, t=40, b=0),
    coloraxis_colorbar=dict(
        title="Cases (7 days)"
    )
)

st.plotly_chart(map_fig, use_container_width=True)

st.markdown("---")


top_row = st.columns(2)

# Top countries – cases (7 days)
with top_row[0]:
    st.subheader("Top Countries - Cases (Last 7 Days)")
    top_cases7 = fdf.nlargest(top_n, "CASE7").sort_values("CASE7")

    fig1, ax1 = plt.subplots(figsize=CHART_SIZE)
    fig1.patch.set_facecolor(CUSTOM_BG)
    ax1.barh(top_cases7["COUNTRY"], top_cases7["CASE7"], color=CASE_COLOR)
    style_axes(ax1, "Countries with Most Cases (7 Days)", "Number of cases")
    st.pyplot(fig1, use_container_width=True)

# Top countries – deaths (7 days)
with top_row[1]:
    st.subheader("Top Countries – Deaths (Last 7 Days)")
    top_deaths7 = fdf.nlargest(top_n, "DEATH7").sort_values("DEATH7")

    fig2, ax2 = plt.subplots(figsize=CHART_SIZE)
    fig2.patch.set_facecolor(CUSTOM_BG)
    ax2.barh(top_deaths7["COUNTRY"], top_deaths7["DEATH7"], color=DEATH_COLOR)
    style_axes(ax2, "Countries with Most Deaths (7 Days)", "Number of deaths")
    st.pyplot(fig2, use_container_width=True)

st.markdown("---")


bottom_row = st.columns(2)

reg_tot = (
    fdf.groupby("REGION")[["CASE_TOTAL", "DEATH_TOTAL"]]
    .sum()
    .sort_values("CASE_TOTAL", ascending=False)
)

# Mortality rate by region
with bottom_row[0]:
    st.subheader("Mortality Rate by Region (%)")

    mortality_rate = (reg_tot["DEATH_TOTAL"] / reg_tot["CASE_TOTAL"] * 100).dropna()

    fig_mort, ax_mort = plt.subplots(figsize=CHART_SIZE)
    fig_mort.patch.set_facecolor(CUSTOM_BG)

    ax_mort.bar(mortality_rate.index, mortality_rate.values, color=DEATH_COLOR)
    ax_mort.set_xticklabels(mortality_rate.index, rotation=30, ha="right", color=TEXT_COLOR)

    style_axes(ax_mort, "Mortality Rate (Total deaths / Total cases × 100)", "Mortality rate (%)")
    st.pyplot(fig_mort, use_container_width=True)

# Deaths per 100k by region
with bottom_row[1]:
    st.subheader("Deaths per 100k by Region")

    pop_df = fdf.copy()
    pop_df["EST_POP"] = (
        pop_df["CASE_TOTAL"] * 100_000 / pop_df["CASE_TOTAL_100"]
    )

    pop_df.replace([pd.NA, float("inf"), -float("inf")], pd.NA, inplace=True)
    pop_df = pop_df.dropna(subset=["EST_POP", "DEATH_TOTAL"])

    reg_pop = pop_df.groupby("REGION").agg(
        TOTAL_DEATHS=("DEATH_TOTAL", "sum"),
        TOTAL_POP=("EST_POP", "sum")
    )

    reg_pop["DEATHS_PER_100K"] = reg_pop["TOTAL_DEATHS"] / reg_pop["TOTAL_POP"] * 100_000
    reg_pop = reg_pop.sort_values("DEATHS_PER_100K", ascending=False)

    fig_dp, ax_dp = plt.subplots(figsize=CHART_SIZE)
    fig_dp.patch.set_facecolor(CUSTOM_BG)

    ax_dp.bar(reg_pop.index, reg_pop["DEATHS_PER_100K"], color=DEATH_COLOR)
    ax_dp.set_xticklabels(reg_pop.index, rotation=30, ha="right", color=TEXT_COLOR)

    style_axes(ax_dp, "Deaths per 100k Population (Estimated)", "Deaths per 100k")
    st.pyplot(fig_dp, use_container_width=True)
