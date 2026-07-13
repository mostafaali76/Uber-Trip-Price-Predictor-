import h3
import joblib
import numpy as np
import pandas as pd
from model.nootbooks.equation import equations
from sklearn.decomposition import PCA

pipeline = joblib.load("preprocessing_pipeline.pkl")
model = joblib.load("model.pkl")
equat = equations()

pickup_datetime = input("Enter the date in format : %Y-%m-%d %H:%M:%S UTC ")
pickup_longitude = int(input("\nEnter pickup long."))
pickup_latitude = int(input("\nEnter pickup lat."))
dropoff_longitude = int(input("\nEnter dropoff long."))
dropoff_latitude = int(input("\nEnter dropoff lat."))
passenger_count = int(input("\nEnter passengers count."))


def feature_optimization(
    pickup_datetime,
    pickup_longitude,
    pickup_latitude,
    dropoff_longitude,
    dropoff_latitude,
    passenger_count,
):
    data = {
        "pickup_datetime": "",
        "pickup_longitude": 0,
        "pickup_latitude": 0,
        "dropoff_longitude": 0,
        "dropoff_latitude": 0,
        "passenger_count": 0,
    }

    data["distance_travelled"] = equat.haversine_distance(
        data["pickup_latitude"],
        data["pickup_longitude"],
        data["dropoff_latitude"],
        data["dropoff_longitude"],
    )
    ############################################################################################################
    data["bearing"] = equat.calculate_bearing(
        data["pickup_latitude"],
        data["pickup_longitude"],
        data["dropoff_latitude"],
        data["dropoff_longitude"],
    )
    ############################################################################################################
    data["pickup_datetime"] = pd.to_datetime(
        data["pickup_datetime"], format="%Y-%m-%d %H:%M:%S UTC"
    )
    data["year"] = data["pickup_datetime"].dt.year
    data["month"] = data["pickup_datetime"].dt.month
    data["day"] = data["pickup_datetime"].dt.day
    data["hour"] = data["pickup_datetime"].dt.hour
    ############################################################################################################
    # Combine both into a single series to find the true global center
    all_lats = pd.concat([data["pickup_latitude"], data["dropoff_latitude"]])
    all_lons = pd.concat([data["pickup_longitude"], data["dropoff_longitude"]])
    dataset_center_lat = all_lats.median()
    dataset_center_lon = all_lons.median()
    data["pickup_to_center_distance"] = equat.haversine_distance(
        data["pickup_latitude"],
        data["pickup_longitude"],
        dataset_center_lat,
        dataset_center_lon,
    )
    data["dropoff_to_center_distance"] = equat.haversine_distance(
        data["dropoff_latitude"],
        data["dropoff_longitude"],
        dataset_center_lat,
        dataset_center_lon,
    )
    ############################################################################################################
    # Returns True (1) if day is Saturday (5) or Sunday (6), otherwise False (0)
    data["weekend"] = data["pickup_datetime"].dt.dayofweek.isin([5, 6]).astype(int)
    ############################################################################################################
    day_of_week = data["pickup_datetime"].dt.dayofweek
    is_weekday = day_of_week < 5
    is_rush_hour = data["hour"].isin([7, 8, 9, 16, 17, 18]).astype(int)
    data["rushhour"] = (is_rush_hour & is_weekday).astype(int)
    ############################################################################################################
    data["pickup_hex_8"] = [
        h3.latlng_to_cell(lat, lon, 8)
        for lat, lon in zip(data["pickup_latitude"], data["pickup_longitude"])
    ]  ############################################################################################################
    theta = np.pi / 4
    data["pickup_lat_rot45"] = data["pickup_longitude"] * np.sin(theta) + data[
        "pickup_latitude"
    ] * np.cos(theta)
    data["pickup_lon_rot45"] = data["pickup_longitude"] * np.cos(theta) - data[
        "pickup_latitude"
    ] * np.sin(theta)
    ############################################################################################################
    pca = PCA(n_components=2)
    # Fit on pickup coordinates and transform them
    pickup_pca = pca.fit_transform(data[["pickup_latitude", "pickup_longitude"]])
    data["pickup_pca1"] = pickup_pca[:, 0]
    data["pickup_pca2"] = pickup_pca[:, 1]
    ############################################################################################################
    # If the delta is tiny, they stayed in the immediate neighborhood cluster
    data["is_local_trip"] = (
        (abs(data["pickup_latitude"] - data["dropoff_latitude"]) < 0.01)
        & (abs(data["pickup_longitude"] - data["dropoff_longitude"]) < 0.01)
    ).astype(int)

    return data


data = feature_optimization(
    pickup_datetime,
    pickup_longitude,
    pickup_latitude,
    dropoff_longitude,
    dropoff_latitude,
    passenger_count,
)

prepared = pd.DataFrame(data)
preprocessed = pipeline.transform(data)
model.predict(preprocessed)
