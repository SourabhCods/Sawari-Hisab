import sqlite3

from fastapi import Depends, FastAPI

from schema import RideDetails
from service import conclude_summary

app = FastAPI()


# Create a dependency to yield a database cursor
def get_db():
    conn = sqlite3.connect("rideDetails.db")
    cursor = conn.cursor()
    try:
        yield cursor
        conn.commit()
    finally:
        cursor.close()
        conn.close()


@app.post("/")
def summarize_ride(ride_details: RideDetails, cursor=Depends(get_db)):
    return conclude_summary(ride_details.data, cursor)
