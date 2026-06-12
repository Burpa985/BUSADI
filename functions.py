import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import ast

NAVY = "#002147"
GOLD = "#FFD100"
LIGHT_BLUE = "#4a7fc1"

MONTH_ORDER = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December"
]

COUNTRY_COORDS = {
    "Singapore": (1.3521, 103.8198),
    "Hong Kong": (22.3193, 114.1694),
    "Vietnam": (14.0583, 108.2772),
    "China": (35.8617, 104.1954),
    "Indonesia": (-0.7893, 113.9213),
    "Malaysia": (4.2105, 101.9758),
    "Thailand": (15.8700, 100.9925),
    "Germany": (51.1657, 10.4515),
    "Canada": (56.1304, -106.3468),
    "Taiwan (China)": (23.6978, 120.9605),
    "Taiwan": (23.6978, 120.9605),
    "Australia": (-25.2744, 133.7751),
    "Chile": (-35.6751, -71.5430),
    "South Korea": (35.9078, 127.7669),
    "Japan": (36.2048, 138.2529),
    "India": (20.5937, 78.9629),
    "United Kingdom": (55.3781, -3.4360),
    "United States": (37.0902, -95.7129),
}


def parse_category(val):
    """Extract first category from JSON list string like '[\"Partner Meetings/Events\"]'"""
    try:
        parsed = ast.literal_eval(val)
        if isinstance(parsed, list) and len(parsed) > 0:
            return parsed[0].strip()
    except Exception:
        pass
    return str(val).strip()


def load_data(path_2025: str, path_2026: str) -> pd.DataFrame:
    df25 = pd.read_csv(path_2025)
    df26 = pd.read_csv(path_2026)

    # Standardise 2025 columns to match 2026
    df25 = df25.rename(columns={
        "Purpose": "Event Name",
        "START DATE": "Start Date",
        "END DATE": "End Date",
        "COUNTRY ": "Country",      # note trailing space
        "CITY": "City",
        "Partner Name": "Partner Name",
        "In Country or Overseas": "Local/Overseas",
        "Category": "Category",
        "Notes": "Notes",
        "Event ID": "Event ID",
    })

    df26 = df26.rename(columns={
        "Australia or Overseas": "Local/Overseas",
        "Country": "Country",
    })

    # Add year
    df25["Year"] = 2025
    df26["Year"] = 2026

    # Normalise Local/Overseas values
    df25["Local/Overseas"] = df25["Local/Overseas"].str.strip().replace({"In Country": "Local"})
    df26["Local/Overseas"] = df26["Local/Overseas"].str.strip().replace({"Australia": "Local"})

    # Combine
    df = pd.concat([df25, df26], ignore_index=True)

    # Clean country
    df["Country"] = df["Country"].str.strip()

    # Parse category — take first item from list
    df["Category"] = df["Category"].apply(parse_category)

    # Standardise category names across years
    df["Category"] = df["Category"].replace({
        "Industry Partnership": "Industry Partnerships",
    })

    # Parse dates — dayfirst=True handles DD/MM/YYYY format correctly
    df["Start Date"] = pd.to_datetime(df["Start Date"], errors="coerce", dayfirst=True)
    df["Month"] = df["Start Date"].dt.month
    df["Month Name"] = df["Start Date"].dt.strftime("%B")

    return df


def kpi_metrics(df: pd.DataFrame) -> dict:
    events_2025 = int((df["Year"] == 2025).sum())
    events_2026 = int((df["Year"] == 2026).sum())
    countries = int(df["Country"].nunique())
    partners = int(df["Partner Name"].nunique()) if "Partner Name" in df.columns else 0
    return {
        "events_2025": events_2025,
        "events_2026": events_2026,
        "countries": countries,
        "partners": partners,
    }


def chart_stacked_country(df: pd.DataFrame) -> go.Figure:
    grouped = (
        df.groupby(["Country", "Local/Overseas"])
        .size()
        .reset_index(name="Count")
    )
    total = grouped.groupby("Country")["Count"].sum().sort_values(ascending=False)
    country_order = total.index.tolist()

    color_map = {"Local": NAVY, "Overseas": GOLD}

    fig = px.bar(
        grouped,
        x="Country",
        y="Count",
        color="Local/Overseas",
        color_discrete_map=color_map,
        category_orders={"Country": country_order},
        labels={"Count": "Number of Events", "Local/Overseas": ""},
    )
    fig.update_layout(
        plot_bgcolor="white",
        paper_bgcolor="white",
        font_color="#000000",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(color="#000000")),
        margin=dict(t=40, b=40, l=40, r=20),
        height=300,
    )
    fig.update_xaxes(tickangle=-30, tickfont=dict(color="#000000"), title_font=dict(color="#000000"))
    fig.update_yaxes(tickfont=dict(color="#000000"), title_font=dict(color="#000000"))
    return fig


