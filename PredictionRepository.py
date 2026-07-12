from DatabaseConnection import DatabaseConnection
class PredictionRepository:

    def __init__(self,dbconn):
        self.dbconn=dbconn


    def save(self,pickup_lat ,pickup_lon ,dropoff_lat ,dropoff_lon,
        dist, hr, day, mth, wkend, rush ,predicted_fare ,timestamp_of_prediction ):

        query= """INSERT INTO predictions(pickup_lat ,pickup_lon ,dropoff_lat ,dropoff_lon,
        dist, hr, day, mth, wkend, rush,predicted_fare ,timestamp_of_prediction)  VALUES
        (?,?,?,?,?,?,?,?,?,?,?,?)  """

        tuples= (pickup_lat ,pickup_lon ,dropoff_lat ,dropoff_lon,
        dist, hr, day, mth, wkend, rush ,predicted_fare ,timestamp_of_prediction )

        conn= self.dbconn.get_connection()
        cursor=conn.cursor()
        cursor.execute(query,tuples)
        conn.commit()
        cursor.close()
        conn.close()
