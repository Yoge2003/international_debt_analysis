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
tab1, tab2, tab3 = st.tabs(["📊 Executive Summary", "🌐 Global Trends", "🔍 Country Deep Dive"])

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
with tab3:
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
# Footer
# ==========================================
st.markdown("---")
st.markdown("""
    <div style="text-align: center; color: #6B7280; font-size: 0.875rem; padding: 20px 0;">
        &copy; 2026 International Debt Analysis System. <br> Built with <span style='color: #4CAF50;'>Streamlit</span>, <span style='color: #3B82F6;'>MySQL</span>, and <span style='color: #F59E0B;'>Plotly</span>.
    </div>
""", unsafe_allow_html=True)
