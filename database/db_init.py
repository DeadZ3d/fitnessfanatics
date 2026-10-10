import sqlite3

conn = sqlite3.connect('database.db')

with open ('tables_created.sql') as f, open ('tables_inserted.sql') as g:
     conn.executescript(f.read())

     conn.executescript(g.read())

cur = conn.cursor()


conn.commit()
conn.close()

print('Database initialized successfully.Tables created.')