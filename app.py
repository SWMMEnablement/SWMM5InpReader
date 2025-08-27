import streamlit as st
import pandas as pd
from io import StringIO
import numpy as np
import random
# Ensure st_aggrid is installed in Replit: pip install streamlit-aggrid
try:
    from st_aggrid import AgGrid, GridOptionsBuilder, GridUpdateMode, DataReturnMode
    AGGRID_AVAILABLE = True
except ImportError:
    # Define fallback classes if import fails
    AgGrid = None
    GridOptionsBuilder = None
    GridUpdateMode = None
    DataReturnMode = None
    AGGRID_AVAILABLE = False
    # Only show error in sidebar or as a warning, not as main error
    import sys
    print("Warning: streamlit-aggrid not available. Using basic dataframes.", file=sys.stderr)

import inspect
import plotly.express as px

# Set page configuration (Must be the first Streamlit command)
try:
    st.set_page_config(
        page_title="SWMM5 .inp File Viewer (ala InfoSWMM)",
        page_icon="📊",
        layout="wide"
    )
except Exception as e:
    # Handle the case where page config has already been set
    import sys
    if "has already been set" not in str(e):
        print(f"Warning: Page configuration error: {e}", file=sys.stderr)
    pass

# Theme configurations (Kept from the original code)
THEMES = {
    "Ocean Blue": {
        "primary": "#0066cc",
        "secondary": "#004499",
        "accent": "#66b3ff",
        "background": "#f0f8ff",
        "text": "#333333",
        "gradient": "linear-gradient(135deg, #0066cc 0%, #004499 100%)"
    },
    "Forest Green": {
        "primary": "#228b22",
        "secondary": "#006400",
        "accent": "#90ee90",
        "background": "#f0fff0",
        "text": "#2d4a2d",
        "gradient": "linear-gradient(135deg, #228b22 0%, #006400 100%)"
    },
     "Professional Blue": {
        "primary": "#1f4e79",
        "secondary": "#2c5aa0",
        "accent": "#87ceeb",
        "background": "#f8fafc",
        "text": "#1a202c",
        "gradient": "linear-gradient(135deg, #1f4e79 0%, #2c5aa0 100%)"
    },
    "Gator Nation": {
        "primary": "#FF6600",
        "secondary": "#0021A5",
        "accent": "#FFB366",
        "background": "#FFF9F5",
        "text": "#000000",
        "button_text": "#FFFFFF",
        "gradient": "linear-gradient(135deg, #FF6600 0%, #0021A5 100%)"
    },
    "Dark Mode": {
        "primary": "#bb86fc",
        "secondary": "#3700b3",
        "accent": "#03dac6",
        "background": "#121212",
        "text": "#ffffff",
        "button_text": "#000000",
        "gradient": "linear-gradient(135deg, #bb86fc 0%, #3700b3 100%)"
    },
    "Oregon State University": {
        "primary": "#DC4405",
        "secondary": "#000000",
        "accent": "#FF8C42",
        "background": "#FFF8F5",
        "text": "#000000",
        "button_text": "#FFFFFF",
        "gradient": "linear-gradient(135deg, #DC4405 0%, #000000 100%)"
    },
}

