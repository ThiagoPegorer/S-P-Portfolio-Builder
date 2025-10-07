# S&P500 Portfolio

This project was developed as part of the Software Development Final Project course.

It allows users to analyze an investment portfolio composed of stocks from the S&P 500 index, both through a graphical dashboard and a command-line interface.


## Project Goal
The aim of this project is to provide an easy-to-use tool for portfolio analysis.

Users can select S&P 500 tickers, allocate dollar amounts, choose a historical date range, and evaluate their portfolio performance in terms of returns, risk, and diversification.

1. **Object-Oriented Programming (OOP)**  
   - Core services are implemented as classes:  
     - `PortfolioEngine` (portfolio construction)  
     - `MetricsService` (risk/return metrics)  
     - `CorrelationService` (correlation analysis)  
     - `PlotService` (charts)

2. **Web Interface (GUI)**  
   - Built with Streamlit (`app/ui/web.py`).  
   - Provides interactive inputs, tables, and charts.

3. **Command Line Interface (CLI)**  
   - Implemented in `app/cli.py`.  
   - Allows running portfolio analysis directly from the terminal.

## Project Structure

SNP500_Portfolio/
/ requirements.txt
/ README.md
/ app/
  cli.py # CLI entry point
  core/ # portfolio_engine.py, metrics.py, correlation.py and plots.py
  data/ # provider.py, yfinance_provider.py and sp500_ticker.csv
  ui/ #web.py
/ Documentation #pdf file

## Setup & Run

1. **Create a Virtual Environment (Recommended)**
```bash
python -m venv venv
source venv/bin/activate   # Linux/Mac
venv\Scripts\activate      # Windows
```

1. **Install libraries**
```bash
pip install -r requirements.txt
```

2. **Run streamlit dashboard**
```bash
python -m streamlit run app/ui/web.py
```

3. **Run CLI**
```bash
python -m app.cli --tickers AAPL MSFT NVDA --values 500 300 200 --start 2024-01-01 --end 2024-06-01 --rf 2.0
```