def chart_donut_category(df: pd.DataFrame) -> go.Figure:
    counts = df["Category"].value_counts().reset_index()
    counts.columns = ["Category", "Count"]

    total = counts["Count"].sum()
    counts["Pct"] = counts["Count"] / total * 100

    main = counts[counts["Pct"] >= 5].copy()
    other_sum = counts[counts["Pct"] < 5]["Count"].sum()
    if other_sum > 0:
        other_row = pd.DataFrame([{"Category": "Other", "Count": other_sum, "Pct": other_sum / total * 100}])
        main = pd.concat([main, other_row], ignore_index=True)

    colors = [NAVY, GOLD, LIGHT_BLUE, "#7da4d4", "#b3c9e8", "#888888"]
    slice_colors = colors[:len(main)]

    # Text color — white on dark slices, black on light slices
    text_colors = []
    dark_slices = [NAVY, "#888888"]
    for c in slice_colors:
        text_colors.append("white" if c in dark_slices else "black")

    fig = go.Figure(go.Pie(
        labels=main["Category"],
        values=main["Count"],
        hole=0.5,
        marker=dict(colors=slice_colors),
        textinfo="percent",
        hoverinfo="label+value",
        textposition="outside",
        outsidetextfont=dict(color="black", size=12),
        sort=False,
    ))
    fig.update_layout(
        plot_bgcolor="white",
        paper_bgcolor="white",
        font_color="#000000",
        legend=dict(font=dict(size=11, color="#000000")),
        margin=dict(t=20, b=20, l=20, r=20),
        height=300,
    )
    fig.update_traces(textfont=dict(color="#000000"))
    return fig


def chart_events_by_month(df: pd.DataFrame) -> go.Figure:
    grouped = (
        df.groupby(["Month Name", "Month", "Year"])
        .size()
        .reset_index(name="Count")
    )

    all_months = pd.DataFrame({"Month Name": MONTH_ORDER, "Month": range(1, 13)})
    years = [2025, 2026]
    full_index = all_months.assign(key=1).merge(
        pd.DataFrame({"Year": years, "key": 1}), on="key"
    ).drop("key", axis=1)
    grouped = full_index.merge(grouped, on=["Month Name", "Month", "Year"], how="left").fillna(0)
    grouped["Count"] = grouped["Count"].astype(int)

    color_map = {2025: NAVY, 2026: "#C0392B"}

    fig = go.Figure()
    for year in years:
        data = grouped[grouped["Year"] == year]
        fig.add_trace(go.Bar(
            name=str(year),
            x=data["Month Name"],
            y=data["Count"],
            marker_color=color_map[year],
        ))

    fig.update_layout(
        barmode="group",
        plot_bgcolor="white",
        paper_bgcolor="white",
        font_color="#000000",
        xaxis=dict(categoryorder="array", categoryarray=MONTH_ORDER, tickangle=-30,
                   tickfont=dict(color="#000000"), title_font=dict(color="#000000")),
        yaxis=dict(title="Number of Events", tickfont=dict(color="#000000"), title_font=dict(color="#000000")),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(color="#000000")),
        margin=dict(t=40, b=60, l=40, r=20),
        height=400,
    )
    return fig


def chart_heatmap(df: pd.DataFrame) -> go.Figure:
    country_counts = df["Country"].value_counts().reset_index()
    country_counts.columns = ["Country", "Count"]

    lats, lons, names, counts = [], [], [], []
    for _, row in country_counts.iterrows():
        coords = COUNTRY_COORDS.get(row["Country"])
        if coords:
            lats.append(coords[0])
            lons.append(coords[1])
            names.append(row["Country"])
            counts.append(row["Count"])

    fig = go.Figure(go.Densitymapbox(
        lat=lats,
        lon=lons,
        z=counts,
        radius=40,
        colorscale=[[0, "#b3c9e8"], [0.5, LIGHT_BLUE], [1, NAVY]],
        showscale=False,
        hovertemplate="<b>%{text}</b><br>Events: %{z}<extra></extra>",
        text=names,
    ))
    fig.add_trace(go.Scattermapbox(
        lat=lats,
        lon=lons,
        mode="markers+text",
        marker=dict(size=[8 + c * 3 for c in counts], color=GOLD, sizemin=8),
        text=names,
        textposition="top center",
        textfont=dict(size=11, color=NAVY),
        hovertemplate="<b>%{text}</b><br>Events: %{customdata}<extra></extra>",
        customdata=counts,
    ))
    fig.update_layout(
        mapbox_style="carto-positron",
        mapbox_zoom=1.8,
        mapbox_center={"lat": 20, "lon": 95},
        margin=dict(t=0, b=0, l=0, r=0),
        height=400,
        showlegend=False,
    )
    return fig