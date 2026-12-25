import mysql.connector
import random 
from datetime import date, timedelta
from Database import get_connection

#Connect to MySQL database
mydb = get_connection()

cursor = mydb.cursor()

#Sample data 

statuses = ["Pending","Completed","Cancelled","Shipped"]

#Generate 10,000 records
query = """
    INSERT INTO orders ( Customer_Id, Order_Date, status , Total_Amount) VALUES (%s, %s, %s, %s)
"""
data = []
for i in range(10000):
    Customer_Id = random.randint(1,1000)
    Order_Date = date.today() - timedelta(days=random.randint(1, 365))
    status = random.choice(statuses)
    Total_Amount = round(random.uniform(10.0, 10000.0), 2)

    data.append((
        Customer_Id,
        Order_Date,
        status, 
        Total_Amount
    ))

#insert records in batches
cursor.executemany(query, data)
mydb.commit()
print("10000 records inserted successfully.")

cursor.close()
mydb.close()