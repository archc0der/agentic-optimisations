#!/bin/bash
# Start backend in background
uvicorn backend:app --host 0.0.0.0 --port 8000 &
# Wait for it to start
sleep 5
# Start frontend on default HF Spaces port 7860
streamlit run app.py --server.port 7860 --server.address 0.0.0.0
