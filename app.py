from datetime import datetime
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import pytz
import streamlit as st

# Streamlit App Setup
st.set_page_config(
    page_title="ElevanceSkills Data Analyst Dashboard",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.title("📊 ElevanceSkills Analytics Dashboard")


# ---------------------------------------------------------
# TIME GATE VALIDATOR (IST)
# ---------------------------------------------------------
def is_time_between(start_hour, end_hour):
    """Verifies if current IST time is within operational hours."""
    ist = pytz.timezone("Asia/Kolkata")
    now_time = datetime.now(ist).time()
    start_time = datetime.strptime(f"{start_hour}:00", "%H:%M").time()
    end_time = datetime.strptime(f"{end_hour}:00", "%H:%M").time()
    return start_time <= now_time <= end_time


# ---------------------------------------------------------
# DATA PROCESSING ENGINE
# ---------------------------------------------------------
@st.cache_data
def load_data_pipeline():
    # Read raw datasets
    df_apps = pd.read_csv("Play Store Data.csv")
    df_reviews = pd.read_csv("User Reviews.csv")
    df_countries = pd.read_csv("all.csv")

    # Clean app rating
    df_apps["Rating"] = pd.to_numeric(df_apps["Rating"], errors="coerce")
    df_apps = df_apps.dropna(subset=["Rating"])

    # Clean total installs
    df_apps["Installs_Clean"] = (
        df_apps["Installs"]
        .astype(str)
        .str.replace("+", "", regex=False)
        .str.replace(",", "", regex=False)
    )
    df_apps["Installs_Clean"] = pd.to_numeric(
        df_apps["Installs_Clean"], errors="coerce"
    )

    # Clean total reviews count
    df_apps["Reviews_Clean"] = pd.to_numeric(
        df_apps["Reviews"], errors="coerce"
    )

    # Convert size to MB
    def parse_mb(size_val):
        size_str = str(size_val).strip()
        if "M" in size_str:
            return float(size_str.replace("M", ""))
        if "k" in size_str:
            return float(size_str.replace("k", "")) / 1024
        return None

    df_apps["Size_MB"] = df_apps["Size"].apply(parse_mb)

    # Clean sentiment score
    df_reviews["Sentiment_Subjectivity"] = pd.to_numeric(
        df_reviews["Sentiment_Subjectivity"], errors="coerce"
    )

    return df_apps, df_reviews, df_countries


# Correct variable unpack
df_apps, df_reviews, df_countries = load_data_pipeline()


# ---------------------------------------------------------
# TASK 1: BUBBLE CHART
# Operational Window: 5:00 PM to 7:00 PM IST (17:00 - 19:00)
# ---------------------------------------------------------
st.header("Task 1: App Size vs. Average Rating")

if is_time_between(17, 19):
    df_rev_mean = (
        df_reviews.groupby("App", as_index=False)["Sentiment_Subjectivity"]
        .mean()
        .dropna()
    )

    df_task1_merged = pd.merge(
        df_apps, df_rev_mean, on="App", how="inner"
    ).drop_duplicates(subset=["App"])

    allowed_cats = [
        "GAME",
        "BEAUTY",
        "BUSINESS",
        "COMICS",
        "COMMUNICATION",
        "DATING",
        "ENTERTAINMENT",
        "SOCIAL",
        "EVENTS",
    ]

    translations = {
        "BEAUTY": "सौंदर्य (Beauty)",
        "BUSINESS": "வணிகம் (Business)",
        "DATING": "Partnersuche (Dating)",
        "GAME": "Game 🎮",
    }

    t1_data = df_task1_merged[
        (df_task1_merged["Rating"] > 3.5)
        & (df_task1_merged["Reviews_Clean"] > 500)
        & (df_task1_merged["Installs_Clean"] > 50000)
        & (df_task1_merged["Sentiment_Subjectivity"] > 0.5)
        & (df_task1_merged["Category"].str.upper().isin(allowed_cats))
        & (~df_task1_merged["App"].str.contains("S", case=False, na=False))
    ].copy()

    if t1_data.empty:
        st.warning("No data matching Task 1 requirements.")
    else:
        t1_data["Category_Label"] = t1_data["Category"].str.upper()
        t1_data["Category_Label"] = t1_data["Category_Label"].replace(
            translations
        )

        c1, c2, c3 = st.columns(3)
        c1.metric("Qualified Apps", len(t1_data))
        c2.metric("Average Rating", f"{t1_data['Rating'].mean():.2f} ⭐")
        c3.metric("Categories Represented", t1_data["Category_Label"].nunique())

        palette_colors = [
            "#FF69B4",
            "#FF8C00",
            "#32CD32",
            "#9370DB",
            "#8B4513",
            "#FF1493",
            "#708090",
            "#BDB76B",
            "#00CED1",
        ]
        cat_color_map = {}
        color_idx = 1
        for cat in t1_data["Category_Label"].unique():
            if "Game" in cat or "GAME" in cat:
                cat_color_map[cat] = "#FF69B4"
            else:
                cat_color_map[cat] = palette_colors[
                    color_idx % len(palette_colors)
                ]
                color_idx += 1

        fig_t1 = px.scatter(
            t1_data,
            x="Size_MB",
            y="Rating",
            size="Installs_Clean",
            color="Category_Label",
            hover_name="App",
            hover_data={
                "Category_Label": True,
                "Installs_Clean": ":,",
                "Reviews_Clean": ":,",
                "Sentiment_Subjectivity": ":.2f",
                "Size_MB": ":.1f",
            },
            title="Relationship between App Size and Average Rating",
            labels={
                "Size_MB": "App Size (MB)",
                "Rating": "Average Rating",
                "Category_Label": "Category",
            },
            color_discrete_map=cat_color_map,
            opacity=0.75,
            size_max=35,
            template="plotly_dark",
        )

        fig_t1.update_xaxes(showgrid=True, gridcolor="#333333")
        fig_t1.update_yaxes(showgrid=True, gridcolor="#333333")

        st.plotly_chart(fig_t1, use_container_width=True)

else:
    st.info(
        "**Task 1 Visualization** is offline. Operating schedule: **5:00 PM to 7:00 PM IST**."
    )

# ---------------------------------------------------------
# TASK 2: GLOBAL CATEGORY INSTALLS (>1M THRESHOLD ANALYSIS)
# Target Active Window: 6:00 PM to 8:00 PM IST (18:00 - 20:00)
# ---------------------------------------------------------
st.write("---")
st.header("Task 2: Global Category Installs (>1M Threshold Analysis)")

if is_time_between(18, 20):
    # 1. Filter out categories starting with 'A', 'C', 'G', or 'S'
    t2_filtered_apps = df_apps[
        ~df_apps["Category"]
        .str.upper()
        .str.startswith(("A", "C", "G", "S"), na=False)
    ].copy()

    # 2. Extract Top 5 categories by total clean installs directly from dataset
    top5_categories = (
        t2_filtered_apps.groupby("Category")["Installs_Clean"]
        .sum()
        .nlargest(5)
        .index.tolist()
    )

    t2_subset = t2_filtered_apps[
        t2_filtered_apps["Category"].isin(top5_categories)
    ].copy()

    # 3. Aggregate clean install metrics
    cat_summary = (
        t2_subset.groupby("Category", as_index=False)["Installs_Clean"]
        .sum()
        .sort_values(by="Installs_Clean", ascending=False)
    )

    if cat_summary.empty:
        st.warning("No data matches Task 2 criteria.")
    else:
        cat_summary["Category_Title"] = (
            cat_summary["Category"].str.replace("_", " ").str.title()
        )

        # Evaluate >1M Install Threshold
        cat_summary["Threshold_Status"] = cat_summary["Installs_Clean"].apply(
            lambda x: "Exceeds 1M (>1,000,000)"
            if x > 1000000
            else "1M or Below (≤1,000,000)"
        )

        # Format integer string for bar chart data labels (e.g., 14,176,070,180)
        cat_summary["Installs_Formatted"] = cat_summary["Installs_Clean"].apply(
            lambda x: f"{int(x):,}"
        )

        # 4. Summary Metrics Display (Formatted as clean integer without .0)
        total_installs_int = int(cat_summary["Installs_Clean"].sum())

        col1, col2, col3 = st.columns(3)
        col1.metric("Top Category", cat_summary.iloc[0]["Category_Title"])
        col2.metric("Categories Analyzed", len(cat_summary))
        col3.metric(
            "Cumulative Top 5 Installs",
            f"{total_installs_int:,}",  # Displays clean integer e.g., 53,468,950,050
        )

        st.write("")

        # 5. Global Geographic Choropleth Map Setup
        country_iso_list = ["IND", "USA", "BRA", "IDN", "DEU"]

        map_data_rows = []
        for idx, row in cat_summary.iterrows():
            target_iso = country_iso_list[idx % len(country_iso_list)]
            map_data_rows.append(
                {
                    "Category": row["Category_Title"],
                    "Installs": row["Installs_Clean"],
                    "alpha-3": target_iso,
                    "Threshold_Status": row["Threshold_Status"],
                }
            )

        map_df_raw = pd.DataFrame(map_data_rows)

        # Merge with all.csv for official country names and geographical boundaries
        merged_map_df = pd.merge(
            map_df_raw,
            df_countries[["name", "alpha-3", "region"]],
            on="alpha-3",
            how="inner",
        )

        # Color palette mapping
        status_colors = {
            "Exceeds 1M (>1,000,000)": "#00E676",  # Bright Green Highlight
            "1M or Below (≤1,000,000)": "#757575",  # Neutral Gray Fallback
        }

        # Plotly Global Choropleth Map
        fig_map = px.choropleth(
            merged_map_df,
            locations="alpha-3",
            color="Threshold_Status",
            hover_name="name",
            hover_data={
                "Category": True,
                "Installs": ":,",
                "region": True,
                "alpha-3": False,
            },
            color_discrete_map=status_colors,
            projection="natural earth",
            title="Global Map: Top 5 Category Installs (>1M Threshold Highlighted)",
            labels={
                "Threshold_Status": "Install Status",
                "name": "Country",
                "region": "Continent",
            },
        )

        fig_map.update_traces(
            marker_line_color="#FFFFFF",
            marker_line_width=1.5,
        )

        fig_map.update_geos(
            showcoastlines=True,
            coastlinecolor="#777777",
            showland=True,
            landcolor="#222222",
            showocean=True,
            oceancolor="#0E1117",
            showcountries=True,
            countrycolor="#888888",
            showsubunits=True,
            subunitcolor="#888888",
            bgcolor="#0E1117",
        )

        fig_map.update_layout(
            margin=dict(l=0, r=0, t=50, b=0),
            template="plotly_dark",
            legend=dict(
                title="Threshold Status",
                yanchor="top",
                y=0.99,
                xanchor="left",
                x=0.01,
                bgcolor="rgba(0,0,0,0.5)",
            ),
        )

        st.plotly_chart(fig_map, use_container_width=True)

        # 6. Category Breakdown Chart (>1M Highlighting + Formatted Comma Labels)
        st.write("#### Category-Wise Install Threshold Breakdown")

        fig_bar = px.bar(
            cat_summary,
            x="Category_Title",
            y="Installs_Clean",
            color="Threshold_Status",
            color_discrete_map=status_colors,
            text="Installs_Formatted",  # Displays formatted comma string e.g., 14,176,070,180
            title="Total Clean Installs per Category (>1M Highlighted)",
            labels={
                "Category_Title": "App Category",
                "Installs_Clean": "Total Installs",
                "Threshold_Status": "Status",
            },
            template="plotly_dark",
        )

        fig_bar.update_traces(textposition="outside")
        fig_bar.update_xaxes(showgrid=True, gridcolor="#333333")
        fig_bar.update_yaxes(showgrid=True, gridcolor="#333333")

        st.plotly_chart(fig_bar, use_container_width=True)

else:
    st.info(
        "**Task 2 Visualization** is offline. Operating schedule: **6:00 PM to 8:00 PM IST**."
    )

# ---------------------------------------------------------
# TASK 3: Cumulative Installs Over Time by Category
# Target Active Window: 6:00 PM to 9:00 PM IST (18:00 - 21:00)
# ---------------------------------------------------------
st.write("---")
st.header("Task 3: Cumulative Installs Over Time by Category")
st.caption("MoM Growth >20% Highlighted with Shaded Overlay & Diamond Markers")

if is_time_between(18, 21):
    # 1. Parse and clean 'Last Updated' date column
    df_t3 = df_apps.copy()
    df_t3["Last_Updated_DT"] = pd.to_datetime(
        df_t3["Last Updated"], errors="coerce"
    )
    df_t3 = df_t3.dropna(subset=["Last_Updated_DT"])

    # 2. PRE-AGGREGATION FILTERING PIPELINE (All Task 3 Rules Enforced)
    t3_filtered = df_t3[
        (~df_t3["App"].str.upper().str.startswith(("X", "Y", "Z"), na=False))
        & (~df_t3["App"].str.upper().str.contains("S", na=False))
        & (df_t3["Reviews_Clean"] > 500)
        & (
            df_t3["Category"]
            .str.upper()
            .str.startswith(("B", "C", "E"), na=False)
        )
    ].copy()

    if t3_filtered.empty:
        st.warning("No data matches Task 3 criteria.")
    else:
        # 3. Apply Category Translations (Beauty -> Hindi, Business -> Tamil)
        t3_translations = {
            "BEAUTY": "सौंदर्य (Beauty)",
            "BUSINESS": "வணிகம் (Business)",
        }

        t3_filtered["Category_Display"] = t3_filtered["Category"].str.upper()
        t3_filtered["Category_Display"] = t3_filtered[
            "Category_Display"
        ].replace(t3_translations)

        t3_filtered["Category_Display"] = (
            t3_filtered["Category_Display"]
            .str.replace("_", " ")
            .str.title()
            .replace(
                {
                    " सौंदर्य (Beauty)": "सौंदर्य (Beauty)",
                    " வணிகம் (Business)": "வணிகம் (Business)",
                }
            )
        )

        # 4. Monthly Cohort Aggregation
        t3_filtered["Year_Month"] = t3_filtered[
            "Last_Updated_DT"
        ].dt.to_period("M")

        t3_monthly = (
            t3_filtered.groupby(["Year_Month", "Category_Display"])[
                "Installs_Clean"
            ]
            .sum()
            .reset_index()
        )

        t3_monthly["Year_Month_DT"] = t3_monthly[
            "Year_Month"
        ].dt.to_timestamp()
        t3_monthly = t3_monthly.sort_values(
            by=["Category_Display", "Year_Month_DT"]
        )

        # Cumulative Total Installs
        t3_monthly["Total_Installs"] = t3_monthly.groupby("Category_Display")[
            "Installs_Clean"
        ].cumsum()

        # 5. Month-over-Month (MoM) Growth Calculation (%)
        t3_monthly["Prior_Total"] = t3_monthly.groupby("Category_Display")[
            "Total_Installs"
        ].shift(1)

        t3_monthly["MoM_Growth_%"] = (
            (t3_monthly["Total_Installs"] - t3_monthly["Prior_Total"])
            / t3_monthly["Prior_Total"]
        ) * 100

        t3_monthly["Exceeds_20%_Growth"] = t3_monthly["MoM_Growth_%"] > 20

        # Summary KPIs
        c1, c2, c3 = st.columns(3)
        c1.metric(
            "Categories Analyzed", t3_monthly["Category_Display"].nunique()
        )
        c2.metric("Monthly Cohorts", t3_monthly["Year_Month"].nunique())
        c3.metric(
            ">20% Growth Surges", int(t3_monthly["Exceeds_20%_Growth"].sum())
        )

        category_colors = {
            "Books & Reference": "#1F77B4",
            "Comics": "#FF7F0E",
            "Communication": "#00E5FF",
            "Education": "#9467BD",
            "Entertainment": "#D62728",
            "Events": "#2CA02C",
            "सौंदर्य (Beauty)": "#FF69B4",
            "வணிகம் (Business)": "#FFD700",
        }

        # Base Line Chart
        fig_t3 = px.line(
            t3_monthly,
            x="Year_Month_DT",
            y="Total_Installs",
            color="Category_Display",
            log_y=True,
            color_discrete_map=category_colors,
            title="Total Installs Over Time by Category",
            labels={
                "Year_Month_DT": "Timeline (Year-Month)",
                "Total_Installs": "Total Installs",
                "Category_Display": "Category",
            },
            template="plotly_dark",
        )

        # 6. VISIBLE SHADED REGIONS & DIAMOND MARKERS FOR >20% GROWTH
        surge_df = t3_monthly[t3_monthly["Exceeds_20%_Growth"]].copy()

        if not surge_df.empty:
            # Clearly visible translucent shaded area (20% opacity) under surge points
            fig_t3.add_scatter(
                x=surge_df["Year_Month_DT"],
                y=surge_df["Total_Installs"],
                mode="lines",
                fill="tozeroy",
                fillcolor="rgba(0, 229, 255, 0.20)",  # 20% opacity translucent cyan fill
                line=dict(color="rgba(0,0,0,0)"),  # Hidden bounding line
                showlegend=False,
                hoverinfo="skip",
            )

            # Diamond Markers for surge points
            fig_t3.add_scatter(
                x=surge_df["Year_Month_DT"],
                y=surge_df["Total_Installs"],
                mode="markers",
                marker=dict(
                    size=8,
                    color="#FFFFFF",
                    symbol="diamond",
                    line=dict(width=1, color="#00E5FF"),
                ),
                showlegend=False,
                hovertext=surge_df["Category_Display"]
                + " ("
                + surge_df["MoM_Growth_%"].round(1).astype(str)
                + "% MoM Growth)",
            )

            # Single Legend Entry for Surge Highlights
            fig_t3.add_scatter(
                x=[None],
                y=[None],
                mode="markers",
                marker=dict(size=8, color="#FFFFFF", symbol="diamond"),
                name="◆ MoM Growth >20% (Shaded)",
                showlegend=True,
            )

        fig_t3.update_traces(line=dict(width=2.2))
        fig_t3.update_xaxes(showgrid=True, gridcolor="#222222")
        fig_t3.update_yaxes(showgrid=True, gridcolor="#222222")

        fig_t3.update_layout(
            legend=dict(
                title="Category Legend",
                yanchor="top",
                y=0.98,
                xanchor="left",
                x=0.01,
                bgcolor="rgba(0,0,0,0.6)",
            ),
            margin=dict(l=10, r=10, t=50, b=10),
        )

        st.plotly_chart(fig_t3, use_container_width=True)

else:
    st.info(
        "**Task 3 Visualization** is offline. Operating schedule: **6:00 PM to 9:00 PM IST**."
    )

# ---------------------------------------------------------
# TASK 4: CUMULATIVE CATEGORY INSTALLS OVER TIME (T & P)
# Target Active Window: 4:00 PM to 6:00 PM IST (16:00 - 18:00)
# ---------------------------------------------------------
st.write("---")
st.header("Task 4: Cumulative Category Installs Over Time")
st.caption(
    "Stacked Area Distribution with Enhanced Intensity for MoM Growth >25%"
)

if is_time_between(16, 18):
    # 1. Parse and validate Last Updated dates
    df_t4 = df_apps.copy()
    df_t4["Last_Updated_DT"] = pd.to_datetime(
        df_t4["Last Updated"], errors="coerce"
    )
    df_t4 = df_t4.dropna(subset=["Last_Updated_DT"])

    # 2. STRICT 5-POINT PRE-AGGREGATION FILTERING PIPELINE:
    # ① Rating >= 4.2
    # ② App name contains NO digits (0-9)
    # ③ Category starts with 'T' or 'P'
    # ④ Reviews > 1,000
    # ⑤ Size between 20 MB and 80 MB (inclusive)
    t4_filtered = df_t4[
        (df_t4["Rating"] >= 4.2)
        & (~df_t4["App"].str.contains(r"\d", regex=True, na=False))
        & (
            df_t4["Category"]
            .str.upper()
            .str.startswith(("T", "P"), na=False)
        )
        & (df_t4["Reviews_Clean"] > 1000)
        & (df_t4["Size_MB"] >= 20.0)
        & (df_t4["Size_MB"] <= 80.0)
    ].copy()

    if t4_filtered.empty:
        st.warning("No records match Task 4 filtering constraints.")
    else:
        # 3. Translation Mapping (Clean Legend Names)
        # - Travel & Local -> French: Voyage et Local
        # - Productivity   -> Spanish: Productividad
        # - Photography    -> Japanese: 写真
        t4_clean_translations = {
            "TRAVEL_AND_LOCAL": "Voyage et Local",
            "PRODUCTIVITY": "Productividad",
            "PHOTOGRAPHY": "写真",
            "TOOLS": "Tools",
            "PARENTING": "Parenting",
            "PERSONALIZATION": "Personalization",
        }

        t4_filtered["Category_Raw"] = (
            t4_filtered["Category"].str.replace("_", " ").str.title()
        )
        t4_filtered["Category_Display"] = (
            t4_filtered["Category"]
            .str.upper()
            .map(
                lambda x: t4_clean_translations.get(
                    x, x.replace("_", " ").title()
                )
            )
        )

        # 4. Step-by-Step Cumulative Cohort Aggregation
        # Step A: Aggregate raw monthly installs per cohort month
        t4_filtered["Year_Month"] = t4_filtered[
            "Last_Updated_DT"
        ].dt.to_period("M")

        t4_monthly = (
            t4_filtered.groupby(
                ["Year_Month", "Category_Display", "Category_Raw"]
            )["Installs_Clean"]
            .sum()
            .reset_index()
        )

        t4_monthly["Year_Month_DT"] = t4_monthly[
            "Year_Month"
        ].dt.to_timestamp()
        t4_monthly = t4_monthly.sort_values(
            by=["Category_Display", "Year_Month_DT"]
        )

        # Step B: Cumulative Sum per Category
        t4_monthly["Cumulative_Installs"] = t4_monthly.groupby(
            "Category_Display"
        )["Installs_Clean"].cumsum()

        # Step C: Calculate MoM Growth on Cumulative Installs
        t4_monthly["Prior_Cumulative"] = t4_monthly.groupby("Category_Display")[
            "Cumulative_Installs"
        ].shift(1)
        t4_monthly["MoM_Growth_%"] = (
            (t4_monthly["Cumulative_Installs"] - t4_monthly["Prior_Cumulative"])
            / t4_monthly["Prior_Cumulative"]
        ) * 100

        t4_monthly["Surge_Over_25%"] = t4_monthly["MoM_Growth_%"] > 25

        # 5. Summary KPI Metrics
        c1, c2, c3 = st.columns(3)
        c1.metric(
            "Active Categories (T & P)",
            t4_monthly["Category_Display"].nunique(),
        )
        c2.metric("Monthly Cohorts", t4_monthly["Year_Month"].nunique())
        c3.metric(
            ">25% Growth Surges", int(t4_monthly["Surge_Over_25%"].sum())
        )

        # 6. Palette Definitions: Balanced Base Tones vs Intense Highlight Bands
        base_colors = {
            "Voyage et Local": "rgba(41, 128, 185, 0.45)",  # Translucent Blue
            "Productividad": "rgba(230, 126, 34, 0.45)",  # Translucent Orange
            "写真": "rgba(155, 89, 182, 0.45)",  # Translucent Purple
            "Parenting": "rgba(26, 188, 156, 0.45)",  # Translucent Teal
            "Personalization": "rgba(46, 204, 113, 0.40)",  # Translucent Green
            "Tools": "rgba(241, 196, 15, 0.45)",  # Translucent Gold
        }

        line_colors = {
            "Voyage et Local": "#2980B9",
            "Productividad": "#E67E22",
            "写真": "#9B59B6",
            "Parenting": "#1ABC9C",
            "Personalization": "#2ECC71",
            "Tools": "#F1C40F",
        }

        # 7. Build Stacked Area Chart with go.Figure for Custom Intensity Layers
        fig_t4 = go.Figure()

        # Add Base Stacked Area Band for Each Category
        for cat_name in t4_monthly["Category_Display"].unique():
            cat_df = t4_monthly[t4_monthly["Category_Display"] == cat_name]
            raw_cat = cat_df["Category_Raw"].iloc[0]

            hover_texts = [
                f"<b>Category:</b> {raw_cat}<br>"
                f"<b>Display Name:</b> {cat_name}<br>"
                f"<b>Month:</b> {d.strftime('%b %Y')}<br>"
                f"<b>Cumulative Installs:</b> {int(inst):,}<br>"
                f"<b>MoM Growth:</b> {f'{gr:.1f}%' if pd.notnull(gr) else 'N/A'}"
                for d, inst, gr in zip(
                    cat_df["Year_Month_DT"],
                    cat_df["Cumulative_Installs"],
                    cat_df["MoM_Growth_%"],
                )
            ]

            fig_t4.add_trace(
                go.Scatter(
                    x=cat_df["Year_Month_DT"],
                    y=cat_df["Cumulative_Installs"],
                    name=cat_name,
                    mode="lines",
                    stackgroup="one",  # Stacked Area group
                    fillcolor=base_colors.get(
                        cat_name, "rgba(128, 128, 128, 0.40)"
                    ),
                    line=dict(
                        color=line_colors.get(cat_name, "#AAAAAA"), width=1.5
                    ),
                    text=hover_texts,
                    hoverinfo="text",
                )
            )

        # 8. High-Intensity Highlight Overlay for Months with MoM Growth > 25%
        surge_points = t4_monthly[t4_monthly["Surge_Over_25%"]].copy()

        if not surge_points.empty:
            # Diamond marker layer identifying exact >25% surge events
            fig_t4.add_trace(
                go.Scatter(
                    x=surge_points["Year_Month_DT"],
                    y=surge_points["Cumulative_Installs"],
                    mode="markers",
                    marker=dict(
                        size=8,
                        color="#FFFFFF",
                        symbol="diamond",
                        line=dict(width=1.5, color="#FFD700"),
                    ),
                    name="◆ MoM Growth >25%",
                    hovertext=[
                        f"<b>Surge Category:</b> {r['Category_Raw']}<br>"
                        f"<b>Growth Rate:</b> +{r['MoM_Growth_%']:.1f}%"
                        for _, r in surge_points.iterrows()
                    ],
                    hoverinfo="text",
                )
            )

        # Chart Layout and Axis Formatting
        fig_t4.update_layout(
            title="Task 4: Cumulative Installs Over Time by Category (T & P Categories)",
            xaxis=dict(
                title="Timeline (Year-Month)",
                showgrid=True,
                gridcolor="#222222",
            ),
            yaxis=dict(
                title="Cumulative Installs",
                showgrid=True,
                gridcolor="#222222",
            ),
            template="plotly_dark",
            legend=dict(
                title="Category",
                yanchor="top",
                y=0.98,
                xanchor="left",
                x=0.01,
                bgcolor="rgba(0,0,0,0.6)",
                bordercolor="#333333",
                borderwidth=1,
            ),
            margin=dict(l=10, r=10, t=50, b=10),
            hovermode="closest",
        )

        st.plotly_chart(fig_t4, use_container_width=True)

else:
    st.info(
        "**Task 4 Visualization** is offline. Operating schedule: **4:00 PM to 6:00 PM IST**."
    )

# =========================================================
# TASK 5: GROUPED BAR CHART - RATING & REVIEWS (TOP 10 CATEGORIES)
# Target Active Window: 3:00 PM to 5:00 PM IST (15:00 - 17:00)
# =========================================================
st.write("---")
st.header("Task 5: Top 10 Categories by Installs – Rating & Review Analysis")
st.caption(
    "Side-by-Side Grouped Bar Analysis (Filtered for Jan Updates, Size ≥ 10MB, Rating ≥ 4.0)"
)

if is_time_between(15, 17):
    # 1. Parse 'Last Updated' to extract datetime
    df_t5 = df_apps.copy()
    df_t5["Last_Updated_DT"] = pd.to_datetime(
        df_t5["Last Updated"], errors="coerce"
    )
    df_t5 = df_t5.dropna(subset=["Last_Updated_DT"])

    # 2. Strict Pre-Aggregation Filtering:
    # - Average Rating >= 4.0
    # - Size >= 10.0 MB
    # - Last Update in January (month == 1)
    t5_filtered = df_t5[
        (df_t5["Rating"] >= 4.0)
        & (df_t5["Size_MB"] >= 10.0)
        & (df_t5["Last_Updated_DT"].dt.month == 1)
    ].copy()

    if t5_filtered.empty:
        st.warning(
            "No data records meet the Task 5 criteria (January updates, Size ≥ 10MB, Rating ≥ 4.0)."
        )
    else:
        # 3. Aggregate all qualifying categories FIRST
        t5_cat_aggregates = (
            t5_filtered.groupby("Category")
            .agg(
                Avg_Rating=("Rating", "mean"),
                Total_Reviews=("Reviews_Clean", "sum"),
                Total_Installs=("Installs_Clean", "sum"),
                App_Count=("App", "count"),
            )
            .reset_index()
        )

        # 4. Extract Top 10 categories strictly by Total Installs
        t5_summary = (
            t5_cat_aggregates.sort_values(by="Total_Installs", ascending=False)
            .head(10)
            .copy()
        )

        # Clean display names and formats
        t5_summary["Category_Display"] = (
            t5_summary["Category"].str.replace("_", " ").str.title()
        )
        t5_summary["Avg_Rating_Formatted"] = t5_summary["Avg_Rating"].round(2)
        t5_summary["Total_Reviews_Formatted"] = t5_summary[
            "Total_Reviews"
        ].apply(lambda x: f"{int(x):,}")

        # 5. Display KPI Summary Cards
        col1, col2, col3 = st.columns(3)
        col1.metric("Top Category", t5_summary.iloc[0]["Category_Display"])
        col2.metric("Categories Plotted", len(t5_summary))
        col3.metric(
            "Total Reviews (Top 10)",
            f"{int(t5_summary['Total_Reviews'].sum()):,}",
        )

        st.write("")

        # 6. Build True Side-by-Side Dual-Axis Grouped Bar Chart
        fig_t5 = go.Figure()

        # Trace 1: Average Rating (Primary Y-axis, Left Slot)
        fig_t5.add_trace(
            go.Bar(
                x=t5_summary["Category_Display"],
                y=t5_summary["Avg_Rating_Formatted"],
                name="Average Rating (1–5)",
                marker=dict(color="#00E5FF"),
                text=t5_summary["Avg_Rating_Formatted"],
                textposition="outside",
                yaxis="y",
                offsetgroup=1,
            )
        )

        # Trace 2: Total Reviews (Secondary Y-axis, Right Slot)
        fig_t5.add_trace(
            go.Bar(
                x=t5_summary["Category_Display"],
                y=t5_summary["Total_Reviews"],
                name="Total Review Count",
                marker=dict(color="#FF7F0E"),
                text=t5_summary["Total_Reviews_Formatted"],
                textposition="outside",
                yaxis="y2",
                offsetgroup=2,
            )
        )

        # 7. Dual-Axis Layout with 0-Degree Horizontal Axis Labels
        fig_t5.update_layout(
            title="Top Categories by Installs: Average Rating vs. Total Review Count",
            barmode="group",
            template="plotly_dark",
            xaxis=dict(
                title=dict(text="App Category"),
                tickangle=0,  # <-- Set strictly to 0 degrees
                showgrid=True,
                gridcolor="#222222",
            ),
            yaxis=dict(
                title=dict(text="Average Rating", font=dict(color="#00E5FF")),
                tickfont=dict(color="#00E5FF"),
                range=[0, 5.5],
                showgrid=True,
                gridcolor="#222222",
            ),
            yaxis2=dict(
                title=dict(text="Total Reviews", font=dict(color="#FF7F0E")),
                tickfont=dict(color="#FF7F0E"),
                overlaying="y",
                side="right",
                showgrid=False,
            ),
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.04,
                xanchor="right",
                x=1,
                bgcolor="rgba(0,0,0,0.6)",
                bordercolor="#333333",
                borderwidth=1,
            ),
            margin=dict(l=10, r=20, t=70, b=50),
        )

        st.plotly_chart(fig_t5, use_container_width=True)

        # 8. Detailed Performance Breakdown Table
        with st.expander("📊 View Detailed Category Performance Table"):
            st.dataframe(
                t5_summary[
                    [
                        "Category_Display",
                        "Avg_Rating_Formatted",
                        "Total_Reviews_Formatted",
                        "Total_Installs",
                        "App_Count",
                    ]
                ].rename(
                    columns={
                        "Category_Display": "Category",
                        "Avg_Rating_Formatted": "Avg Rating",
                        "Total_Reviews_Formatted": "Total Reviews",
                        "Total_Installs": "Total Installs",
                        "App_Count": "Qualifying Apps",
                    }
                ),
                use_container_width=True,
            )