# CSS Styling (Preserving the user's extensive CSS while ensuring uniformity)
def apply_theme(theme_name):
    """Apply custom CSS theme."""
    # Default to Gator Nation if theme not found
    theme = THEMES.get(theme_name, THEMES["Gator Nation"])

    # The CSS focuses on making the sidebar (left container) buttons uniform and adapting the layout.
    st.markdown(f"""
    <style>
    /* Main app background */
    .stApp {{
        background-color: {theme['background']};
        color: {theme['text']};
    }}
    
    /* Remove top header/toolbar border */
    .stAppHeader {{
        display: none !important;
    }}
    
    /* Remove top padding/margin */
    .main .block-container {{
        padding-top: 1rem !important;
    }}

    /* Sidebar styling (Left Container) */
    section[data-testid="stSidebar"] {{
        background-color: #ffffff;
        border-right: 2px solid {theme['primary']};
    }}

    /* --- Uniform button styling for Sidebar (Requirement 7) --- */
    
    /* Target all buttons in the sidebar */
    .stSidebar .stButton {{
        width: 100% !important;
        margin-bottom: 0.5rem !important;
    }}

    .stSidebar .stButton > button {{
        width: 100% !important;
        background: {theme['gradient']} !important;
        border: none !important;
        color: white !important;
        font-weight: 600 !important;
        border-radius: 10px !important;
        padding: 0.7rem 1rem !important;
        min-height: 45px !important;
        font-size: 0.9rem !important;
        transition: all 0.2s ease !important;
        text-align: left; /* Align text for section buttons */
    }}

    .stSidebar .stButton > button:hover {{
        background: {theme['secondary']} !important;
        opacity: 0.9;
        transform: translateY(-2px);
    }}
    
    /* Ensure button text is white */
    .stSidebar .stButton > button * {{
        color: white !important;
    }}

    /* Header styling for sidebar sections */
    .sidebar-header {{
        background: {theme['gradient']} !important;
        border-radius: 10px !important;
        padding: 12px 16px !important;
        margin: 15px 0 8px 0 !important;
    }}

    .sidebar-header h4 {{
        color: #FFD700 !important;
        font-size: 1rem !important;
        font-weight: 600 !important;
        margin: 0 !important;
        text-align: center !important;
        text-shadow: 1px 1px 2px rgba(0,0,0,0.5) !important;
    }}

     /* Main content header (Center Container) */
    .main-header {{
        background: {theme['gradient']};
        padding: 1rem 1.5rem;
        border-radius: 12px;
        color: white !important;
        margin-bottom: 1rem;
        text-align: center;
    }}

    .main-header h2 {{
        color: #FFD700 !important;
        font-size: 1.8rem !important;
        margin: 0 !important;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.5) !important;
    }}

    .section-header {{
        background: {theme['gradient']};
        color: white !important;
        padding: 0.8rem;
        border-radius: 8px;
        margin: 0.8rem 0;
    }}
    .section-header h3 {{
        color: white !important;
        margin: 0 !important;
        font-size: 1.2rem !important;
    }}

    /* AgGrid Header Styling - Crucial for visibility */
     .ag-header-cell {{
        background: {theme['gradient']} !important;
        color: white !important;
    }}
    .ag-header-cell-text {{
        color: white !important;
    }}
    
    /* AgGrid Context Menu Styling */
    .ag-menu {{
        background-color: #ffffff !important;
        border: 1px solid {theme['primary']} !important;
        box-shadow: 0 4px 8px rgba(0,0,0,0.2) !important;
    }}
    .ag-menu-option {{
        color: white !important;
    }}
    .ag-menu-option:hover {{
        background-color: {theme['accent']} !important;
    }}
    
    /* Selectbox and Dropdown Styling - Always yellow or white text */
    .stSelectbox > div > div {{
        background-color: {theme['primary']} !important;
        color: yellow !important;
        border: 2px solid {theme['secondary']} !important;
        border-radius: 8px !important;
    }}
    
    .stSelectbox > div > div > div {{
        background-color: {theme['primary']} !important;
        color: yellow !important;
    }}
    
    .stSelectbox > div > div > div > div {{
        color: white !important;
    }}
    
    .stSelectbox label {{
        display: none !important;
    }}
    
    /* Dropdown options styling */
    .stSelectbox > div > div[data-baseweb="select"] > div {{
        background-color: {theme['primary']} !important;
        color: yellow !important;
        border: 2px solid {theme['secondary']} !important;
    }}
    
    .stSelectbox > div > div[data-baseweb="select"] > div > div {{
        color: yellow !important;
    }}
    
    /* Style dropdown when expanded */
    div[data-baseweb="menu"] {{
        background-color: {theme['primary']} !important;
        border: 2px solid {theme['secondary']} !important;
        border-radius: 8px !important;
    }}
    
    div[data-baseweb="menu"] li {{
        background-color: {theme['primary']} !important;
        color: yellow !important;
    }}
    
    div[data-baseweb="menu"] li:hover {{
        background-color: {theme['secondary']} !important;
        color: white !important;
    }}
    
    /* Force yellow text on all selectbox elements */
    .stSelectbox div[role="combobox"] {{
        color: yellow !important;
    }}
    
    .stSelectbox div[role="combobox"] > div {{
        color: yellow !important;
    }}
    
    .stSelectbox div[data-baseweb="select"] * {{
        color: yellow !important;
    }}
    
    /* Menu items with yellow text */
    div[data-baseweb="menu"] li div {{
        color: yellow !important;
    }}
    
    div[data-baseweb="menu"] li:hover div {{
        color: white !important;
    }}
    
    /* Additional selectbox styling for all picker menus */
    div[data-baseweb="select"] {{
        color: yellow !important;
    }}
    
    div[data-baseweb="select"] span {{
        color: yellow !important;
    }}
    
    div[data-baseweb="select"] div {{
        color: yellow !important;
    }}
    
    /* Target specific select elements */
    .stSelectbox select {{
        color: yellow !important;
    }}
    
    /* Override any inherited text colors for selectbox content */
    .stSelectbox * {{
        color: yellow !important;
    }}
    
    .stSelectbox div[role="button"] {{
        color: yellow !important;
    }}
    
    .stSelectbox div[role="button"] * {{
        color: yellow !important;
    }}
    
    /* File uploader styling */
    .stFileUploader > div {{
        background-color: {theme['background']} !important;
        border: 2px solid {theme['primary']} !important;
        border-radius: 8px !important;
    }}
    
    .stFileUploader label {{
        color: white !important;
        font-weight: 600 !important;
    }}
    
    /* Force AgGrid theme styling with maximum specificity */
    .ag-theme-streamlit,
    .ag-theme-streamlit .ag-root,
    .ag-theme-streamlit .ag-root-wrapper,
    div[class*="ag-theme"] {{
        --ag-background-color: {theme['background']} !important;
        --ag-header-background-color: {theme['primary']} !important;
        --ag-header-foreground-color: white !important;
        --ag-border-color: {theme['secondary']} !important;
        --ag-row-hover-color: {theme['accent']} !important;
        --ag-odd-row-background-color: {theme['background']} !important;
        --ag-even-row-background-color: {theme['background']} !important;
        --ag-selected-row-background-color: {theme['accent']} !important;
        --ag-checkbox-checked-color: {theme['primary']} !important;
        --ag-range-selection-background-color: {theme['accent']} !important;
        --ag-foreground-color: {theme['text']} !important;
        --ag-data-color: {theme['text']} !important;
        --ag-cell-horizontal-border: 1px solid {theme['secondary']} !important;
        --ag-row-border-color: {theme['secondary']} !important;
        background-color: {theme['background']} !important;
        color: white !important;
    }}
    
    /* Override any default ag-grid styling */
    div[class*="ag-"] {{
        background-color: {theme['background']} !important;
        color: white !important;
    }}
    
    .ag-root-wrapper,
    .ag-root,
    .ag-body-viewport,
    .ag-center-cols-viewport,
    .ag-body-horizontal-scroll-viewport,
    .ag-body-vertical-scroll-viewport {{
        border: 2px solid {theme['primary']} !important;
        border-radius: 8px !important;
        background-color: {theme['background']} !important;
        color: white !important;
    }}
    
    /* Force all grid headers with proper contrast */
    .ag-header,
    .ag-header-viewport,
    .ag-header-container,
    .ag-header-row,
    .ag-header-cell,
    .ag-header-cell-label,
    .ag-header-cell-text {{
        background-color: {theme['primary']} !important;
        color: {theme.get('button_text', 'white')} !important;
        border-color: {theme['secondary']} !important;
    }}
    
    /* Force grid cell and row styling with proper contrast */
    .ag-theme-streamlit .ag-cell,
    .ag-cell,
    div[class*="ag-cell"] {{
        color: {theme['text']} !important;
        background-color: {theme['background']} !important;
        border-right: 1px solid {theme['secondary']} !important;
        border-bottom: 1px solid {theme['secondary']} !important;
    }}
    
    .ag-theme-streamlit .ag-row,
    .ag-row,
    div[class*="ag-row"] {{
        background-color: {theme['background']} !important;
        border-bottom: 1px solid {theme['secondary']} !important;
        color: white !important;
    }}
    
    .ag-theme-streamlit .ag-row:nth-child(even),
    .ag-row:nth-child(even),
    .ag-row-even {{
        background-color: {theme['background']} !important;
    }}
    
    .ag-theme-streamlit .ag-row:nth-child(odd),
    .ag-row:nth-child(odd),
    .ag-row-odd {{
        background-color: {theme['background']} !important;
    }}
    
    .ag-row:hover,
    .ag-row-hover {{
        background-color: {theme['accent']} !important;
    }}
    
    .ag-row-selected,
    .ag-row.ag-row-selected {{
        background-color: {theme['accent']} !important;
    }}
    
    /* Pagination styling */
    .ag-paging-panel,
    .ag-paging-row-summary-panel {{
        background-color: {theme['primary']} !important;
        color: white !important;
        border-top: 2px solid {theme['secondary']} !important;
    }}
    
    .ag-paging-button,
    .ag-paging-button span {{
        background-color: {theme['secondary']} !important;
        color: white !important;
        border: 1px solid {theme['accent']} !important;
    }}
    
    .ag-paging-button:hover {{
        background-color: {theme['accent']} !important;
    }}
    
    /* Filter and menu styling */
    .ag-filter,
    .ag-menu,
    .ag-popup {{
        background-color: {theme['background']} !important;
        border: 2px solid {theme['primary']} !important;
        color: white !important;
    }}
    
    .ag-filter-header-container {{
        background-color: {theme['primary']} !important;
        color: white !important;
    }}
    
    /* Checkbox and selection styling */
    .ag-checkbox-input-wrapper,
    .ag-checkbox-input {{
        background-color: {theme['background']} !important;
        border: 2px solid {theme['secondary']} !important;
    }}
    
    .ag-checkbox-input-wrapper.ag-checked,
    .ag-checkbox-input:checked {{
        background-color: {theme['primary']} !important;
        border-color: {theme['primary']} !important;
    }}
    
    /* Side bar and tool panel styling */
    .ag-side-bar,
    .ag-tool-panel {{
        background-color: {theme['background']} !important;
        border-left: 2px solid {theme['primary']} !important;
        color: white !important;
    }}
    
    /* Sort indicators */
    .ag-header-cell-sorted-asc,
    .ag-header-cell-sorted-desc {{
        background-color: {theme['secondary']} !important;
    }}
    
    /* Force text color in all ag-grid elements */
    div[class*="ag-"] span,
    div[class*="ag-"] div,
    div[class*="ag-"] {{
        color: inherit !important;
    }}
    
    /* Override Streamlit's default ag-grid styling */
    .stDataFrame div[class*="ag-"] {{
        background-color: {theme['background']} !important;
        color: white !important;
    }}
    
    /* Streamlit dataframe styling when AgGrid is not available */
    .stDataFrame {{
        border: 2px solid {theme['primary']} !important;
        border-radius: 8px !important;
    }}
    
    .stDataFrame > div {{
        background-color: {theme['background']} !important;
    }}
    
    .stDataFrame table {{
        background-color: {theme['background']} !important;
        color: white !important;
    }}
    
    .stDataFrame thead th {{
        background-color: {theme['primary']} !important;
        color: white !important;
        border-bottom: 2px solid {theme['secondary']} !important;
    }}
    
    .stDataFrame tbody td {{
        color: white !important;
        border-right: 1px solid {theme['secondary']} !important;
    }}
    
    .stDataFrame tbody tr:hover {{
        background-color: {theme['accent']} !important;
    }}
    
    .stDataFrame tbody tr:nth-child(even) {{
        background-color: rgba(255,255,255,0.05) !important;
    }}
    
    /* Main content text should be black */
    .stMarkdown, .stMarkdown p, .stMarkdown h1, .stMarkdown h2, .stMarkdown h3, .stMarkdown h4, .stMarkdown h5, .stMarkdown h6 {{
         color: black !important;
    }}
    
    .stMarkdown li, .stMarkdown strong {{
         color: black !important;
    }}

    </style>
    """, unsafe_allow_html=True)

