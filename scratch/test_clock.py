import time
from datetime import datetime

print("Starting clock test loop...")
for i in range(5):
    print(f"Current datetime: {datetime.now()}")
    time.sleep(2)
