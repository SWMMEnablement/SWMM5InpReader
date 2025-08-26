# SWMM5 .inp File Viewer (Enhanced)

## Overview

This is a Streamlit-based web application designed to view and analyze SWMM5 (Storm Water Management Model) .inp files. SWMM5 is a widely-used EPA software for urban drainage and stormwater modeling. The application provides an enhanced interface for parsing, visualizing, and analyzing SWMM5 input files with interactive data grids, charts, and multiple theme options.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **Framework**: Streamlit - chosen for rapid development of data applications with minimal frontend code
- **UI Components**: Custom themed interface with multiple color schemes (Ocean Blue, Forest Green, Professional Blue)
- **Data Display**: Interactive data grids using st_aggrid for enhanced table functionality with sorting, filtering, and selection capabilities
- **Visualization**: Plotly Express for interactive charts and data visualization
- **Layout**: Wide layout configuration optimized for data-heavy applications

### Data Processing Architecture
- **File Parsing**: Custom SWMM5 .inp file parser to extract structured data from specialized hydraulic modeling file format
- **Data Handling**: Pandas DataFrames for efficient data manipulation and analysis
- **File I/O**: StringIO for in-memory file processing and handling uploaded files

### Error Handling and Fallbacks
- **Graceful Degradation**: Fallback mechanisms for missing dependencies (st_aggrid import handling)
- **Exception Management**: Try-catch blocks for Streamlit API exceptions and configuration errors

### Configuration Management
- **Theme System**: Centralized theme configuration with support for multiple color schemes
- **Page Configuration**: Streamlit page settings for title, icon, and layout optimization

## External Dependencies

### Core Dependencies
- **streamlit**: Web application framework for data science applications
- **pandas**: Data manipulation and analysis library
- **numpy**: Numerical computing library
- **plotly.express**: Interactive visualization library

### Optional Enhanced Dependencies
- **streamlit-aggrid**: Advanced data grid component for enhanced table interactions (with fallback handling)

### Python Standard Library
- **io.StringIO**: For in-memory string buffer operations
- **inspect**: For code introspection capabilities
- **random**: For potential data sampling or randomization features

### File Format Support
- **SWMM5 .inp files**: Specialized input format for EPA's Storm Water Management Model software