# Example SWMM5 .inp file content
EXAMPLE_INP = """
[TITLE]
Example SWMM Project

[OPTIONS]
FLOW_UNITS CFS
INFILTRATION GREEN_AMPT

[JUNCTIONS]
;;Name Elev Ymax Y0 Ysur Apond
NODE1 10.0 12.0 0.5 0 0
NODE2 10.5 12.0 0.2 0 0
NODE3 5.0 8.0 0.1 0 0

[OUTFALLS]
;;Name Elev Type Stage Tide_Gate Route_To
OUTFALL1 0.0 FREE NO NO

[CONDUITS]
;;Name Node1 Node2 Length Roughness InOffset OutOffset InitFlow MaxFlow
C1 NODE1 NODE3 800 0.01 0 0 5 10
C2 NODE2 NODE3 800 0.015 0 0 2 10
C3 NODE3 OUTFALL1 400 0.01 0 0 7 15

[XSECTIONS]
;;Link Shape Geom1 Geom2 Geom3 Geom4 Barrels Culvert
C1 CIRCULAR 1.0 0 0 0 1 0
C2 CIRCULAR 1.5 0 0 0 1 0
C3 CIRCULAR 1.0 0 0 0 1 0

[COORDINATES]
;;Node X-Coord Y-Coord
NODE1 4000 5000
NODE2 7000 4000
NODE3 4600 3400
OUTFALL1 7000 500
"""

