import streamlit as st
import pandas as pd
import requests
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from io import StringIO
import numpy as np
import time

# Configure Streamlit page
st.set_page_config(
    page_title="NSE Index Analysis Dashboard",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Title and header
st.title("📈 NSE Index Analysis Dashboard")
st.markdown("Real-time analysis of NSE indices data from the National Stock Exchange of India")

# Sidebar for filters
st.sidebar.header("📊 Filter Options")

@st.cache_data(ttl=300)  # Cache for 5 minutes
def fetch_nse_data():
    """Fetch NSE index data from API"""
    try:
        # Browser-like headers
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Referer': 'https://www.nseindia.com/market-data/live-market-indices'
        }
        
        # Create a session to maintain cookies
        session = requests.Session()
        
        # Get initial cookies
        session.get('https://www.nseindia.com/', headers=headers, timeout=10)
        time.sleep(1)  # Small delay
        
        # Visit indices page to set up proper session
        session.get('https://www.nseindia.com/market-data/live-market-indices', headers=headers, timeout=10)
        time.sleep(1)  # Small delay
        
        # Fetch the actual data
        response = session.get('https://www.nseindia.com/api/allIndices', headers=headers, timeout=10)
        
        if response.status_code == 200:
            # Parse JSON data
            data = response.json()
            df = pd.DataFrame(data['data'])
            
            # Clean column names
            df.columns = df.columns.str.strip()
            
            # Clean numeric columns
            numeric_cols = ['last', 'percentChange', 'open', 'high', 'low', 'previousClose',
                          'previousDay', 'oneWeekAgo', 'oneMonthAgo', 'oneYearAgo', 'yearHigh', 'yearLow',
                          'perChange365d', 'perChange30d']
            
            for col in numeric_cols:
                if col in df.columns:
                    df[col] = pd.to_numeric(df[col], errors='coerce')
            
            return df
        else:
            st.error(f"Failed to fetch data. Status code: {response.status_code}")
            return None
    except Exception as e:
        st.error(f"Error fetching data: {str(e)}")
        return None

# Fetch data
with st.spinner("Fetching latest NSE data..."):
    df = fetch_nse_data()

