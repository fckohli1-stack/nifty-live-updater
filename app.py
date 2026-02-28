import requests
import pandas as pd
import schedule
import time
from flask import Flask
import os

app = Flask(__name__)

# YOUR CSVTOAPI ENDPOINT
CSVTOAPI_URL = "https://csvtoapi.dev/api/v1/jcjbg9"
NSE_API_BASE = "http://nse-api-khaki.vercel.app/api/stock/"

def update_live_prices():
    print("🔄 Fetching live prices...")
    try:
        # Read your current CSV API
        df = pd.read_csv(CSVTOAPI_URL)
        
        updated_count = 0
        for idx, row in df.iterrows():
            ticker = str(row['Ticker']).upper()
            try:
                resp = requests.get(f"{NSE_API_BASE}{ticker}", timeout=3)
                if resp.status_code == 200:
                    data = resp.json()
                    df.at[idx, 'Current_Price_Rs'] = data['ltp']
                    df.at[idx, 'Live_Change_%'] = data['change']
                    df.at[idx, 'Live_Volume'] = data.get('volume', 0)
                    updated_count += 1
            except:
                pass  # Skip errors
        
        # SAVE BACK (for demo - production: Google Sheets/Airtable)
        df.to_csv('/tmp/live_nifty500.csv', index=False)
        print(f"✅ Updated {updated_count}/{len(df)} stocks @ {time.ctime()}")
        
    except Exception as e:
        print(f"❌ Error: {e}")

@app.route('/')
def status():
    return {
        "status": "LIVE - Updates every 5 mins",
        "last_update": time.ctime(),
        "api_source": CSVTOAPI_URL
    }

if __name__ == "__main__":
    schedule.every(5).minutes.do(update_live_prices)
    update_live_prices()  # First run
    app.run(host='0.0.0.0', port=int(os.environ.get("PORT", 5000)))