# Requirement 1: Faster SWMM5 File Reading (Optimized Parser)
# Standard SWMM column definitions
SWMM_COLUMNS = {
    'JUNCTIONS': ['Name', 'Elevation', 'MaxDepth', 'InitDepth', 'SurDepth', 'Aponded'],
    'OUTFALLS': ['Name', 'Elevation', 'Type', 'Stage_Data', 'Gated', 'Route_To'],
    'CONDUITS': ['Name', 'FromNode', 'ToNode', 'Length', 'Roughness', 'InOffset', 'OutOffset', 'InitFlow', 'MaxFlow'],
    'XSECTIONS': ['Link', 'Shape', 'Geom1', 'Geom2', 'Geom3', 'Geom4', 'Barrels', 'Culvert'],
    'COORDINATES': ['Node', 'X-Coord', 'Y-Coord'],
    'OPTIONS': ['Option', 'Value'],
    'SUBCATCHMENTS': ['Name', 'RainGage', 'Outlet', 'Area', 'Imperv%', 'Width', 'Slope%', 'CurbLen', 'SnowPack'],
}

# Use st.cache_data to cache the results of the parsing function for speed.
@st.cache_data(show_spinner=False)
def optimized_parse_inp(_inp_content):
    """
    Parses SWMM5 .inp content efficiently using Pandas read_csv on file segments.
    """
    sections = {}
    lines = _inp_content.splitlines()
    current_section = None
    start_index = 0

    # Iterate through lines to find section boundaries
    for i, line in enumerate(lines):
        stripped_line = line.strip()

        if stripped_line.startswith('['):
            # Process previous section if it exists
            if current_section:
                # Extract the block of text for the section
                section_block = '\n'.join(lines[start_index:i])
                # Process the section block
                sections[current_section] = process_section_block(current_section, section_block)

            # Start new section
            current_section = stripped_line[1:-1].upper()
            start_index = i + 1 # Data starts after the header

    # Process the last section
    if current_section:
        section_block = '\n'.join(lines[start_index:])
        sections[current_section] = process_section_block(current_section, section_block)

    return sections

