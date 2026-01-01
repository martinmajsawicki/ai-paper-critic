#!/bin/bash

# 1. Go to the folder where this script is located
cd "$(dirname "$0")"

# 2. Turn on the "safety bubble" (virtual environment)
source venv/bin/activate

# 3. Run the application
python cli.py

# 4. Keep the window open if the app crashes, so you can see the error
# (This waits for you to press a key before closing)
echo ""
echo "Application finished. Press any key to close this window..."
read -n 1
