@echo off
cd /d %~dp0..
call .venv\Scripts\activate.bat
streamlit run ui/streamlit_app.py --server.port 8501 --server.address 127.0.0.1