def process_section_block(current_section, section_block):
    """Helper function to process a specific section block using Pandas."""
    # Clean the section block - remove empty lines and comments
    lines = []
    for line in section_block.split('\n'):
        line = line.strip()
        # Skip empty lines and comment lines
        if line and not line.startswith(';'):
            # Remove inline comments
            if ';' in line:
                line = line.split(';')[0].strip()
            if line:  # Only add if there's content after removing comments
                lines.append(line)
    
    if not lines:
        return pd.DataFrame()
    
    try:
        # Try different parsing approaches
        data_io = StringIO('\n'.join(lines))
        
        # Use more flexible parsing - let pandas determine columns automatically
        df = pd.read_csv(data_io, sep=r'\s+', header=None, engine='python', 
                        skip_blank_lines=True, low_memory=False, 
                        skipinitialspace=True, on_bad_lines='skip')

        if not df.empty:
            # Assign column names based on SWMM standard definitions (simple and fast)
            if current_section in SWMM_COLUMNS:
                cols = SWMM_COLUMNS[current_section]
                if df.shape[1] > len(cols):
                    # More columns found than standard
                    df.columns = cols + [f'Extra_{j}' for j in range(len(cols), df.shape[1])]
                else:
                    # Fewer or equal columns found
                    df.columns = cols[:df.shape[1]]
            else:
                # Generic columns for non-standard sections
                df.columns = [f'Col_{j+1}' for j in range(df.shape[1])]
            return df

    except Exception as e:
        # Try a simpler approach if pandas fails
        try:
            rows = []
            for line in lines:
                # Split by any whitespace and filter out empty strings
                row = [item for item in line.split() if item]
                if row:
                    rows.append(row)
            
            if rows:
                # Create DataFrame from the list of lists
                df = pd.DataFrame(rows)
                # Assign generic column names
                df.columns = [f'Col_{j+1}' for j in range(df.shape[1])]
                return df
        except Exception as e2:
            print(f"Error parsing section {current_section}: {e} (fallback also failed: {e2})")
            return pd.DataFrame()
            
    return pd.DataFrame()


# File Validation
def validate_uploaded_file(uploaded_file):
    if uploaded_file is None:
        return {'is_valid': False, 'message': "No file uploaded"}
    if uploaded_file.size > 25 * 1024 * 1024:
        return {'is_valid': False, 'message': "🐘 File too large (>25MB)."}
    ext = uploaded_file.name.split('.')[-1].lower()
    if ext not in ['inp', 'txt']:
        return {'is_valid': False, 'message': "🎭 Invalid file type. Use .inp or .txt."}
    return {'is_valid': True, 'message': "✅ File looks good!"}


# Requirement 4 & 5: Grid Statistics (Helper functions)
def calculate_stats_for_column(df, column_name, stat_type):
    """Calculates specific statistics for a given column and displays them."""
    if column_name not in df.columns:
        st.error(f"Error: Column '{column_name}' not found.")
        return

    # Attempt numeric conversion
    series = pd.to_numeric(df[column_name], errors='coerce')
    is_numeric = not pd.isnull(series).all() if hasattr(pd.isnull(series), 'all') else False

    # Check if the column has numeric data for specific stats
    if not is_numeric and stat_type != 'summary':
         st.warning(f"Column '{column_name}' does not contain numeric data for {stat_type} calculation.")
         return

    # Display the results container
    st.markdown("---")
    st.markdown(f"### 📊 Statistics Result for: `{column_name}`")

    if stat_type == 'summary':
        # Comprehensive summary
        st.markdown("##### Basic Info")
        st.markdown(f"**Total Count:** {len(df[column_name])}")
        st.markdown(f"**Unique Values:** {df[column_name].nunique()}")
        st.markdown(f"**Missing Values:** {pd.isnull(df[column_name]).sum()}")

        if is_numeric:
            st.markdown("##### Numeric Statistics")
            # Display standard descriptive statistics
            try:
                desc_stats = series.describe()
                st.dataframe(desc_stats)
            except Exception as e:
                st.warning(f"Could not generate descriptive statistics: {e}")
            
            st.markdown("##### Distribution (Histogram)")
            try:
                # Generate and display histogram
                clean_data = series.dropna()
                if len(clean_data) > 0:
                    fig = px.histogram(
                        x=clean_data,
                        title=f"Distribution of {column_name}",
                        labels={'x': column_name, 'y': 'Count'}
                    )
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.warning("No data available for histogram")
            except Exception as e:
                st.warning(f"Could not generate histogram: {e}")
        else:
            st.markdown("##### Value Counts (Top 10)")
            # Display value counts for non-numeric data
            value_counts = df[column_name].value_counts().head(10)
            st.dataframe(value_counts)
    else:
        # Handle individual statistics
        try:
            if stat_type == 'mean':
                mean_val = series.mean()
                st.success(f"**Mean**: {mean_val:.4f}")
            elif stat_type == 'median':
                median_val = series.median()
                st.success(f"**Median**: {median_val:.4f}")
            elif stat_type == 'std':
                std_val = series.std()
                st.success(f"**Std Dev**: {std_val:.4f}")
            elif stat_type == 'min':
                min_val = series.min()
                st.success(f"**Min**: {min_val}")
            elif stat_type == 'max':
                max_val = series.max()
                st.success(f"**Max**: {max_val}")
        except Exception as e:
            st.error(f"Error calculating {stat_type}: {e}")


