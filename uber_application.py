import streamlit as st
import folium
from streamlit_folium import st_folium
import datetime as dt
import math

# imporring  Eng. Yassin & Emg. Ahmed's files
from database_part import save_ride_data
from machine_learning_model import get_fare_estimate

st.set_page_config(page_title="Uber Application", layout="wide")

# the map coordinates clicking
if "start_loc" not in st.session_state:
    st.session_state.start_loc = None
if "end_loc" not in st.session_state:
    st.session_state.end_loc = None

#tghis to calculate the shortest distance on a sphere's surface(earth) 
def get_distance(lat1, lon1, lat2, lon2):  #bet.  pick up and drop off points
    #  haversine formula i researched 
    r = 6371.0  #radius of the earth
    
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)
    
    a = (math.sin(delta_phi / 2) ** 2 +
         math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2) ** 2)
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    
    return round(r * c, 2)

#  text customisation for the app
st.title("UBER TRIP PRICE PREDICTOR")
st.subheader("\nWhat's the idea of our app?")
st.write("It's an  app, where you click on the map on the left to select your pick up and drop off points\n when you order an uber driver, then we'll predict the price for you.\n-------------------------------------------\n")


col1, col2 = st.columns([5, 3])

with col1:
    st.write("Route Configuration Canvas")
    
    # importing alex map with default coordn's 
    mymap = folium.Map(location=[31.2001, 29.9187], zoom_start=12) #based on my research, these locs are suitable
                                                                   #for showing alex map clearly
    
    if st.session_state.start_loc:
        folium.Marker(st.session_state.start_loc, tooltip="Pickup", icon=folium.Icon(color="green")).add_to(mymap)
    if st.session_state.end_loc:
        folium.Marker(st.session_state.end_loc, tooltip="Dropoff", icon=folium.Icon(color="red")).add_to(mymap)
        folium.PolyLine([st.session_state.start_loc, st.session_state.end_loc], color="blue", weight=3).add_to(mymap)
        
    mymap.add_child(folium.LatLngPopup())
    map_output = st_folium(mymap, width=700, height=450, key="alex_map")
    
    # clicking inputs 
    if map_output and map_output.get("last_clicked"):
        click = (map_output["last_clicked"]["lat"], map_output["last_clicked"]["lng"])
        
        if st.session_state.start_loc is None:
            st.session_state.start_loc = click
            st.rerun()
        elif st.session_state.end_loc is None and click != st.session_state.start_loc:
            st.session_state.end_loc = click
            st.rerun()
            
    if st.button("Clear Map Marks"):
        st.session_state.start_loc = None
        st.session_state.end_loc = None
        st.rerun()

with col2:
    st.subheader("Trip Attributes")
    
    txt_p = st.session_state.start_loc if st.session_state.start_loc else "Waiting for map selection..."
    txt_d = st.session_state.end_loc if st.session_state.end_loc else "Waiting for map selection..."
    
    st.info(f"Pickup Points: {txt_p}")
    st.info(f"Dropoff Points: {txt_d}")
    
    # date and time inputs
    sub_c1, sub_c2 = st.columns(2)
    with sub_c1:
        d_input = st.date_input("Ride Date", dt.date.today())
    with sub_c2:
        t_input = st.time_input("Departure Time", dt.time(12, 0))
        
    full_dt = dt.datetime.combine(d_input, t_input)
    st.write("---")
    
    if st.button("Process Price Assessment", type="primary", use_container_width=True):
        if st.session_state.start_loc and st.session_state.end_loc:
            plat, plon = st.session_state.start_loc
            dlat, dlon = st.session_state.end_loc
            
            # feature extraction 
            calculated_km = get_distance(plat, plon, dlat, dlon)
            
            h_val = full_dt.hour
            d_val = full_dt.day
            m_val = full_dt.month
            
            is_wknd = 1 if full_dt.weekday() >= 5 else 0
            rush_hour = 1 if (7 <= h_val <= 10 or 16 <= h_val <= 19) else 0
            
            # call Eng. Ahmed's function
            pred_fare = get_fare_estimate(plat, plon, dlat, dlon, h_val, d_val, m_val, is_wknd, rush_hour, calculated_km)
            
            # call Eng. Yasspn's function
            save_ride_data(plat, plon, dlat, dlon, full_dt, calculated_km, h_val, d_val, m_val, is_wknd, rush_hour, pred_fare)
            
            # prediction results display
            st.success("Trip calculations done.")
            res1, res2 = st.columns(2)
            res1.metric(label="Calculated trip distance", value=f"{calculated_km} KM")
            res2.metric(label="Estimated total price", value=f"${pred_fare}")
            
            if rush_hour == 1:
                st.warning("There's a rush hour traffic included in price.")
        else:
            st.error("Error: Missing coordinates. click on twopoint locations on the map on the lwft ")