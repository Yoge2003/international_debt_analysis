import streamlit as st
import pandas as pd
import plotly.express as px
from sqlalchemy import create_engine
import plotly.graph_objects as go

# -----------------
# Page Configuration
# -----------------
st.set_page_config(
    page_title="International Debt Analytics",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -----------------
# Custom CSS for Premium Look
# -----------------
st.markdown("""
    <style>
    /* Main background */
    .stApp {
        background-color: #0E1117;
    }
    
    /* Hide top header and footer for a cleaner look */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Typography */
    h1, h2, h3, h4, h5, h6 {
        color: #F3F4F6 !important;
        font-family: 'Inter', sans-serif;
        font-weight: 600;
    }
    
    /* KPI Cards */
    .metric-card {
        background: linear-gradient(145deg, #1E222D 0%, #151821 100%);
        border: 1px solid #2D3342;
        border-radius: 12px;
        padding: 24px;
        box-shadow: 0 8px 16px rgba(0,0,0,0.2);
        text-align: center;
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }
    .metric-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 12px 20px rgba(0,0,0,0.4);
        border-color: #4CAF50;
    }
    .metric-title {
        font-size: 0.95rem;
        color: #9CA3AF;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-bottom: 12px;
        font-weight: 500;
    }
    .metric-value {
        font-size: 2.2rem;
        font-weight: 700;
        background: linear-gradient(90deg, #4CAF50, #2E7D32);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    
    /* Tabs styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 24px;
        background-color: transparent;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        white-space: pre-wrap;
        background-color: transparent;
        border-radius: 4px 4px 0px 0px;
        gap: 1px;
        padding-top: 10px;
        padding-bottom: 10px;
        color: #A0AEC0;
        font-weight: 600;
        font-size: 1.05rem;
    }
    .stTabs [aria-selected="true"] {
        color: #FFFFFF;
        border-bottom: 3px solid #4CAF50 !important;
    }
    
    /* Sidebar */
    .css-1d391kg {
        background-color: #111827;
    }
    
    /* Divider */
    hr {
        border-color: #2D3342;
        margin-top: 1.5rem;
        margin-bottom: 1.5rem;
    }
    
    /* Summary Block */
    .summary-block {
        background-color: #1E222D;
        padding: 20px;
        border-radius: 10px;
        border-left: 5px solid #4CAF50;
        margin-bottom: 20px;
    }
    .summary-label {
        color: #9CA3AF;
        margin: 0;
        font-size: 14px;
        text-transform: uppercase;
        font-weight: 600;
    }
    .summary-val {
        color: #FFF;
        margin: 5px 0 0 0;
        font-size: 1.8rem;
        font-weight: 700;
    }
    /* Selectbox Fixes */
    div[data-baseweb="select"] > div {
        background-color: #1E222D !important;
        color: #FFFFFF !important;
        border-color: #4CAF50 !important;
    }
    div[data-baseweb="popover"] ul {
        background-color: #1E222D !important;
    }
    div[data-baseweb="popover"] ul li {
        color: #FFFFFF !important;
    }
    div[data-baseweb="popover"] ul li:hover {
        background-color: #4CAF50 !important;
        color: #FFFFFF !important;
    }
    </style>
""", unsafe_allow_html=True)

# -----------------
# Database Connection & Data Fetching
# -----------------
@st.cache_resource(show_spinner=False)
def init_connection():
    return create_engine('mysql+mysqlconnector://root:root123@localhost/international_debt_db')

try:
    engine = init_connection()
except Exception as e:
    st.error(f"Failed to connect to the database. Ensure MySQL is running. Error: {e}")
    st.stop()

@st.cache_data(show_spinner=False, ttl=3600)
def get_data(query):
    try:
        return pd.read_sql(query, engine)
    except Exception as e:
        st.error(f"Error executing query: {e}")
        return pd.DataFrame()

def format_currency(value):
    if pd.isna(value) or value is None:
        return "$0"
    if value >= 1e12:
        return f"${value/1e12:.2f}T"
    elif value >= 1e9:
        return f"${value/1e9:.2f}B"
    elif value >= 1e6:
        return f"${value/1e6:.2f}M"
    else:
        return f"${value:,.0f}"

# -----------------
# Reusable SQL Subqueries
# -----------------
REAL_COUNTRIES_QUERY = "SELECT country_code FROM countries WHERE region IS NOT NULL AND region != 'None' AND region != 'Unknown'"
DEBT_STOCK_INDICATOR = "External debt stocks, total (DOD, current US$)"

# -----------------
# Sidebar Configuration
# -----------------
with st.sidebar:
    st.markdown("<h2 style='text-align: center;'>🌍 Global Debt Hub</h2>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: #9CA3AF;'>A professional analytics platform for international macroeconomic data.</p>", unsafe_allow_html=True)
    st.markdown("---")
    
    st.markdown("### 🎛️ Navigation Filters")
    # Fetch real countries only
    all_countries_query = f"SELECT DISTINCT country_name FROM debt_data WHERE country_code IN ({REAL_COUNTRIES_QUERY}) ORDER BY country_name"
    df_countries = get_data(all_countries_query)
    countries_list = df_countries['country_name'].tolist() if not df_countries.empty else []
    selected_country = st.selectbox("Select Country for Deep Dive", ["None"] + countries_list, help="Choose a specific country or region to analyze in the Country Deep Dive tab.")
    
    # Fetch years
    years_query = "SELECT DISTINCT year FROM debt_data ORDER BY year DESC"
    df_years = get_data(years_query)
    years_list = ["All Years"] + df_years['year'].astype(str).tolist() if not df_years.empty else ["All Years"]
    selected_year = st.selectbox("Select Year", years_list, help="Filter raw data table by year.")
    
    # Fetch indicators (only actual debt indicators)
    ind_query = "SELECT DISTINCT series_name FROM debt_data WHERE series_name LIKE '%debt%' AND series_name NOT LIKE '%\\%%' ORDER BY series_name"
    df_inds = get_data(ind_query)
    inds_list = ["All Indicators"] + df_inds['series_name'].tolist() if not df_inds.empty else ["All Indicators"]
    selected_indicator = st.selectbox("Select Indicator", inds_list, help="Filter raw data table by indicator.")
    
    st.markdown("---")
    st.markdown("### ℹ️ About")
    st.info("This dashboard visualizes data from the International Debt Statistics database, showcasing borrowing trends, global debt distribution, and country-specific insights over the past decades.")
    
    st.markdown("### 🛠️ Data Source")
    st.caption("Data is pulled directly from a normalized MySQL database optimized for fast analytical queries.")

# -----------------
# Main Header
# -----------------
st.title("International Debt Analytics Dashboard")
st.markdown("<p style='font-size: 1.1rem; color: #D1D5DB;'>Explore macroeconomic debt indicators across nations through structured insights and visualizations.</p>", unsafe_allow_html=True)
st.markdown("---")

# -----------------
# Layout: Tabs
# -----------------
tab1, tab2, tab3, tab4, tab5 = st.tabs(["📊 Executive Summary", "🌐 Global Trends", "🌍 Regional Analysis", "🔍 Country Deep Dive", "💻 SQL Analytics"])

# ==========================================
# TAB 1: EXECUTIVE SUMMARY
# ==========================================
with tab1:
    st.markdown("### 📈 Key Performance Indicators")
    
    # KPI Queries (Only for real countries and specific total debt indicator)
    global_debt_query = f"SELECT SUM(value) as total_debt FROM debt_data WHERE series_name = '{DEBT_STOCK_INDICATOR}' AND country_code IN ({REAL_COUNTRIES_QUERY})"
    total_countries_query = f"SELECT COUNT(DISTINCT country_code) as count FROM debt_data WHERE country_code IN ({REAL_COUNTRIES_QUERY})"
    total_indicators_query = f"SELECT COUNT(DISTINCT series_name) as count FROM debt_data WHERE series_name LIKE '%debt%' AND series_name NOT LIKE '%\\%%'"
    
    df_global = get_data(global_debt_query)
    df_countries_kpi = get_data(total_countries_query)
    df_indicators = get_data(total_indicators_query)
    
    global_debt = df_global.iloc[0,0] if not df_global.empty else 0
    total_countries = df_countries_kpi.iloc[0,0] if not df_countries_kpi.empty else 0
    total_indicators = df_indicators.iloc[0,0] if not df_indicators.empty else 0

    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(f'''
            <div class="metric-card">
                <div class="metric-title">Total External Debt</div>
                <div class="metric-value">{format_currency(global_debt)}</div>
            </div>
        ''', unsafe_allow_html=True)
    with col2:
        st.markdown(f'''
            <div class="metric-card">
                <div class="metric-title">Countries Tracked</div>
                <div class="metric-value">{total_countries}</div>
            </div>
        ''', unsafe_allow_html=True)
    with col3:
        st.markdown(f'''
            <div class="metric-card">
                <div class="metric-title">Debt Indicators</div>
                <div class="metric-value">{total_indicators}</div>
            </div>
        ''', unsafe_allow_html=True)
        
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Top and Bottom Debtors
    col_a, col_b = st.columns(2)
    
    with col_a:
        st.markdown("#### Top 10 Most Indebted Countries")
        st.caption("Based on latest available year total external debt")
        top_countries_query = f"""
        SELECT country_name, value as total_debt 
        FROM debt_data 
        WHERE series_name = '{DEBT_STOCK_INDICATOR}' 
        AND year = (SELECT MAX(year) FROM debt_data)
        AND country_code IN ({REAL_COUNTRIES_QUERY})
        ORDER BY total_debt DESC 
        LIMIT 10
        """
        df_top = get_data(top_countries_query)
        if not df_top.empty:
            df_top = df_top.sort_values(by='total_debt', ascending=True)
            fig_top = px.bar(df_top, x='total_debt', y='country_name', orientation='h',
                             color='total_debt', color_continuous_scale='Reds',
                             text_auto='.2s')
            fig_top.update_layout(
                template="plotly_dark",
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                xaxis_title="Total External Debt (USD)",
                yaxis_title="",
                coloraxis_showscale=False,
                margin=dict(l=0, r=0, t=30, b=0),
                font=dict(color="#D1D5DB")
            )
            st.plotly_chart(fig_top, use_container_width=True)
            
    with col_b:
        st.markdown("#### Top 10 Least Indebted Countries")
        st.caption("Based on latest available year total external debt")
        bottom_countries_query = f"""
        SELECT country_name, value as total_debt 
        FROM debt_data 
        WHERE series_name = '{DEBT_STOCK_INDICATOR}' 
        AND year = (SELECT MAX(year) FROM debt_data)
        AND country_code IN ({REAL_COUNTRIES_QUERY})
        AND value > 0
        ORDER BY total_debt ASC 
        LIMIT 10
        """
        df_bottom = get_data(bottom_countries_query)
        if not df_bottom.empty:
            df_bottom = df_bottom.sort_values(by='total_debt', ascending=False)
            fig_bottom = px.bar(df_bottom, x='total_debt', y='country_name', orientation='h',
                             color='total_debt', color_continuous_scale='Greens_r',
                             text_auto='.2s')
            fig_bottom.update_layout(
                template="plotly_dark",
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                xaxis_title="Total External Debt (USD)",
                yaxis_title="",
                coloraxis_showscale=False,
                margin=dict(l=0, r=0, t=30, b=0),
                font=dict(color="#D1D5DB")
            )
            st.plotly_chart(fig_bottom, use_container_width=True)

    st.markdown("<br>", unsafe_allow_html=True)
    
    col_c, col_d = st.columns(2)
    
    with col_c:
        st.markdown("#### Primary Debt Indicators Contribution")
        st.caption("Distribution across top 5 debt-related indicators globally")
        top_indicators_query = f"""
        SELECT series_name, SUM(value) as total_debt 
        FROM debt_data 
        WHERE series_name LIKE '%debt%' AND series_name NOT LIKE '%\\%%'
        AND country_code IN ({REAL_COUNTRIES_QUERY})
        GROUP BY series_name 
        ORDER BY total_debt DESC 
        LIMIT 5
        """
        df_ind = get_data(top_indicators_query)
        if not df_ind.empty:
            fig_pie = px.pie(df_ind, names='series_name', values='total_debt', 
                             hole=0.6, color_discrete_sequence=px.colors.sequential.Greens_r)
            fig_pie.update_layout(
                template="plotly_dark",
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                margin=dict(l=0, r=0, t=30, b=0),
                legend=dict(orientation="h", yanchor="bottom", y=-0.4, xanchor="center", x=0.5),
                font=dict(color="#D1D5DB")
            )
            fig_pie.add_annotation(text="Top 5<br>Indicators", x=0.5, y=0.5, font_size=16, showarrow=False, font=dict(color="#FFFFFF"))
            fig_pie.update_traces(textposition='inside', textinfo='percent')
            st.plotly_chart(fig_pie, use_container_width=True)
            
    with col_d:
        st.markdown("#### Global Debt Category Classification")
        st.caption("Number of countries by debt size in the latest year")
        debt_category_query = f"""
        SELECT 
            CASE 
                WHEN value > 100000000000 THEN 'High Debt (>100B)'
                WHEN value >= 10000000000 THEN 'Medium Debt (10B - 100B)'
                ELSE 'Low Debt (<10B)'
            END as category,
            COUNT(country_code) as num_countries
        FROM debt_data 
        WHERE series_name = '{DEBT_STOCK_INDICATOR}'
        AND year = (SELECT MAX(year) FROM debt_data)
        AND country_code IN ({REAL_COUNTRIES_QUERY})
        GROUP BY category
        ORDER BY num_countries DESC
        """
        df_category = get_data(debt_category_query)
        if not df_category.empty:
            fig_cat = px.bar(df_category, x='category', y='num_countries', text='num_countries',
                             color='category', color_discrete_sequence=['#4CAF50', '#FFC107', '#EF4444'])
            fig_cat.update_layout(
                template="plotly_dark",
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                xaxis_title="Debt Classification",
                yaxis_title="Number of Countries",
                showlegend=False,
                margin=dict(l=0, r=0, t=30, b=0),
                font=dict(color="#D1D5DB")
            )
            st.plotly_chart(fig_cat, use_container_width=True)

# ==========================================
# TAB 2: GLOBAL TRENDS
# ==========================================
with tab2:
    st.markdown("### 📈 Time-Series Analysis of Global Debt Accumulation")
    
    # Time series query
    yearly_trend_query = f"""
    SELECT year, SUM(value) as total_debt 
    FROM debt_data 
    WHERE series_name = '{DEBT_STOCK_INDICATOR}'
    AND country_code IN ({REAL_COUNTRIES_QUERY})
    GROUP BY year 
    ORDER BY year
    """
    df_yearly = get_data(yearly_trend_query)
    
    if not df_yearly.empty:
        fig_line = px.area(df_yearly, x='year', y='total_debt', 
                           markers=True, color_discrete_sequence=['#4CAF50'])
        
        # Add gradient fill and style lines
        fig_line.update_traces(fillcolor='rgba(76, 175, 80, 0.25)', line=dict(width=3))
        
        fig_line.update_layout(
            template="plotly_dark",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            xaxis_title="Reporting Year",
            yaxis_title="Aggregated Global External Debt (USD)",
            xaxis=dict(dtick=2, showgrid=False, title_font=dict(color="#9CA3AF")),
            yaxis=dict(showgrid=True, gridcolor='#2D3342', title_font=dict(color="#9CA3AF")),
            hovermode="x unified",
            font=dict(color="#D1D5DB"),
            margin=dict(t=20)
        )
        st.plotly_chart(fig_line, use_container_width=True)
    else:
        st.info("No yearly trend data available.")
        
    st.markdown("---")
    st.markdown("### 📊 Top Indicator Trends Over Time")
    st.caption("This visualization maps how the top 5 actual debt indicators have shifted throughout the timeline.")
    
    indicator_trend_query = f"""
    SELECT year, series_name, SUM(value) as total_debt 
    FROM debt_data 
    WHERE series_name IN (
        SELECT series_name FROM (
            SELECT series_name, SUM(value) as t_val 
            FROM debt_data 
            WHERE series_name LIKE '%debt%' AND series_name NOT LIKE '%\\%%'
            AND country_code IN ({REAL_COUNTRIES_QUERY})
            GROUP BY series_name 
            ORDER BY t_val DESC 
            LIMIT 5
        ) as top_ind
    )
    AND country_code IN ({REAL_COUNTRIES_QUERY})
    GROUP BY year, series_name
    ORDER BY year
    """
    df_ind_trend = get_data(indicator_trend_query)
    if not df_ind_trend.empty:
        fig_ind_trend = px.line(df_ind_trend, x='year', y='total_debt', color='series_name',
                                color_discrete_sequence=px.colors.qualitative.Pastel)
        fig_ind_trend.update_layout(
            template="plotly_dark",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            xaxis_title="Year",
            yaxis_title="Amount (USD)",
            xaxis=dict(showgrid=False),
            yaxis=dict(showgrid=True, gridcolor='#2D3342'),
            legend=dict(title="Indicator", orientation="h", y=-0.2),
            font=dict(color="#D1D5DB")
        )
        st.plotly_chart(fig_ind_trend, use_container_width=True)


# ==========================================
# TAB 3: COUNTRY DEEP DIVE
# ==========================================
# ==========================================
# TAB 3: REGIONAL ANALYSIS
# ==========================================
with tab3:
    st.markdown("### 🌍 Regional & Socio-Economic Debt Analysis")
    st.markdown("<p style='color: #9CA3AF;'>Analyze external debt distribution, country averages, income groupings, and reporting structures across global regions.</p>", unsafe_allow_html=True)
    st.markdown("---")
    
    # Row 1: Region-wise Total vs Average Debt per Country
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Region-wise Total External Debt")
        st.caption("Aggregated total external debt stock (USD) by geographic region (Latest Available Year)")
        region_query = f"""
        SELECT 
            c.region, 
            SUM(d.value) AS total_debt
        FROM debt_data d
        JOIN countries c ON d.country_code = c.country_code
        WHERE d.series_name = '{DEBT_STOCK_INDICATOR}'
          AND d.year = (SELECT MAX(year) FROM debt_data)
          AND c.region IS NOT NULL 
          AND c.region != 'None' 
          AND c.region != 'Unknown'
          AND c.region != ''
        GROUP BY c.region
        ORDER BY total_debt DESC
        """
        df_region = get_data(region_query)
        if not df_region.empty:
            fig_region_total = px.bar(
                df_region, 
                x='total_debt', 
                y='region', 
                orientation='h',
                color='total_debt', 
                color_continuous_scale='Blues_r',
                text_auto='.2s'
            )
            fig_region_total.update_layout(
                template="plotly_dark",
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                xaxis_title="Total Debt (USD)",
                yaxis_title="",
                coloraxis_showscale=False,
                margin=dict(l=0, r=0, t=20, b=0),
                font=dict(color="#D1D5DB")
            )
            st.plotly_chart(fig_region_total, use_container_width=True)
            
    with col2:
        st.markdown("#### Average Debt Burden per Country")
        st.caption("Average outstanding external debt stock (USD) per country within each region (Latest Available Year)")
        region_avg_query = f"""
        WITH CountryLatestDebt AS (
            SELECT 
                c.region,
                d.country_code,
                d.value AS latest_debt
            FROM debt_data d
            JOIN countries c ON d.country_code = c.country_code
            WHERE d.series_name = '{DEBT_STOCK_INDICATOR}'
              AND d.year = (SELECT MAX(year) FROM debt_data)
              AND c.region IS NOT NULL AND c.region != 'None' AND c.region != 'Unknown' AND c.region != ''
        )
        SELECT 
            region, 
            AVG(latest_debt) AS avg_debt
        FROM CountryLatestDebt
        GROUP BY region
        ORDER BY avg_debt DESC
        """
        df_region_avg = get_data(region_avg_query)
        if not df_region_avg.empty:
            fig_region_avg = px.bar(
                df_region_avg, 
                x='avg_debt', 
                y='region', 
                orientation='h',
                color='avg_debt', 
                color_continuous_scale='Blues_r',
                text_auto='.2s'
            )
            fig_region_avg.update_layout(
                template="plotly_dark",
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                xaxis_title="Average Debt per Country (USD)",
                yaxis_title="",
                coloraxis_showscale=False,
                margin=dict(l=0, r=0, t=20, b=0),
                font=dict(color="#D1D5DB")
            )
            st.plotly_chart(fig_region_avg, use_container_width=True)

    st.markdown("---")
    
    # Row 2: Income Group Analysis & Reporting Status Analysis
    col3, col4 = st.columns(2)
    
    with col3:
        st.markdown("#### Income Group Debt Analysis")
        st.caption("Aggregated total external debt stock (USD) by country income group classification (Latest Available Year)")
        income_query = f"""
        SELECT 
            c.income_group, 
            SUM(d.value) AS total_debt
        FROM debt_data d
        JOIN countries c ON d.country_code = c.country_code
        WHERE d.series_name = '{DEBT_STOCK_INDICATOR}'
          AND d.year = (SELECT MAX(year) FROM debt_data)
          AND c.region IS NOT NULL 
          AND c.region != 'None' 
          AND c.region != 'Unknown'
          AND c.region != ''
          AND c.income_group IS NOT NULL
          AND c.income_group != 'None'
          AND c.income_group != 'Unknown'
          AND c.income_group != ''
        GROUP BY c.income_group
        ORDER BY total_debt DESC
        """
        df_income = get_data(income_query)
        if not df_income.empty:
            fig_income = px.bar(
                df_income, 
                x='income_group', 
                y='total_debt',
                color='total_debt',
                color_continuous_scale='Greens_r',
                text_auto='.2s'
            )
            fig_income.update_layout(
                template="plotly_dark",
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                xaxis_title="Income Group",
                yaxis_title="Total Debt (USD)",
                coloraxis_showscale=False,
                margin=dict(l=0, r=0, t=20, b=0),
                font=dict(color="#D1D5DB")
            )
            st.plotly_chart(fig_income, use_container_width=True)
            
    with col4:
        st.markdown("#### External Debt Reporting Status Analysis")
        st.caption("Distribution of external debt stocks across reporting statuses (Latest Available Year)")
        reporting_query = f"""
        SELECT 
            c.external_debt_reporting_status, 
            SUM(d.value) AS total_debt
        FROM debt_data d
        JOIN countries c ON d.country_code = c.country_code
        WHERE d.series_name = '{DEBT_STOCK_INDICATOR}'
          AND d.year = (SELECT MAX(year) FROM debt_data)
          AND c.region IS NOT NULL 
          AND c.region != 'None' 
          AND c.region != 'Unknown'
          AND c.region != ''
          AND c.external_debt_reporting_status IS NOT NULL
          AND c.external_debt_reporting_status != 'None'
          AND c.external_debt_reporting_status != ''
        GROUP BY c.external_debt_reporting_status
        ORDER BY total_debt DESC
        """
        df_reporting = get_data(reporting_query)
        if not df_reporting.empty:
            fig_reporting = px.pie(
                df_reporting, 
                names='external_debt_reporting_status', 
                values='total_debt', 
                hole=0.5,
                color_discrete_sequence=px.colors.sequential.Teal_r
            )
            fig_reporting.update_layout(
                template="plotly_dark",
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                margin=dict(l=0, r=0, t=20, b=0),
                legend=dict(orientation="h", yanchor="bottom", y=-0.3, xanchor="center", x=0.5),
                font=dict(color="#D1D5DB")
            )
            fig_reporting.update_traces(textposition='inside', textinfo='percent+label')
            st.plotly_chart(fig_reporting, use_container_width=True)

    st.markdown("---")
    
    # Row 3: Top Country in Each Region
    st.markdown("#### 🏆 Highest Debt-Holding Country by Geographic Region")
    st.caption("Identifies the single most indebted country within each geographic region based on total external debt stock (Latest Available Year)")
    top_country_query = f"""
    WITH RankedCountries AS (
        SELECT 
            c.region,
            d.country_name,
            SUM(d.value) AS total_debt,
            RANK() OVER (PARTITION BY c.region ORDER BY SUM(d.value) DESC) as rnk
        FROM debt_data d
        JOIN countries c ON d.country_code = c.country_code
        WHERE d.series_name = '{DEBT_STOCK_INDICATOR}'
          AND d.year = (SELECT MAX(year) FROM debt_data)
          AND c.region IS NOT NULL 
          AND c.region != 'None' 
          AND c.region != 'Unknown'
          AND c.region != ''
        GROUP BY c.region, d.country_name
    )
    SELECT region as 'Region', country_name as 'Country', total_debt as 'Total Debt (USD)'
    FROM RankedCountries
    WHERE rnk = 1
    ORDER BY total_debt DESC
    """
    df_top_country = get_data(top_country_query)
    if not df_top_country.empty:
        col_t1, col_t2 = st.columns([3, 2])
        
        with col_t1:
            fig_top_c = px.bar(
                df_top_country,
                x='Total Debt (USD)',
                y='Country',
                color='Region',
                orientation='h',
                color_discrete_sequence=px.colors.qualitative.Set2,
                text_auto='.2s'
            )
            fig_top_c.update_layout(
                template="plotly_dark",
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                xaxis_title="Outstanding Debt Stock (USD)",
                yaxis_title="",
                showlegend=True,
                legend=dict(title="Region", orientation="h", y=-0.2),
                margin=dict(l=0, r=0, t=10, b=0),
                font=dict(color="#D1D5DB")
            )
            st.plotly_chart(fig_top_c, use_container_width=True)
            
        with col_t2:
            st.markdown("<br>", unsafe_allow_html=True)
            st.dataframe(
                df_top_country.style.format({'Total Debt (USD)': '${:,.2f}'}),
                use_container_width=True,
                hide_index=True,
                height=250
            )

st.markdown("---")

# ==========================================
# TAB 4: COUNTRY DEEP DIVE
# ==========================================
with tab4:
    if selected_country and selected_country != "None":
        st.markdown(f"### 🔍 Detailed Analysis: <span style='color:#4CAF50;'>{selected_country}</span>", unsafe_allow_html=True)
        
        # Prepare safe string for SQL
        safe_country = selected_country.replace("'", "''")
        
        # Country KPI (Total External Debt)
        country_kpi_query = f"SELECT value as total FROM debt_data WHERE country_name = '{safe_country}' AND series_name = '{DEBT_STOCK_INDICATOR}' AND year = (SELECT MAX(year) FROM debt_data)"
        df_ckpi = get_data(country_kpi_query)
        c_total = df_ckpi.iloc[0,0] if not df_ckpi.empty else 0
        
        country_ind_count_query = f"SELECT COUNT(DISTINCT series_name) as count FROM debt_data WHERE country_name = '{safe_country}' AND series_name LIKE '%debt%' AND series_name NOT LIKE '%\\%%'"
        df_cind_count = get_data(country_ind_count_query)
        c_ind_count = df_cind_count.iloc[0,0] if not df_cind_count.empty else 0

        c1, c2 = st.columns(2)
        with c1:
            st.markdown(f'''
                <div class="summary-block">
                    <p class="summary-label">Total External Debt (Latest Year)</p>
                    <h2 class="summary-val">{format_currency(c_total)}</h2>
                </div>
            ''', unsafe_allow_html=True)
        with c2:
            st.markdown(f'''
                <div class="summary-block" style="border-left-color: #3B82F6;">
                    <p class="summary-label">Debt Indicators Tracked</p>
                    <h2 class="summary-val">{c_ind_count}</h2>
                </div>
            ''', unsafe_allow_html=True)
            
        st.markdown("<br>", unsafe_allow_html=True)
        
        col_c, col_d = st.columns(2)
        
        with col_c:
            st.markdown("#### Historical Trend (Total External Debt)")
            trend_query = f"""
            SELECT year, value as total_debt 
            FROM debt_data 
            WHERE country_name = '{safe_country}' 
            AND series_name = '{DEBT_STOCK_INDICATOR}'
            ORDER BY year
            """
            df_trend = get_data(trend_query)
            
            if not df_trend.empty:
                fig_ctrend = px.bar(df_trend, x='year', y='total_debt', 
                                    color='total_debt', color_continuous_scale='viridis')
                fig_ctrend.update_layout(
                    template="plotly_dark",
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    xaxis_title="Year",
                    yaxis_title="Amount (USD)",
                    coloraxis_showscale=False,
                    xaxis=dict(dtick=2, showgrid=False),
                    yaxis=dict(showgrid=True, gridcolor='#2D3342'),
                    font=dict(color="#D1D5DB"),
                    margin=dict(t=20, b=0)
                )
                st.plotly_chart(fig_ctrend, use_container_width=True)
            else:
                st.warning("No trend data available for this entity.")
                
        with col_d:
            st.markdown("#### Top Debt Indicators Breakdown")
            country_ind_query = f"""
            SELECT series_name, SUM(value) as total_debt 
            FROM debt_data 
            WHERE country_name = '{safe_country}' 
            AND series_name LIKE '%debt%' AND series_name NOT LIKE '%\\%%'
            GROUP BY series_name 
            ORDER BY total_debt DESC 
            LIMIT 5
            """
            df_cind = get_data(country_ind_query)
            if not df_cind.empty:
                df_cind = df_cind.sort_values(by='total_debt', ascending=True)
                fig_cind = px.bar(df_cind, y='series_name', x='total_debt', orientation='h',
                                  color='total_debt', color_continuous_scale='teal')
                fig_cind.update_layout(
                    template="plotly_dark",
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    xaxis_title="Amount (USD)",
                    yaxis_title="",
                    coloraxis_showscale=False,
                    font=dict(color="#D1D5DB"),
                    margin=dict(l=0, r=0, t=20, b=0)
                )
                # Truncate long y-axis labels
                fig_cind.update_yaxes(tickmode='array', ticktext=[t[:35]+'...' if len(t)>35 else t for t in df_cind['series_name']], tickvals=df_cind['series_name'])
                st.plotly_chart(fig_cind, use_container_width=True)
            else:
                st.warning("No indicator data available.")
                
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Data Table
        with st.expander("📄 View Raw Data Table"):
            # Apply Sidebar Filters
            year_filter = f"AND year = {selected_year}" if selected_year != "All Years" else ""
            ind_filter = f"AND series_name = '{selected_indicator}'" if selected_indicator != "All Indicators" else ""
            
            raw_query = f"""
            SELECT year, series_name as 'Indicator', value as 'Value (USD)'
            FROM debt_data 
            WHERE country_name = '{safe_country}' 
            {year_filter}
            {ind_filter}
            ORDER BY year DESC, value DESC
            LIMIT 500
            """
            df_raw = get_data(raw_query)
            if not df_raw.empty:
                st.dataframe(
                    df_raw.style.format({'Value (USD)': '${:,.2f}'}), 
                    use_container_width=True, 
                    hide_index=True,
                    height=400
                )
            else:
                st.info("No records match the selected filters.")
            
    else:
        st.info("👈 Please select a country or region from the sidebar navigation to view detailed analytics.")

# ==========================================
# TAB 5: SQL ANALYTICS
# ==========================================
with tab5:
    st.markdown("### 💻 SQL Analytical Query Engine & Live Insights")
    st.markdown("<p style='color: #9CA3AF;'>Inspect and run all 30 normalized SQL analytical queries from the project database in real-time. Includes visual analytics where valuable.</p>", unsafe_allow_html=True)
    st.markdown("---")
    
    # -----------------
    # Section 1: Basic Queries
    # -----------------
    st.markdown("#### 🟢 Section 1: Basic Queries (10)")
    
    # Q1: Retrieve all distinct country names
    with st.expander("🔍 Query 1: Retrieve Distinct Country Names"):
        q1_sql = """SELECT DISTINCT d.country_name
FROM debt_data d
JOIN countries c ON d.country_code = c.country_code
WHERE c.region IS NOT NULL
ORDER BY d.country_name;"""
        st.code(q1_sql, language='sql')
        df_q1 = get_data(q1_sql)
        if not df_q1.empty:
            st.dataframe(df_q1, use_container_width=True, hide_index=True, height=250)
            
    # Q2: Count the total number of real countries
    with st.expander("🔢 Query 2: Total Number of Real Countries"):
        q2_sql = """SELECT COUNT(DISTINCT d.country_code) AS total_real_countries
FROM debt_data d
JOIN countries c ON d.country_code = c.country_code
WHERE c.region IS NOT NULL;"""
        st.code(q2_sql, language='sql')
        df_q2 = get_data(q2_sql)
        if not df_q2.empty:
            st.metric("Total Tracked Countries", int(df_q2.iloc[0,0]))
            
    # Q3: Find the total number of distinct debt indicators
    with st.expander("📊 Query 3: Total Distinct Debt Indicators"):
        q3_sql = """SELECT COUNT(DISTINCT series_code) AS total_debt_indicators
FROM indicators
WHERE LOWER(indicator_name) LIKE '%debt%';"""
        st.code(q3_sql, language='sql')
        df_q3 = get_data(q3_sql)
        if not df_q3.empty:
            st.metric("Total Debt Indicators", int(df_q3.iloc[0,0]))
            
    # Q4: Display first 10 records from the debt dataset
    with st.expander("📋 Query 4: First 10 Records with Country Info"):
        q4_sql = """SELECT d.id, d.country_name, c.region, d.series_name, d.year, d.value
FROM debt_data d
JOIN countries c ON d.country_code = c.country_code
WHERE c.region IS NOT NULL
ORDER BY d.id
LIMIT 10;"""
        st.code(q4_sql, language='sql')
        df_q4 = get_data(q4_sql)
        if not df_q4.empty:
            st.dataframe(df_q4.style.format({'value': '${:,.2f}'}), use_container_width=True, hide_index=True)
            
    # Q5: Calculate total global external debt stock
    with st.expander("💰 Query 5: Total Global External Debt Stock"):
        q5_sql = """SELECT SUM(d.value) AS total_global_external_debt
FROM debt_data d
JOIN countries c ON d.country_code = c.country_code
WHERE d.series_name = 'External debt stocks, total (DOD, current US$)'
AND   c.region IS NOT NULL;"""
        st.code(q5_sql, language='sql')
        df_q5 = get_data(q5_sql)
        if not df_q5.empty:
            st.metric("Aggregated Global Debt", format_currency(df_q5.iloc[0,0]))
            
    # Q6: List unique debt indicator names
    with st.expander("📑 Query 6: Unique Debt Indicator Names"):
        q6_sql = """SELECT DISTINCT i.indicator_name
FROM indicators i
JOIN debt_data  d ON i.series_code = d.series_code
WHERE LOWER(i.indicator_name) LIKE '%debt%'
ORDER BY i.indicator_name;"""
        st.code(q6_sql, language='sql')
        df_q6 = get_data(q6_sql)
        if not df_q6.empty:
            st.dataframe(df_q6, use_container_width=True, hide_index=True, height=250)
            
    # Q7: Number of debt records per country
    with st.expander("🗂️ Query 7: Number of Debt Records per Country"):
        q7_sql = """SELECT d.country_name, COUNT(*) AS record_count
FROM debt_data d
JOIN countries c ON d.country_code = c.country_code
WHERE d.series_name LIKE '%debt%'
AND   c.region IS NOT NULL
GROUP BY d.country_name
ORDER BY record_count DESC;"""
        st.code(q7_sql, language='sql')
        df_q7 = get_data(q7_sql)
        if not df_q7.empty:
            st.dataframe(df_q7, use_container_width=True, hide_index=True, height=250)
            
    # Q8: Countries where total external debt exceeds 1 billion USD
    with st.expander("📈 Query 8: Countries with Debt Exceeding $1 Billion"):
        q8_sql = """SELECT DISTINCT d.country_name, d.value AS debt_value
FROM debt_data d
JOIN countries c ON d.country_code = c.country_code
WHERE d.series_name = 'External debt stocks, total (DOD, current US$)'
AND   d.value > 1000000000
AND   c.region IS NOT NULL
ORDER BY d.value DESC;"""
        st.code(q8_sql, language='sql')
        df_q8 = get_data(q8_sql)
        if not df_q8.empty:
            st.dataframe(df_q8.style.format({'debt_value': '${:,.2f}'}), use_container_width=True, hide_index=True, height=250)
            
    # Q9: Min, Max, and Average debt stock values
    with st.expander("📉 Query 9: Min, Max, and Average External Debt Stock"):
        q9_sql = """SELECT
    MIN(d.value) AS min_debt,
    MAX(d.value) AS max_debt,
    AVG(d.value) AS avg_debt
FROM debt_data d
JOIN countries c ON d.country_code = c.country_code
WHERE d.series_name = 'External debt stocks, total (DOD, current US$)'
AND   c.region IS NOT NULL;"""
        st.code(q9_sql, language='sql')
        df_q9 = get_data(q9_sql)
        if not df_q9.empty:
            c_min, c_max, c_avg = st.columns(3)
            with c_min:
                st.metric("Minimum Country Debt", format_currency(df_q9.iloc[0,0]))
            with c_max:
                st.metric("Maximum Country Debt", format_currency(df_q9.iloc[0,1]))
            with c_avg:
                st.metric("Average Country Debt", format_currency(df_q9.iloc[0,2]))
                
    # Q10: Total number of debt-related records in dataset
    with st.expander("📝 Query 10: Total Debt Records Count"):
        q10_sql = """SELECT COUNT(*) AS total_debt_records
FROM debt_data d
JOIN countries c ON d.country_code = c.country_code
WHERE d.series_name LIKE '%debt%'
AND   c.region IS NOT NULL;"""
        st.code(q10_sql, language='sql')
        df_q10 = get_data(q10_sql)
        if not df_q10.empty:
            st.metric("Total Database Rows", f"{int(df_q10.iloc[0,0]):,}")
            
    st.markdown("---")
    
    # -----------------
    # Section 2: Intermediate Queries
    # -----------------
    st.markdown("#### 🟡 Section 2: Intermediate Queries (10)")
    
    # Q11: Total accumulated external debt stock for each country
    with st.expander("🌍 Query 11: Total Debt per Country"):
        q11_sql = """SELECT d.country_name, c.region, SUM(d.value) AS total_debt
FROM debt_data d
JOIN countries c ON d.country_code = c.country_code
WHERE d.series_name = 'External debt stocks, total (DOD, current US$)'
AND   c.region IS NOT NULL
GROUP BY d.country_name, c.region
ORDER BY total_debt DESC;"""
        st.code(q11_sql, language='sql')
        df_q11 = get_data(q11_sql)
        if not df_q11.empty:
            col_a, col_b = st.columns([1, 1])
            with col_a:
                st.dataframe(df_q11.style.format({'total_debt': '${:,.2f}'}), use_container_width=True, hide_index=True, height=250)
            with col_b:
                df_top15 = df_q11.head(15).sort_values(by='total_debt', ascending=True)
                fig_q11 = px.bar(df_top15, x='total_debt', y='country_name', orientation='h', color='total_debt', color_continuous_scale='Blues_r', text_auto='.2s')
                fig_q11.update_layout(template="plotly_dark", paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', xaxis_title="Total Debt (USD)", yaxis_title="", coloraxis_showscale=False, margin=dict(l=0,r=0,t=10,b=0), height=250)
                st.plotly_chart(fig_q11, use_container_width=True)
                
    # Q12: Top 10 countries with highest total external debt stock
    with st.expander("🏆 Query 12: Top 10 Highest Debt Countries"):
        q12_sql = """SELECT d.country_name, c.region, c.income_group, SUM(d.value) AS total_debt
FROM debt_data d
JOIN countries c ON d.country_code = c.country_code
WHERE d.series_name = 'External debt stocks, total (DOD, current US$)'
AND   c.region IS NOT NULL
GROUP BY d.country_name, c.region, c.income_group
ORDER BY total_debt DESC
LIMIT 10;"""
        st.code(q12_sql, language='sql')
        df_q12 = get_data(q12_sql)
        if not df_q12.empty:
            col_a, col_b = st.columns([1, 1])
            with col_a:
                st.dataframe(df_q12.style.format({'total_debt': '${:,.2f}'}), use_container_width=True, hide_index=True, height=250)
            with col_b:
                df_q12_sorted = df_q12.sort_values(by='total_debt', ascending=True)
                fig_q12 = px.bar(df_q12_sorted, x='total_debt', y='country_name', orientation='h', color='total_debt', color_continuous_scale='Reds', text_auto='.2s')
                fig_q12.update_layout(template="plotly_dark", paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', xaxis_title="Total Debt (USD)", yaxis_title="", coloraxis_showscale=False, margin=dict(l=0,r=0,t=10,b=0), height=250)
                st.plotly_chart(fig_q12, use_container_width=True)
                
    # Q13: Average annual external debt per country
    with st.expander("📊 Query 13: Average Debt per Country"):
        q13_sql = """SELECT d.country_name, c.region, AVG(d.value) AS avg_annual_debt
FROM debt_data d
JOIN countries c ON d.country_code = c.country_code
WHERE d.series_name = 'External debt stocks, total (DOD, current US$)'
AND   c.region IS NOT NULL
GROUP BY d.country_name, c.region
ORDER BY avg_annual_debt DESC;"""
        st.code(q13_sql, language='sql')
        df_q13 = get_data(q13_sql)
        if not df_q13.empty:
            col_a, col_b = st.columns([1, 1])
            with col_a:
                st.dataframe(df_q13.style.format({'avg_annual_debt': '${:,.2f}'}), use_container_width=True, hide_index=True, height=250)
            with col_b:
                df_top15_avg = df_q13.head(15).sort_values(by='avg_annual_debt', ascending=True)
                fig_q13 = px.bar(df_top15_avg, x='avg_annual_debt', y='country_name', orientation='h', color='avg_annual_debt', color_continuous_scale='Blues_r', text_auto='.2s')
                fig_q13.update_layout(template="plotly_dark", paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', xaxis_title="Average Annual Debt (USD)", yaxis_title="", coloraxis_showscale=False, margin=dict(l=0,r=0,t=10,b=0), height=250)
                st.plotly_chart(fig_q13, use_container_width=True)
                
    # Q14: Total debt contribution for each debt indicator type
    with st.expander("📈 Query 14: Total Debt per Indicator"):
        q14_sql = """SELECT d.series_name, i.topic, SUM(d.value) AS total_debt
FROM debt_data  d
JOIN indicators i ON d.series_code = i.series_code
JOIN countries  c ON d.country_code = c.country_code
WHERE d.series_name LIKE '%debt%'
AND   c.region IS NOT NULL
GROUP BY d.series_name, i.topic
ORDER BY total_debt DESC;"""
        st.code(q14_sql, language='sql')
        df_q14 = get_data(q14_sql)
        if not df_q14.empty:
            col_a, col_b = st.columns([1, 1])
            with col_a:
                st.dataframe(df_q14.style.format({'total_debt': '${:,.2f}'}), use_container_width=True, hide_index=True, height=250)
            with col_b:
                df_top5_ind = df_q14.head(5).sort_values(by='total_debt', ascending=True)
                df_top5_ind['short_name'] = [t.split(' (')[0][:30]+'...' if len(t.split(' (')[0])>30 else t.split(' (')[0] for t in df_top5_ind['series_name']]
                fig_q14 = px.bar(df_top5_ind, x='total_debt', y='short_name', orientation='h', color='total_debt', color_continuous_scale='Greens_r', text_auto='.2s')
                fig_q14.update_layout(template="plotly_dark", paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', xaxis_title="Total Contributed Debt (USD)", yaxis_title="", coloraxis_showscale=False, margin=dict(l=0,r=0,t=10,b=0), height=250)
                st.plotly_chart(fig_q14, use_container_width=True)
                
    # Q15: Single debt indicator contributing highest total debt globally
    with st.expander("💎 Query 15: Highest Contributing Indicator"):
        q15_sql = """SELECT d.series_name, SUM(d.value) AS total_debt
FROM debt_data d
JOIN countries c ON d.country_code = c.country_code
WHERE d.series_name LIKE '%debt%'
AND   c.region IS NOT NULL
GROUP BY d.series_name
ORDER BY total_debt DESC
LIMIT 1;"""
        st.code(q15_sql, language='sql')
        df_q15 = get_data(q15_sql)
        if not df_q15.empty:
            st.metric(df_q15.iloc[0,0], format_currency(df_q15.iloc[0,1]))
            
    # Q16: Country with lowest total external debt stock (positive values)
    with st.expander("🏁 Query 16: Lowest Debt Country"):
        q16_sql = """SELECT d.country_name, c.region, SUM(d.value) AS total_debt
FROM debt_data d
JOIN countries c ON d.country_code = c.country_code
WHERE d.series_name = 'External debt stocks, total (DOD, current US$)'
AND   d.value > 0
AND   c.region IS NOT NULL
GROUP BY d.country_name, c.region
ORDER BY total_debt ASC
LIMIT 1;"""
        st.code(q16_sql, language='sql')
        df_q16 = get_data(q16_sql)
        if not df_q16.empty:
            st.metric(f"{df_q16.iloc[0,0]} ({df_q16.iloc[0,1]})", format_currency(df_q16.iloc[0,2]))
            
    # Q17: Total debt for each country and indicator combination
    with st.expander("🤝 Query 17: Country + Indicator Combinations"):
        q17_sql = """SELECT d.country_name, d.series_name, SUM(d.value) AS total_debt
FROM debt_data d
JOIN countries c ON d.country_code = c.country_code
WHERE d.series_name LIKE '%debt%'
AND   c.region IS NOT NULL
GROUP BY d.country_name, d.series_name
ORDER BY d.country_name, total_debt DESC;"""
        st.code(q17_sql, language='sql')
        df_q17 = get_data(q17_sql)
        if not df_q17.empty:
            st.dataframe(df_q17.style.format({'total_debt': '${:,.2f}'}), use_container_width=True, hide_index=True, height=250)
            
    # Q18: Number of distinct debt indicators tracked per country
    with st.expander("🧩 Query 18: Indicators Count per Country"):
        q18_sql = """SELECT d.country_name, c.region, COUNT(DISTINCT d.series_code) AS indicator_count
FROM debt_data d
JOIN countries c ON d.country_code = c.country_code
WHERE d.series_name LIKE '%debt%'
AND   c.region IS NOT NULL
GROUP BY d.country_name, c.region
ORDER BY indicator_count DESC;"""
        st.code(q18_sql, language='sql')
        df_q18 = get_data(q18_sql)
        if not df_q18.empty:
            st.dataframe(df_q18, use_container_width=True, hide_index=True, height=250)
            
    # Q19: Countries whose total external debt is above global average per country
    with st.expander("🥇 Query 19: Countries Above Global Average Debt"):
        q19_sql = """SELECT d.country_name, c.region, SUM(d.value) AS total_debt
FROM debt_data d
JOIN countries c ON d.country_code = c.country_code
WHERE d.series_name = 'External debt stocks, total (DOD, current US$)'
AND   c.region IS NOT NULL
GROUP BY d.country_name, c.region
HAVING total_debt > (
    SELECT AVG(country_total)
    FROM (
        SELECT SUM(d2.value) AS country_total
        FROM debt_data d2
        JOIN countries c2 ON d2.country_code = c2.country_code
        WHERE d2.series_name = 'External debt stocks, total (DOD, current US$)'
        AND   c2.region IS NOT NULL
        GROUP BY d2.country_code
    ) AS avg_sub
)
ORDER BY total_debt DESC;"""
        st.code(q19_sql, language='sql')
        df_q19 = get_data(q19_sql)
        if not df_q19.empty:
            st.dataframe(df_q19.style.format({'total_debt': '${:,.2f}'}), use_container_width=True, hide_index=True, height=250)
            
    # Q20: Rank countries by total external debt from highest to lowest
    with st.expander("🎖️ Query 20: Rank Countries Based on Total Debt"):
        q20_sql = """SELECT
    d.country_name,
    c.region,
    SUM(d.value) AS total_debt,
    RANK() OVER (ORDER BY SUM(d.value) DESC) AS debt_rank
FROM debt_data d
JOIN countries c ON d.country_code = c.country_code
WHERE d.series_name = 'External debt stocks, total (DOD, current US$)'
AND   c.region IS NOT NULL
GROUP BY d.country_name, c.region;"""
        st.code(q20_sql, language='sql')
        df_q20 = get_data(q20_sql)
        if not df_q20.empty:
            st.dataframe(df_q20.style.format({'total_debt': '${:,.2f}'}), use_container_width=True, hide_index=True, height=250)
            
    st.markdown("---")
    
    # -----------------
    # Section 3: Advanced Queries
    # -----------------
    st.markdown("#### 🔴 Section 3: Advanced Queries (10)")
    
    # Q21: Top 5 debt indicators contributing most to global total debt
    with st.expander("📊 Query 21: Top 5 Indicators Contributing Most Debt"):
        q21_sql = """SELECT d.series_name, i.topic, SUM(d.value) AS total_debt
FROM debt_data  d
JOIN indicators i ON d.series_code = i.series_code
JOIN countries  c ON d.country_code = c.country_code
WHERE d.series_name LIKE '%debt%'
AND   c.region IS NOT NULL
GROUP BY d.series_name, i.topic
ORDER BY total_debt DESC
LIMIT 5;"""
        st.code(q21_sql, language='sql')
        df_q21 = get_data(q21_sql)
        if not df_q21.empty:
            col_a, col_b = st.columns([1, 1])
            with col_a:
                st.dataframe(df_q21.style.format({'total_debt': '${:,.2f}'}), use_container_width=True, hide_index=True, height=250)
            with col_b:
                df_q21['short_name'] = [t.split(' (')[0] for t in df_q21['series_name']]
                fig_q21 = px.pie(df_q21, names='short_name', values='total_debt', hole=0.5, color_discrete_sequence=px.colors.sequential.Greens_r)
                fig_q21.update_layout(template="plotly_dark", paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', margin=dict(l=0,r=0,t=10,b=0), height=250, legend=dict(orientation="h", yanchor="bottom", y=-0.5, xanchor="center", x=0.5))
                fig_q21.update_traces(textposition='inside', textinfo='percent')
                st.plotly_chart(fig_q21, use_container_width=True)
                
      # Q22: Real country's percentage contribution to total global external debt
    with st.expander("💹 Query 22: Country % Contribution to Global Debt"):
        q22_sql = """SELECT
    d.country_name,
    c.region,
    SUM(d.value)                                                            AS total_debt,
    ROUND(
        (SUM(d.value) /
         (SELECT SUM(d2.value)
          FROM debt_data d2
          JOIN countries c2 ON d2.country_code = c2.country_code
          WHERE d2.series_name = 'External debt stocks, total (DOD, current US$)'
          AND   c2.region IS NOT NULL)
        ) * 100, 4
    )                                                                        AS pct_contribution
FROM debt_data d
JOIN countries c ON d.country_code = c.country_code
WHERE d.series_name = 'External debt stocks, total (DOD, current US$)'
AND   c.region IS NOT NULL
GROUP BY d.country_name, c.region
ORDER BY pct_contribution DESC;"""
        st.code(q22_sql, language='sql')
        df_q22 = get_data(q22_sql)
        if not df_q22.empty:
            col_a, col_b = st.columns([1, 1])
            with col_a:
                st.dataframe(df_q22.style.format({'total_debt': '${:,.2f}', 'pct_contribution': '{:.4f}%'}), use_container_width=True, hide_index=True, height=250)
            with col_b:
                df_top15_contrib = df_q22.head(15).sort_values(by='pct_contribution', ascending=True)
                fig_q22 = px.bar(df_top15_contrib, x='pct_contribution', y='country_name', orientation='h', color='pct_contribution', color_continuous_scale='Greens_r', text_auto='.2f')
                fig_q22.update_layout(template="plotly_dark", paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', xaxis_title="Percentage Contribution (%)", yaxis_title="", coloraxis_showscale=False, margin=dict(l=0,r=0,t=10,b=0), height=250)
                st.plotly_chart(fig_q22, use_container_width=True)
                
    # Q23: Identify top 3 most indebted countries for each debt indicator
    with st.expander("🔝 Query 23: Top 3 Countries for Each Indicator"):
        q23_sql = """WITH RankedData AS (
    SELECT
        d.series_name,
        d.country_name,
        c.region,
        SUM(d.value) AS total_debt,
        RANK() OVER (PARTITION BY d.series_name ORDER BY SUM(d.value) DESC) AS rnk
    FROM debt_data d
    JOIN countries c ON d.country_code = c.country_code
    WHERE d.series_name LIKE '%debt%'
    AND   c.region IS NOT NULL
    GROUP BY d.series_name, d.country_name, c.region
)
SELECT series_name, country_name, region, total_debt, rnk
FROM RankedData
WHERE rnk <= 3
ORDER BY series_name, rnk;"""
        st.code(q23_sql, language='sql')
        df_q23 = get_data(q23_sql)
        if not df_q23.empty:
            st.dataframe(df_q23.style.format({'total_debt': '${:,.2f}'}), use_container_width=True, hide_index=True, height=250)
            
    # Q24: Difference between maximum and minimum external debt per country
    with st.expander("⚖️ Query 24: Difference Between Max/Min Debt"):
        q24_sql = """SELECT
    d.country_name,
    c.region,
    MAX(d.value) - MIN(d.value) AS debt_range,
    MAX(d.value)                AS max_debt,
    MIN(d.value)                AS min_debt
FROM debt_data d
JOIN countries c ON d.country_code = c.country_code
WHERE d.series_name = 'External debt stocks, total (DOD, current US$)'
AND   d.value > 0
AND   c.region IS NOT NULL
GROUP BY d.country_name, c.region
ORDER BY debt_range DESC;"""
        st.code(q24_sql, language='sql')
        df_q24 = get_data(q24_sql)
        if not df_q24.empty:
            st.dataframe(df_q24.style.format({'debt_range': '${:,.2f}', 'max_debt': '${:,.2f}', 'min_debt': '${:,.2f}'}), use_container_width=True, hide_index=True, height=250)
            
    # Q25: SQL View Output for Top 10 Most Indebted Countries
    with st.expander("👁️ Query 25: Top 10 Countries View Output"):
        q25_sql = """SELECT * FROM Top10ExternalDebtors;"""
        st.code(q25_sql, language='sql')
        df_q25 = get_data(q25_sql)
        if not df_q25.empty:
            st.dataframe(df_q25.style.format({'total_debt': '${:,.2f}'}), use_container_width=True, hide_index=True, height=250)
            
    # Q26: Classify all countries into High, Medium, or Low debt categories
    with st.expander("🏷️ Query 26: High/Medium/Low Debt Classification"):
        q26_sql = """SELECT
    d.country_name,
    c.region,
    c.income_group,
    SUM(d.value) AS total_debt,
    CASE
        WHEN SUM(d.value) > 100000000000  THEN 'High Debt (> $100B)'
        WHEN SUM(d.value) >= 10000000000  THEN 'Medium Debt ($10B - $100B)'
        ELSE                                   'Low Debt (< $10B)'
    END AS debt_category
FROM debt_data d
JOIN countries c ON d.country_code = c.country_code
WHERE d.series_name = 'External debt stocks, total (DOD, current US$)'
AND   c.region IS NOT NULL
GROUP BY d.country_name, c.region, c.income_group
ORDER BY total_debt DESC;"""
        st.code(q26_sql, language='sql')
        df_q26 = get_data(q26_sql)
        if not df_q26.empty:
            col_a, col_b = st.columns([1, 1])
            with col_a:
                st.dataframe(df_q26.style.format({'total_debt': '${:,.2f}'}), use_container_width=True, hide_index=True, height=250)
            with col_b:
                df_cat_counts = df_q26.groupby('debt_category').size().reset_index(name='count')
                fig_q26 = px.bar(df_cat_counts, x='debt_category', y='count', color='debt_category', color_discrete_sequence=['#4CAF50', '#FFC107', '#EF4444'])
                fig_q26.update_layout(template="plotly_dark", paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', xaxis_title="Debt Classification", yaxis_title="Number of Countries", showlegend=False, margin=dict(l=0,r=0,t=10,b=0), height=250)
                st.plotly_chart(fig_q26, use_container_width=True)
                
    # Q27: Cumulative external debt per country over years
    with st.expander("⏳ Query 27: Cumulative Debt per Country"):
        q27_sql = """WITH YearlyDebt AS (
    SELECT
        d.country_name,
        c.region,
        d.year,
        SUM(d.value) AS yearly_debt
    FROM debt_data d
    JOIN countries c ON d.country_code = c.country_code
    WHERE d.series_name = 'External debt stocks, total (DOD, current US$)'
    AND   c.region IS NOT NULL
    GROUP BY d.country_name, c.region, d.year
)
SELECT
    country_name,
    region,
    year,
    yearly_debt,
    SUM(yearly_debt) OVER (PARTITION BY country_name ORDER BY year) AS cumulative_debt
FROM YearlyDebt
ORDER BY country_name, year;"""
        st.code(q27_sql, language='sql')
        df_q27 = get_data(q27_sql)
        if not df_q27.empty:
            st.dataframe(df_q27.style.format({'yearly_debt': '${:,.2f}', 'cumulative_debt': '${:,.2f}'}), use_container_width=True, hide_index=True, height=250)
            
    # Q28: Debt indicators where average value is higher than overall dataset average
    with st.expander("📈 Query 28: Indicators Above Average Debt"):
        q28_sql = """SELECT
    d.series_name,
    i.topic,
    i.periodicity,
    AVG(d.value) AS avg_indicator_debt
FROM debt_data  d
JOIN indicators i ON d.series_code = i.series_code
JOIN countries  c ON d.country_code = c.country_code
WHERE d.series_name LIKE '%debt%'
AND   c.region IS NOT NULL
GROUP BY d.series_name, i.topic, i.periodicity
HAVING AVG(d.value) > (
    SELECT AVG(value)
    FROM debt_data
    WHERE series_name LIKE '%debt%'
)
ORDER BY avg_indicator_debt DESC;"""
        st.code(q28_sql, language='sql')
        df_q28 = get_data(q28_sql)
        if not df_q28.empty:
            st.dataframe(df_q28.style.format({'avg_indicator_debt': '${:,.2f}'}), use_container_width=True, hide_index=True, height=250)
            
    # Q29: Countries that contribute more than 5% of total global external debt
    with st.expander("🍩 Query 29: Countries Contributing >5% Global Debt"):
        q29_sql = """SELECT
    d.country_name,
    c.region,
    SUM(d.value) AS total_debt,
    ROUND(
        (SUM(d.value) /
         (SELECT SUM(d2.value)
          FROM debt_data d2
          JOIN countries c2 ON d2.country_code = c2.country_code
          WHERE d2.series_name = 'External debt stocks, total (DOD, current US$)'
          AND   c2.region IS NOT NULL)
        ) * 100, 2
    ) AS pct_contribution
FROM debt_data d
JOIN countries c ON d.country_code = c.country_code
WHERE d.series_name = 'External debt stocks, total (DOD, current US$)'
AND   c.region IS NOT NULL
GROUP BY d.country_name, c.region
HAVING pct_contribution > 5
ORDER BY pct_contribution DESC;"""
        st.code(q29_sql, language='sql')
        df_q29 = get_data(q29_sql)
        if not df_q29.empty:
            col_a, col_b = st.columns([1, 1])
            with col_a:
                st.dataframe(df_q29.style.format({'total_debt': '${:,.2f}', 'pct_contribution': '{:.2f}%'}), use_container_width=True, hide_index=True, height=250)
            with col_b:
                fig_q29 = px.pie(df_q29, names='country_name', values='total_debt', hole=0.5, color_discrete_sequence=px.colors.sequential.Blues_r)
                fig_q29.update_layout(template="plotly_dark", paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', margin=dict(l=0,r=0,t=10,b=0), height=250, legend=dict(orientation="h", yanchor="bottom", y=-0.5, xanchor="center", x=0.5))
                fig_q29.update_traces(textposition='inside', textinfo='percent')
                st.plotly_chart(fig_q29, use_container_width=True)
                
    # Q30: Dominant (highest contributing) debt indicator for each country
    with st.expander("👑 Query 30: Dominant Indicator per Country"):
        q30_sql = """WITH RankedIndicators AS (
    SELECT
        d.country_name,
        c.region,
        d.series_name,
        i.topic,
        SUM(d.value) AS total_debt,
        RANK() OVER (PARTITION BY d.country_name ORDER BY SUM(d.value) DESC) AS rnk
    FROM debt_data  d
    JOIN countries  c ON d.country_code = c.country_code
    JOIN indicators i ON d.series_code  = i.series_code
    WHERE d.series_name LIKE '%debt%'
    AND   c.region IS NOT NULL
    GROUP BY d.country_name, c.region, d.series_name, i.topic
)
SELECT country_name, region, series_name AS dominant_indicator, topic, total_debt
FROM RankedIndicators
WHERE rnk = 1
ORDER BY total_debt DESC;"""
        st.code(q30_sql, language='sql')
        df_q30 = get_data(q30_sql)
        if not df_q30.empty:
            st.dataframe(df_q30, use_container_width=True, hide_index=True, height=250)

# ==========================================
# Footer
# ==========================================
st.markdown("---")
st.markdown("""
    <div style="text-align: center; color: #6B7280; font-size: 0.875rem; padding: 20px 0;">
        &copy; 2026 International Debt Analysis System. <br> Built with <span style='color: #4CAF50;'>Streamlit</span>, <span style='color: #3B82F6;'>MySQL</span>, and <span style='color: #F59E0B;'>Plotly</span>.
    </div>
""", unsafe_allow_html=True)
