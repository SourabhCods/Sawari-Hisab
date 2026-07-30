from init import cursor

cursor.execute("""

    CREATE TABLE IF NOT EXISTS rideDetails(
        id INTEGER PRIMARY KEY,
        pickup_location TEXT,
        drop_location TEXT,
        fare FLOAT,
        miscellaneous FLOAT
    )

""")