if df is not None:
    # Display basic info
    st.success(f"✅ Data fetched successfully! Total indices: {len(df)}")
    
    # Key metrics in columns
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        nifty50_data = df[df['index'].str.contains('NIFTY 50', na=False)]
        if not nifty50_data.empty:
            nifty50_current = nifty50_data['last'].iloc[0]
            nifty50_change = nifty50_data['percentChange'].iloc[0]
            st.metric("NIFTY 50", f"{nifty50_current:,.2f}", f"{nifty50_change:.2f}%")
    
    with col2:
        bank_nifty_data = df[df['index'].str.contains('NIFTY BANK', na=False)]
        if not bank_nifty_data.empty:
            bank_nifty = bank_nifty_data['last'].iloc[0]
            bank_change = bank_nifty_data['percentChange'].iloc[0]
            st.metric("NIFTY BANK", f"{bank_nifty:,.2f}", f"{bank_change:.2f}%")
    
    with col3:
        it_index = df[df['index'].str.contains('NIFTY IT', na=False)]
        if not it_index.empty:
            it_current = it_index['last'].iloc[0]
            it_change = it_index['percentChange'].iloc[0]
            st.metric("NIFTY IT", f"{it_current:,.2f}", f"{it_change:.2f}%")
    
    with col4:
        pharma_index = df[df['index'].str.contains('NIFTY PHARMA', na=False)]
        if not pharma_index.empty:
            pharma_current = pharma_index['last'].iloc[0]
            pharma_change = pharma_index['percentChange'].iloc[0]
            st.metric("NIFTY PHARMA", f"{pharma_current:,.2f}", f"{pharma_change:.2f}%")
    
    # Sidebar filters
    index_categories = st.sidebar.selectbox(
        "Select Index Category",
        ["All", "NIFTY", "Sectoral", "Thematic", "Bond", "Broad Market"]
    )
    
    # Filter data based on category
    if index_categories == "NIFTY":
        filtered_df = df[df['index'].str.contains('NIFTY', na=False)]
    elif index_categories == "Sectoral":
        sectoral_keywords = ['BANK', 'IT', 'PHARMA', 'AUTO', 'FMCG', 'METAL', 'MEDIA', 'REALTY', 'ENERGY']
        pattern = '|'.join(sectoral_keywords)
        filtered_df = df[df['index'].str.contains(pattern, na=False)]
    elif index_categories == "Bond":
        filtered_df = df[df['index'].str.contains('G-SEC|BOND', na=False)]
    elif index_categories == "Broad Market":
        broad_keywords = ['100', '200', '500', 'MIDCAP', 'SMALLCAP', 'TOTAL']
        pattern = '|'.join(broad_keywords)
        filtered_df = df[df['index'].str.contains(pattern, na=False)]
    else:
        filtered_df = df
    
    # Analysis tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs(["📊 Overview", "📈 Performance", "🎯 Top Movers", "📋 Data Table", "🔍 Detailed Analysis"])
    
    with tab1:
        st.subheader("Market Overview")
        
        # Top 10 indices by current value
        top_indices = filtered_df.nlargest(10, 'last')
        
        fig1 = px.bar(
            top_indices, 
            x='index', 
            y='last',
            title="Top 10 Indices by Current Value",
            color='last',
            color_continuous_scale='viridis'
        )
        fig1.update_layout(
            xaxis=dict(tickangle=45)
        )
        st.plotly_chart(fig1, use_container_width=True)
        
        # Distribution of percentage changes
        col1, col2 = st.columns(2)
        
        with col1:
            fig2 = px.histogram(
                filtered_df.dropna(subset=['percentChange']), 
                x='percentChange',
                title="Distribution of Daily % Changes",
                nbins=30
            )
            st.plotly_chart(fig2, use_container_width=True)
        
        with col2:
            # Market sentiment pie chart
            positive_count = len(filtered_df[filtered_df['percentChange'] > 0])
            negative_count = len(filtered_df[filtered_df['percentChange'] < 0])
            neutral_count = len(filtered_df[filtered_df['percentChange'] == 0])
            
            sentiment_data = pd.DataFrame({
                'Sentiment': ['Positive', 'Negative', 'Neutral'],
                'Count': [positive_count, negative_count, neutral_count]
            })
            
            fig3 = px.pie(
                sentiment_data, 
                values='Count', 
                names='Sentiment',
                title="Market Sentiment Distribution",
                color_discrete_map={'Positive': 'green', 'Negative': 'red', 'Neutral': 'gray'}
            )
            st.plotly_chart(fig3, use_container_width=True)
    
    with tab2:
        st.subheader("Performance Analysis")
        
        # Time period performance comparison
        performance_cols = ['percentChange', 'perChange365d', 'perChange30d']
        performance_data = filtered_df[['index'] + performance_cols].dropna()
        
        if not performance_data.empty:
            # Select top 15 indices for readability
            top_15 = performance_data.head(15)
            
            fig4 = go.Figure()
            
            fig4.add_trace(go.Scatter(
                x=top_15['index'], 
                y=top_15['percentChange'],
                mode='lines+markers',
                name='Daily Change (%)',
                line=dict(color='blue')
            ))
            
            fig4.add_trace(go.Scatter(
                x=top_15['index'], 
                y=top_15['perChange30d'],
                mode='lines+markers',
                name='30-Day Change (%)',
                line=dict(color='orange')
            ))
            
            fig4.add_trace(go.Scatter(
                x=top_15['index'], 
                y=top_15['perChange365d'],
                mode='lines+markers',
                name='1-Year Change (%)',
                line=dict(color='green')
            ))
            
            fig4.update_layout(
                title="Performance Comparison Across Time Periods",
                xaxis_title="Indices",
                yaxis_title="Percentage Change",
                xaxis=dict(tickangle=45)
            )
            
            st.plotly_chart(fig4, use_container_width=True)
        
        # Volatility analysis (High-Low spread)
        filtered_df['Volatility'] = ((filtered_df['high'] - filtered_df['low']) / filtered_df['last']) * 100
        volatility_data = filtered_df[['index', 'Volatility']].dropna().head(20)
        
        if not volatility_data.empty:
            fig5 = px.bar(
                volatility_data,
                x='index',
                y='Volatility',
                title="Intraday Volatility (High-Low Spread as % of Current)",
                color='Volatility',
                color_continuous_scale='reds'
            )
            fig5.update_layout(
                xaxis=dict(tickangle=45)
            )
            st.plotly_chart(fig5, use_container_width=True)
    
    with tab3:
        st.subheader("Top Movers")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**🚀 Top Gainers (Daily)**")
            top_gainers = filtered_df.nlargest(10, 'percentChange')[['index', 'last', 'percentChange']]
            st.dataframe(top_gainers, use_container_width=True)
        
        with col2:
            st.write("**📉 Top Losers (Daily)**")
            top_losers = filtered_df.nsmallest(10, 'percentChange')[['index', 'last', 'percentChange']]
            st.dataframe(top_losers, use_container_width=True)
        
        # Heatmap of sector performance
        sectoral_indices = df[df['index'].str.contains('NIFTY', na=False) & 
                            ~df['index'].str.contains('TOTAL|COMPOSITE', na=False)]
        
        if len(sectoral_indices) > 5:
            # Create a heatmap-style visualization
            fig6 = px.treemap(
                sectoral_indices.head(20),
                path=['index'],
                values='last',
                color='percentChange',
                color_continuous_scale='RdYlGn',
                title="Index Performance Heatmap (Size: Current Value, Color: % Change)"
            )
            st.plotly_chart(fig6, use_container_width=True)
    
    with tab4:
        st.subheader("Complete Data Table")
        
        # Search functionality
        search_term = st.text_input("🔍 Search indices:", placeholder="Enter index name...")
        
        display_df = filtered_df
        if search_term:
            display_df = filtered_df[filtered_df['index'].str.contains(search_term, case=False, na=False)]
        
        # Display options
        show_columns = st.multiselect(
            "Select columns to display:",
            options=list(display_df.columns),
            default=['index', 'last', 'percentChange', 'yearHigh', 'yearLow', 'perChange365d']
        )
        
        if show_columns:
            # Create format dictionary excluding non-numeric columns
            format_dict = {
                col: "{:.2f}" for col in show_columns 
                if col not in ['index', 'key', 'chart365dPath', 'chart30dPath', 'chartTodayPath', 'date365dAgo', 'date30dAgo']
            }
            
            st.dataframe(
                display_df[show_columns].style.format(format_dict),
                use_container_width=True
            )
        
        # Download option
        csv = display_df.to_csv(index=False)
        st.download_button(
            label="📥 Download data as CSV",
            data=csv,
            file_name=f"nse_indices_{pd.Timestamp.now().strftime('%Y%m%d_%H%M')}.csv",
            mime="text/csv"
        )
    
    with tab5:
        st.subheader("Detailed Analysis")
        
        # Index selector for detailed view
        selected_index = st.selectbox(
            "Select an index for detailed analysis:",
            options=filtered_df['index'].tolist()
        )
        
        if selected_index:
            index_data = filtered_df[filtered_df['index'] == selected_index].iloc[0]
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Current", f"{index_data['last']:,.2f}")
                st.metric("Day Change", f"{index_data['percentChange']:.2f}%")
                
            with col2:
                st.metric("52W High", f"{index_data['yearHigh']:,.2f}")
                st.metric("52W Low", f"{index_data['yearLow']:,.2f}")
                
            with col3:
                st.metric("1Y Change", f"{index_data['perChange365d']:.2f}%")
                st.metric("30D Change", f"{index_data['perChange30d']:.2f}%")
            
            # Create detailed chart for selected index
            periods = ['Current', 'Open', 'High', 'Low', 'Prev Close']
            values = [
                index_data['last'],
                index_data['open'],
                index_data['high'],
                index_data['low'],
                index_data['previousClose']
            ]
            
            fig7 = go.Figure(data=[
                go.Bar(x=periods, y=values, text=values, textposition='auto')
            ])
            fig7.update_layout(title=f"Price Levels for {selected_index}")
            st.plotly_chart(fig7, use_container_width=True)
    
    # Footer
    st.markdown("---")
    st.markdown("**Data Source:** NSE India API | **Last Updated:** " + pd.Timestamp.now().strftime("%Y-%m-%d %H:%M:%S"))

else:
    st.error("❌ Failed to fetch NSE data. Please try again later.")
    st.info("💡 **Tip:** The NSE API might be temporarily unavailable or require specific headers for access.")