def display_data_with_aggrid(df, section_name):
    """Display DataFrame using AgGrid with enhanced features."""
    if not AGGRID_AVAILABLE or AgGrid is None:
        st.markdown(f"<div class='section-header'><h3>📋 {section_name} Data</h3></div>", unsafe_allow_html=True)
        st.dataframe(df, use_container_width=True)
        return

    try:
        # Configure AgGrid
        if GridOptionsBuilder is not None:
            gb = GridOptionsBuilder.from_dataframe(df)
            gb.configure_pagination(paginationAutoPageSize=True, paginationPageSize=20)
            gb.configure_side_bar()
            gb.configure_selection('multiple', use_checkbox=True, groupSelectsChildren=True)
            gb.configure_default_column(enablePivot=True, enableValue=True, enableRowGroup=True)
            
            # Enable filtering and sorting
            gb.configure_columns(df.columns.tolist(), filterable=True, sorteable=True)
            
            grid_options = gb.build()

            # Display AgGrid
            st.markdown(f"<div class='section-header'><h3>📋 {section_name} Data</h3></div>", unsafe_allow_html=True)
            
            if DataReturnMode is not None and GridUpdateMode is not None:
                grid_response = AgGrid(
                    df,
                    gridOptions=grid_options,
                    data_return_mode=DataReturnMode.AS_INPUT,
                    update_mode=GridUpdateMode.MODEL_CHANGED,
                    fit_columns_on_grid_load=False,
                    theme='streamlit',
                    enable_enterprise_modules=True,
                    height=400,
                    width='100%',
                    reload_data=True
                )
                return grid_response
        
        # Fallback to regular dataframe
        st.markdown(f"<div class='section-header'><h3>📋 {section_name} Data</h3></div>", unsafe_allow_html=True)
        st.dataframe(df, use_container_width=True)
        return None

    except Exception as e:
        st.error(f"Error displaying AgGrid: {e}")
        st.markdown(f"<div class='section-header'><h3>📋 {section_name} Data</h3></div>", unsafe_allow_html=True)
        st.dataframe(df, use_container_width=True)


