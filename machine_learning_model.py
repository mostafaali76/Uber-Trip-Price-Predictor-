import math

# model predictor module for ahmed to link his model
def get_fare_estimate(plat, plon, dlat, dlon, hr, day, mth, wkend, rush, dist):
    # temporary baseline math for testing layout before loading ml file
    base_charge = 3.00
    per_km_charge = 2.25
    
    calculated_estimate = base_charge + (dist * per_km_charge)
    
    # peak adjustment when the uber driver is in rush hours
    if rush == 1:
        calculated_estimate = calculated_estimate * 1.40
        
    return round(calculated_estimate, 2)