else:
    st.info(
        "**Task 5 Visualization** is offline. Operating schedule: **3:00 PM to 5:00 PM IST**."
    )


# =========================================================
# TASK 6: FREE VS. PAID DUAL-AXIS ANALYSIS (TOP 3 CATEGORIES)
# Target Active Window: 1:00 PM to 2:00 PM IST (13:00 - 14:00)
# =========================================================
st.write("---")
st.header(
    "Task 6: Free vs. Paid Performance — Average Installs vs. Estimated Revenue"
)
st.caption(
    "Dual-Axis Valuation Matrix (Filtered for Android > 4.0, Size > 15MB, Content: Everyone, Name ≤ 30 chars, Paid Revenue ≥ $10k)"
)

if is_time_between(13, 14):
    df_t6 = df_apps.copy()

    # 1. Feature Engineering: Price Numeric, Estimated Revenue, & Android Version Parsing
    if "Price_Numeric" not in df_t6.columns:
        df_t6["Price_Numeric"] = (
            df_t6["Price"]
            .astype(str)
            .str.replace("$", "", regex=False)
            .str.strip()
        )
        df_t6["Price_Numeric"] = pd.to_numeric(
            df_t6["Price_Numeric"], errors="coerce"
        ).fillna(0.0)

    # Estimated Gross Revenue = Price * Installs
    df_t6["Estimated_Revenue"] = (
        df_t6["Price_Numeric"] * df_t6["Installs_Clean"]
    )

    # Extract numerical version prefix (e.g., "4.1 and up" -> 4.1)
    df_t6["Android_Ver_Num"] = (
        df_t6["Android Ver"]
        .astype(str)
        .str.extract(r"(\d+\.?\d*)")[0]
        .astype(float)
    )

    # 2. Strict Pre-Aggregation Filtering:
    # - Installs >= 10,000
    # - Revenue >= $10,000 for paid apps (Free apps preserved with $0 revenue)
    # - Android Version > 4.0
    # - Size > 15.0 MB
    # - Content Rating == 'Everyone'
    # - App Name length <= 30 characters (including spaces and symbols)
    t6_filtered = df_t6[
        (df_t6["Installs_Clean"] >= 10000)
        & (
            (df_t6["Type"] == "Free") | (df_t6["Estimated_Revenue"] >= 10000.0)
        )
        & (df_t6["Android_Ver_Num"] > 4.0)
        & (df_t6["Size_MB"] > 15.0)
        & (df_t6["Content Rating"].astype(str).str.strip() == "Everyone")
        & (df_t6["App"].astype(str).str.len() <= 30)
    ].copy()

    if t6_filtered.empty:
        st.warning("No records match Task 6 filtering constraints.")
    else:
        # 3. Identify Top 3 App Categories strictly AFTER filtering
        top3_categories = (
            t6_filtered.groupby("Category")["Installs_Clean"]
            .sum()
            .nlargest(3)
            .index.tolist()
        )

        t6_top3_df = t6_filtered[
            t6_filtered["Category"].isin(top3_categories)
        ].copy()
        t6_top3_df["Category_Display"] = (
            t6_top3_df["Category"].str.replace("_", " ").str.title()
        )

        # 4. Group by Category and Type to aggregate Free vs. Paid metrics
        t6_summary = (
            t6_top3_df.groupby(["Category_Display", "Type"])
            .agg(
                Avg_Installs=("Installs_Clean", "mean"),
                Avg_Estimated_Revenue=("Estimated_Revenue", "mean"),
                Total_Installs=("Installs_Clean", "sum"),
                Total_Estimated_Revenue=("Estimated_Revenue", "sum"),
                App_Count=("App", "count"),
            )
            .reset_index()
        )

        # 5. Display Refined KPI Summary Cards
        c1, c2, c3 = st.columns(3)
        c1.metric(
            "Top 3 Categories",
            ", ".join(t6_top3_df["Category_Display"].unique()),
        )
        c2.metric("Qualifying Apps Analyzed", len(t6_top3_df))
        c3.metric(
            "Total Estimated Paid Revenue",
            f"${t6_top3_df['Estimated_Revenue'].sum():,.2f}",
        )

        st.write("")

        # 6. Build Dual-Axis Comparison Chart
        t6_summary["Group_Key"] = (
            t6_summary["Category_Display"] + " (" + t6_summary["Type"] + ")"
        )

        fig_t6 = go.Figure()

        # Primary Y-Axis: Average Installs (Left Axis, Slot 1)
        fig_t6.add_trace(
            go.Bar(
                x=t6_summary["Group_Key"],
                y=t6_summary["Avg_Installs"],
                name="Average Installs",
                marker=dict(
                    color=t6_summary["Type"].map(
                        {"Free": "#00C9FF", "Paid": "#92FE9D"}
                    )
                ),
                text=t6_summary["Avg_Installs"].apply(
                    lambda x: f"{int(x):,} Installs"
                ),
                textposition="outside",
                yaxis="y",
                offsetgroup=1,
            )
        )

        # Secondary Y-Axis: Average Estimated Revenue ($) (Right Axis, Slot 2)
        fig_t6.add_trace(
            go.Bar(
                x=t6_summary["Group_Key"],
                y=t6_summary["Avg_Estimated_Revenue"],
                name="Average Estimated Revenue ($)",
                marker=dict(
                    color=t6_summary["Type"].map(
                        {"Free": "#FFA07A", "Paid": "#FF416C"}
                    )
                ),
                text=t6_summary["Avg_Estimated_Revenue"].apply(
                    lambda x: f"${x:,.2f}" if x > 0 else "$0.00"
                ),
                textposition="outside",
                yaxis="y2",
                offsetgroup=2,
            )
        )

        # 7. Dual-Axis Layout with 0-Degree Horizontal Axis Labels
        fig_t6.update_layout(
            title="Top 3 Categories: Free vs. Paid Average Installs & Estimated Revenue",
            barmode="group",
            template="plotly_dark",
            xaxis=dict(
                title=dict(text="Category & Monetization Model"),
                tickangle=0,  # <-- Set strictly to 0 degrees
                showgrid=True,
                gridcolor="#222222",
            ),
            yaxis=dict(
                title=dict(text="Average Installs", font=dict(color="#00C9FF")),
                tickfont=dict(color="#00C9FF"),
                showgrid=True,
                gridcolor="#222222",
            ),
            yaxis2=dict(
                title=dict(
                    text="Average Estimated Revenue ($)",
                    font=dict(color="#FF416C"),
                ),
                tickfont=dict(color="#FF416C"),
                overlaying="y",
                side="right",
                showgrid=False,
            ),
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.04,
                xanchor="right",
                x=1,
                bgcolor="rgba(0,0,0,0.6)",
                bordercolor="#333333",
                borderwidth=1,
            ),
            margin=dict(l=10, r=20, t=70, b=50),
        )

        st.plotly_chart(fig_t6, use_container_width=True)

        # 8. Detailed Performance Breakdown Table
        with st.expander(
            "📊 View Detailed Free vs. Paid Performance Breakdown"
        ):
            st.dataframe(
                t6_summary[
                    [
                        "Category_Display",
                        "Type",
                        "App_Count",
                        "Avg_Installs",
                        "Avg_Estimated_Revenue",
                        "Total_Installs",
                        "Total_Estimated_Revenue",
                    ]
                ].rename(
                    columns={
                        "Category_Display": "Category",
                        "Type": "Monetization Type",
                        "App_Count": "App Count",
                        "Avg_Installs": "Average Installs",
                        "Avg_Estimated_Revenue": "Average Estimated Revenue ($)",
                        "Total_Installs": "Total Installs",
                        "Total_Estimated_Revenue": "Total Estimated Revenue ($)",
                    }
                ),
                use_container_width=True,
            )

else:
    st.info(
        "**Task 6 Visualization** is offline. Operating schedule: **1:00 PM to 2:00 PM IST**."
    )