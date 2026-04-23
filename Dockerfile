# Dockerfile for Hugging Face Spaces

FROM python:3.9-slim

# Create user to run the app
RUN useradd -m -u 1000 user
USER user
ENV HOME=/home/user \
	PATH=/home/user/.local/bin:$PATH

WORKDIR $HOME/app

# Copy requirement files and install
COPY --chown=user requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY --chown=user . .

# Expose ports
EXPOSE 8000
EXPOSE 8501

# Start script to run both backend and frontend
COPY --chown=user start.sh .
RUN chmod +x start.sh

CMD ["./start.sh"]
