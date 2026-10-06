import pyodbc

conn = pyodbc.connect('Driver={SQL Server};SERVER=Eltoni;DATABASE=fitnessfanatics;')

cursor = conn.cursor()

cursor.execute('select * from exercises')

for row in cursor.fetchall():
    print(row)