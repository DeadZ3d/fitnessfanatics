import sqlite3

# SQL queries to execute

conn = sqlite3.connect('database.db')

with open ('tables_created.sql') as f, open ('tables_inserted.sql') as g:
     conn.executescript(f.read()) # Query to create the tables

     conn.executescript(g.read()) # Query to populate some of the tables

cur = conn.cursor()


conn.commit()
conn.close()

print('Database initialized successfully.Tables created.')