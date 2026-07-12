import sqlite3
class DatabaseConnection:

    def __init__(self):
        self.db_path="uber.db"
        self._create_table()


    def _create_table(self):
        query= """CREATE TABLE IF NOT EXISTS predictions (
        id INTEGER PRIMARY KEY,
        pickup_lat REAL,
        pickup_lon REAL,
        dropoff_lat REAL,
        dropoff_lon REAL,
        dist REAL,
        hr INTEGER,
        day INTEGER, 
        mth INTEGER, 
        wkend INTEGER, 
        rush INTEGER,
        predicted_fare REAL,
        timestamp_of_prediction TEXT ); """

        conn=self.get_connection()
        cursor=conn.cursor()
        cursor.execute(query)
        conn.commit()
        cursor.close()
        conn.close()



    def get_connection(self):
        return sqlite3.connect(self.db_path)



