from os import environ as env
import mysql.connector

class SQLManager:
    def __init__(self):
        self.USER = env.get("USER")
        self.HOST = env.get("HOST")
        self.DATABASE = env.get("MYSQL_DATABASE")
        self.password = env.get("MYSQL_PASSWORD", "")

        self.connect()

    def connect(self):
        print("Connecting to SQL server...")
        self.connection = mysql.connector.connect(user=self.USER, password=self.password, host=self.HOST, database=self.DATABASE)
        self.cursor = self.connection.cursor(buffered=True)
        print(f"Connected to database at {self.HOST}")

    def close(self):
        print("Closing DB connection")
        self.cursor.close()
        self.connection.close()

class SQLHelper:
    def call_query(self, manager: SQLManager, query: str):
        try:
            manager.cursor.execute(query)
        except mysql.connector.errors.OperationalError:
            manager.connect()
            manager.cursor.execute(query)

    def create_store(self, manager: SQLManager, store_id: str, store_name: str) -> None:
        print(f"Creating a new store with ID {store_id} and name {store_name}..")
        print("Verifying store does not already exist..")
        query = f"SELECT * FROM StoreDetails WHERE StoreID = '{store_id}';"
        self.call_query(manager, query)
        rows = manager.cursor.fetchall()
        if len(rows) > 0:
            print("Store exists, please try a different ID value")
            return

        query = f"INSERT INTO StoreDetails VALUES ('{store_id}', '{store_name}')"
        self.call_query(manager, query)
        manager.connection.commit()
        print("New store was added successfully")

    def create_new_shift(self, manager: SQLManager, store_id: str, date: str, ld, do, tl, sd, el) -> int | None:
        # Check that there isn't already a shift for that date
        check_query = f"SELECT * FROM ShiftDetails WHERE StoreID = '{store_id}' AND Date = '{date.split('T')[0]}'"
        self.call_query(manager, check_query)
        rows = manager.cursor.fetchall()
        if len(rows) > 0:
            print("Shift already exists, returning")
            return 
        
        # Get the most recent ID
        get_id_query = f"SELECT ShiftID FROM ShiftDetails ORDER BY ShiftID DESC LIMIT 1"
        self.call_query(manager, get_id_query)
        rows = manager.cursor.fetchall()
        new_id = 1
        if len(rows) > 0:
            new_id = rows[0][0] + 1 # type: ignore

        create_query = f"INSERT INTO ShiftDetails (StoreID, Date, LeaderData, DirectorsOncall, TruckLeader, SafeData, ERQALeader, BreakfastDPID, LunchDPID, DinnerDPID) VALUES ('{store_id}', '{date.split('T')[0]}', '{ld}', '{do}', '{tl}', '{sd}', '{el}', {new_id * 3}, {new_id * 3 + 1}, {new_id * 3 + 2})"
        print(create_query)
        self.call_query(manager, create_query)
        manager.connection.commit()
        print("New shift saved successfully")
        return int(new_id)
        
    def save_daypart_data(self, manager: SQLManager, store_id: str, date: str, daypart: str, position_data: list[str], people_data: dict[str, list],
                          leader_data: list[list[str]], directors_oncall: str, truck_leader: str, safe_data: list[list[str]], erqa_leader: str) -> bool:
        # Get ID of provided daypart
        get_query = f"SELECT BreakfastDPID, LunchDPID, DinnerDPID FROM ShiftDetails WHERE StoreID = '{store_id}' AND Date = '{date.split('T')[0]}'"
        self.call_query(manager, get_query)
        rows = manager.cursor.fetchall()
        # Format JSON data
        ld = str(leader_data).replace("'", '"')
        sd = str(safe_data).replace("'", '"')
        do = str(directors_oncall).replace("'", '"')
        tl = str(truck_leader).replace("'", '"')

        if len(rows) > 0:
            if daypart == "Breakfast":
                dpid = rows[0][0] #type: ignore
            elif daypart == "Lunch":
                dpid = rows[0][1] #type: ignore
            else:
                dpid = rows[0][2] #type: ignore

            update_shift_query = f"UPDATE ShiftDetails SET LeaderData = '{ld}', SafeData = '{sd}', DirectorsOncall = '{do}', TruckLeader = '{tl}', ERQALeader = '{erqa_leader}' WHERE StoreID = '{store_id}' AND Date = '{date.split('T')[0]}'"
            self.call_query(manager, update_shift_query)
            manager.connection.commit()
        else:
            id = self.create_new_shift(manager, store_id, date, ld, do, tl, sd, erqa_leader)
            if not id:
                print("Something went wrong creating a new shift")
                return False

            update_shift_query = f"UPDATE ShiftDetails SET LeaderData = '{ld}', DirectorsOncall = '{do}', TruckLeader = '{tl}', SafeData = '{sd}', ERQALeader = '{erqa_leader}' WHERE StoreID = '{store_id}' AND Date = '{date.split('T')[0]}'"
            self.call_query(manager, update_shift_query)
            manager.connection.commit()
            if daypart == "Breakfast":
                dpid = id * 3
            elif daypart == "Lunch":
                dpid = id * 3 + 1
            else:
                dpid = id * 3 + 2

        # Update the daypart if it exists, otherwise create a new one
        get_dp_query = f"SELECT * FROM DaypartData WHERE DaypartID = {dpid}"
        self.call_query(manager, get_dp_query)
        rows = manager.cursor.fetchall()
        pos_data = str(position_data).replace("'", '"')
        peo_data = str(people_data).replace("'", '"')
        if len(rows) > 0:
            query = f"UPDATE DaypartData SET PositionData = '{pos_data}', PeopleData = '{peo_data}' WHERE DaypartID = {dpid}"
        else:
            query = f"INSERT INTO DaypartData (DaypartID, PositionData, PeopleData) VALUES ({dpid}, '{pos_data}', '{peo_data}')"
        self.call_query(manager, query)
        manager.connection.commit()
        print("Daypart saved")
        return True

    def get_daypart_data(self, manager: SQLManager, store_id: str, date: str):
        get_query = f"SELECT BreakfastDPID, LunchDPID, DinnerDPID, LeaderData, DirectorsOncall, TruckLeader, SafeData, ERQALeader FROM ShiftDetails WHERE StoreID = '{store_id}' AND Date = '{date.split('T')[0]}'"
        self.call_query(manager, get_query)
        rows = manager.cursor.fetchall()
        if len(rows) == 0:
            return {}
        
        bf, lu, di, ld, do, tl, sd, e = rows[0]
        data = {
            "Leaders": ld,
            "Directors": do,
            "Truck": tl,
            "Safes": sd,
            "ERQA": e,
            "Breakfast": [],
            "Lunch": [],
            "Dinner": [],
        }
        
        get_query = f"SELECT PeopleData FROM DaypartData WHERE DaypartID = {bf}"
        self.call_query(manager, get_query)
        row = manager.cursor.fetchall()
        if len(row) > 0:
            data["Breakfast"] = row[0] #type: ignore

        get_query = f"SELECT PeopleData FROM DaypartData WHERE DaypartID = {lu}"
        self.call_query(manager, get_query)
        row = manager.cursor.fetchall()
        if len(row) > 0:
            data["Lunch"] = row[0] #type: ignore

        get_query = f"SELECT PeopleData FROM DaypartData WHERE DaypartID = {di}"
        self.call_query(manager, get_query)
        row = manager.cursor.fetchall()
        if len(row) > 0:
            data["Dinner"] = row[0] #type: ignore

        get_query = f"SELECT "

        return data