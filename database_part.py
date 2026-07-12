import sqlite3
from datetime import datetime

# database function for yassin to add sqlite 
def save_ride_data(p_lat, p_lon, d_lat, d_lon, time_stamp, dist, hr, day, mth, wkend, rush, price):
    #  code here
    print("--- database save triggered ---")
    print(f"logged ride record at {datetime.now()} | fare: {price}")