def main():
    """Main application function."""
    
    # Initialize session state
    if 'theme' not in st.session_state:
        st.session_state.theme = "Gator Nation"
    if 'sections_data' not in st.session_state:
        st.session_state.sections_data = {}
    if 'selected_section' not in st.session_state:
        st.session_state.selected_section = None
    if 'show_about' not in st.session_state:
        st.session_state.show_about = False
    if 'show_docs' not in st.session_state:
        st.session_state.show_docs = False

    # Apply theme
    apply_theme(st.session_state.theme)

    # Sidebar
    with st.sidebar:
        # Fixed Gator Nation theme - no theme selector needed
        st.session_state.theme = "Gator Nation"

        
        # File uploader
        uploaded_file = st.file_uploader(
            "Choose a SWMM5 .inp file",
            type=['inp', 'txt'],
            help="Upload a SWMM5 .inp file or text file (max 25MB)",
            label_visibility="collapsed"
        )
        
        # Process uploaded file
        if uploaded_file is not None:
            validation = validate_uploaded_file(uploaded_file)
            
            if validation['is_valid']:
                try:
                    # Read file content with encoding fallback
                    raw_content = uploaded_file.read()
                    
                    # Try multiple encodings in order of preference
                    encodings_to_try = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
                    content = None
                    
                    for encoding in encodings_to_try:
                        try:
                            content = raw_content.decode(encoding)
                            break
                        except UnicodeDecodeError:
                            continue
                    
                    if content is None:
                        # If all encodings fail, use utf-8 with error replacement
                        content = raw_content.decode('utf-8', errors='replace')
                        st.warning("⚠️ File contains some non-standard characters that were replaced. The file should still parse correctly.")
                    
                    with st.spinner("Parsing SWMM5 file..."):
                        parsed_data = optimized_parse_inp(content)
                        st.session_state.sections_data = parsed_data
                        st.session_state.data_source = "uploaded_file"  # Track data source
                        st.session_state.uploaded_filename = uploaded_file.name  # Track filename
                        
                    # Force display immediately
                    st.success(f"✅ File '{uploaded_file.name}' parsed successfully! Found {len(parsed_data)} sections.")
                    
                    # Immediately show sections without waiting for rerun
                    if parsed_data:
                        st.markdown(f"**📂 Sections from uploaded file '{uploaded_file.name}':**")
                        sections_with_data = 0
                        for section_name, df in parsed_data.items():
                            if not df.empty and len(df) > 0:
                                sections_with_data += 1
                                st.write(f"• {section_name} ({len(df)} rows)")
                        st.write(f"Found {sections_with_data} sections with data out of {len(parsed_data)} total sections.")
                        
                        # Clear any existing session state that might interfere
                        if 'selected_section' in st.session_state:
                            st.session_state.selected_section = None
                    
                    st.rerun()
                    
                except Exception as e:
                    st.error(f"Error reading file: {e}")
            else:
                st.error(validation['message'])

        # Use example data button - only show if no file is uploaded
        if not uploaded_file:
            if st.button("📝 Use Example Data", use_container_width=True):
                st.session_state.sections_data = optimized_parse_inp(EXAMPLE_INP)
                st.session_state.data_source = "example_data"  # Track data source
                st.session_state.uploaded_filename = "Example Data"  # Clear filename
                st.success("Example data loaded! (7 sections)")
                st.rerun()

        # Section navigation - ensure sections show after upload
        if st.session_state.get('sections_data'):
            # Create a styled header that looks like the buttons
            current_theme = THEMES.get(st.session_state.theme, THEMES["Gator Nation"])
            sections_style = f"""
            <div style="
                background: {current_theme['gradient']}; 
                color: white; 
                font-weight: 600; 
                border-radius: 10px; 
                padding: 0.7rem 1rem; 
                margin: 15px 0 8px 0; 
                text-align: left; 
                min-height: 45px; 
                display: flex; 
                align-items: center;
                font-size: 0.9rem;
            ">
                <span>📊 Sections</span>
            </div>
            """
            st.markdown(sections_style, unsafe_allow_html=True)
            
            for section_name, df in st.session_state.sections_data.items():
                # Show all sections, but indicate their status
                if not df.empty and len(df) > 0:
                    # Section has data
                    if st.button(f"📋 {section_name} ({len(df)} rows)", use_container_width=True):
                        st.session_state.selected_section = section_name
                        st.rerun()
                else:
                    # Section is empty or has parsing issues
                    if st.button(f"⚠️ {section_name} (empty)", use_container_width=True, disabled=True):
                        pass  # Disabled button for empty sections

        # Documentation button at the bottom
        # Hidden - keep source code functionality without visible button
        # if st.button("📄 Source Code & Documentation", use_container_width=True):
        #     st.session_state.show_docs = not st.session_state.get('show_docs', False)

    # Main content area with theme-based mascot
    if st.session_state.theme == "Oregon State University":
        mascot = "🦫"  # Beaver mascot
    elif st.session_state.theme == "Gator Nation":
        mascot = "🐊"  # Gator mascot
    else:
        mascot = "🏗️"  # Default construction emoji
    
    st.markdown(f'<div class="main-header"><h2>{mascot} SWMM5 Input File Explorer (Inspired by InfoSWMM)</h2></div>', unsafe_allow_html=True)

    # Show documentation information if toggled
    if st.session_state.get('show_docs', False):
        st.markdown("### 📄 Source Code & Documentation")
        st.markdown("""
        This SWMM5 .inp File Viewer application is built using Streamlit and provides an intuitive interface for viewing and analyzing SWMM5 input files.

        ### 🔧 Technical Stack:
        - **Framework**: Streamlit for web application development
        - **Data Processing**: Pandas for file parsing and data manipulation
        - **Visualization**: Plotly Express for interactive charts and graphs
        - **Advanced Grids**: AgGrid for enhanced table functionality with sorting and filtering
        - **Styling**: Custom CSS themes with multiple color schemes

        ### 🚀 Key Features:
        - **File Upload**: Support for .inp and .txt files up to 25MB
        - **Interactive Data Grids**: Sortable, filterable, and selectable data tables
        - **Statistical Analysis**: Built-in statistical calculations for numeric columns
        - **Theme Support**: Multiple professional themes including university color schemes
        - **Responsive Design**: Optimized layout for different screen sizes

        ### 📊 Data Processing:
        - Parses SWMM5 .inp files section by section
        - Handles various data formats and structures
        - Provides error handling for malformed data
        - Supports large datasets with efficient memory usage

        ### 🎨 User Interface:
        - Clean, professional design inspired by InfoSWMM
        - Sidebar navigation for easy section selection
        - Theme customization with consistent styling
        - Interactive elements with hover effects and animations

        ### 📖 About SWMM5:
        **SWMM5** refers to the Storm Water Management Model version 5, a free, open-source software tool developed by the U.S. Environmental Protection Agency (EPA) for simulating hydrology, hydraulics, and water quality in urban stormwater, wastewater, and combined sewer systems. It uses text-based input files with the .inp extension to define model components, such as subcatchments, junctions, conduits, pumps, and simulation options. These .inp files are structured into sections (e.g., [OPTIONS], [SUBCATCHMENTS], [CONDUITS]) with data organized in columns for parameters like area, slope, or flow rates.

        A **"SWMM5 .inp File Viewer"** is a tool or application designed to open, parse, and display the contents of these .inp files in a user-friendly way, often breaking down the sections into readable tables, grids, or column-based views for easier inspection, editing, or analysis without running the full simulation.

        The phrase **"(ala InfoSWMM)"** means "in the style of" or "similar to" InfoSWMM. InfoSWMM is a commercial GIS-integrated extension of SWMM5 (now part of Autodesk's portfolio after acquiring Innovyze), which provides a graphical user interface (GUI) for viewing and managing SWMM5 models. It allows users to visualize .inp file data in tabular formats, with features like column sorting, filtering, and mapping integration—making it more accessible than editing raw text files in a basic editor.

        Overall, **"SWMM5 .inp File Viewer (ala InfoSWMM)"** describes a viewer app or feature that mimics InfoSWMM's intuitive, column-oriented display of SWMM5 input data, likely for tasks like reviewing model setups or extracting specific sections without needing the full InfoSWMM software.
        """)
        st.markdown("---")

    if not st.session_state.get('sections_data') or len(st.session_state.sections_data) == 0:
        st.info("👆 Please upload a SWMM5 .inp file or use the example data to get started.")
        
        st.markdown("### 📖 About This Application")
        st.markdown("""
        This application provides an enhanced viewer for SWMM5 (Storm Water Management Model) .inp files with the following features:

        - **🚀 Fast Parsing**: Optimized Pandas-based parser for large files
        - **📊 Interactive Grids**: Enhanced data viewing with AgGrid
        - **📈 Statistical Analysis**: Built-in tools for numeric data analysis
        - **🎨 Multiple Themes**: Professional styling options
        - **📁 File Validation**: Support for .inp and .txt files up to 25MB
        
        **SWMM5** refers to the Storm Water Management Model version 5, a free, open-source software tool developed by the U.S. Environmental Protection Agency (EPA) for simulating hydrology, hydraulics, and water quality in urban stormwater, wastewater, and combined sewer systems. It uses text-based input files with the .inp extension to define model components, such as subcatchments, junctions, conduits, pumps, and simulation options. These .inp files are structured into sections (e.g., [OPTIONS], [SUBCATCHMENTS], [CONDUITS]) with data organized in columns for parameters like area, slope, or flow rates.

        A **"SWMM5 .inp File Viewer"** is a tool or application designed to open, parse, and display the contents of these .inp files in a user-friendly way, often breaking down the sections into readable tables, grids, or column-based views for easier inspection, editing, or analysis without running the full simulation.

        The phrase **"(ala InfoSWMM)"** means "in the style of" or "similar to" InfoSWMM. InfoSWMM is a commercial GIS-integrated extension of SWMM5 (now part of Autodesk's portfolio after acquiring Innovyze), which provides a graphical user interface (GUI) for viewing and managing SWMM5 models. It allows users to visualize .inp file data in tabular formats, with features like column sorting, filtering, and mapping integration—making it more accessible than editing raw text files in a basic editor.

        Overall, **"SWMM5 .inp File Viewer (ala InfoSWMM)"** describes a viewer app or feature that mimics InfoSWMM's intuitive, column-oriented display of SWMM5 input data, likely for tasks like reviewing model setups or extracting specific sections without needing the full InfoSWMM software. InfoSWMM is being retired by Autodesk due to the retirement of ArcMap by ESRI in 2026.
        """)
        
    else:
        # Show current data source
        data_source = st.session_state.get('data_source', 'unknown')
        filename = st.session_state.get('uploaded_filename', 'Unknown')
        
        if data_source == "uploaded_file":
            st.info(f"📂 Displaying data from uploaded file: **{filename}**")
        elif data_source == "example_data":
            st.info(f"📝 Displaying **Example Data** - Upload a file to view your own data")
        else:
            st.info(f"📊 Displaying loaded data")
            
        # Display section overview
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("📊 Total Sections", len(st.session_state.sections_data))
        
        with col2:
            total_rows = sum(len(df) for df in st.session_state.sections_data.values() if not df.empty)
            st.metric("📝 Total Rows", total_rows)
        
        with col3:
            non_empty_sections = sum(1 for df in st.session_state.sections_data.values() if not df.empty)
            st.metric("✅ Non-Empty Sections", non_empty_sections)

        # Display selected section or all sections
        if st.session_state.get('selected_section') and st.session_state.selected_section in st.session_state.sections_data:
            section_name = st.session_state.selected_section
            df = st.session_state.sections_data[section_name]
            
            if not df.empty:
                # Display section data with AgGrid
                display_data_with_aggrid(df, section_name)
                
                # Statistical analysis section
                st.markdown("---")
                st.markdown("### 📊 Statistical Analysis")
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    # Column selector
                    column_options = df.columns.tolist()
                    selected_column = st.selectbox(
                        "Select Column:",
                        column_options,
                        key=f"column_selector_{section_name}"
                    )
                
                with col2:
                    # Statistic type selector
                    stat_options = ['mean', 'median', 'std', 'min', 'max', 'summary']
                    selected_stat = st.selectbox(
                        "Select Statistic:",
                        stat_options,
                        key=f"stat_selector_{section_name}"
                    )
                
                with col3:
                    # Calculate button
                    if st.button("🔢 Calculate", use_container_width=True):
                        calculate_stats_for_column(df, selected_column, selected_stat)
                        
            else:
                st.warning(f"Section '{section_name}' is empty or could not be parsed.")
                
        else:
            # Show overview of all sections
            st.markdown("### 📋 Section Overview")
            
            for section_name, df in st.session_state.sections_data.items():
                # Only show sections that have data (more than 0 rows)
                if not df.empty and len(df) > 0:
                    st.markdown(f"### 📊 {section_name} ({len(df)} rows)")
                    
                    with st.expander("View Section Details", expanded=False):
                        st.markdown(f"**Columns:** {', '.join(df.columns.tolist())}")
                        st.dataframe(df.head(5), use_container_width=True)
                        
                        if st.button(f"View Full {section_name} Data", key=f"view_{section_name}"):
                            st.session_state.selected_section = section_name
                            st.success(f"Loading full {section_name} data...")
                            st.rerun()


if __name__ == "__main__":
    main()
