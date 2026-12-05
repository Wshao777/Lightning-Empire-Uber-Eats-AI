#!/data/data/com.termux/files/usr/bin/bash
export OWNER_EMAIL="Wshao777opscenter@gmail.com"
export GOOGLE_CLOUD_PROJECT="aidev-40af7"
export GOOGLE_CLOUD_LOCATION="us-central1"
export PORT=8080
python "$HOME/lightning_disaster_hub.py" --serve --port 8080
