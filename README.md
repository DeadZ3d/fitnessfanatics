# fitnessfanatics


Fitness Fanatics is a user-friendly Web Application that can help people who are starting or may want to start working out.
The application does give a workout and meal plan based on preferences of the user. It will 
be as much adapted as possible to the user's preferences and also will be
as accurate as possible.


Requirements for the application: IDE (of your choice), Microsoft SQL Server (The version that I have installed
is 17, if you have a different version check the steps below how to solve it).

Steps to Run the Application: 

1) Open the terminal
2) Run python ./requirements.txt (this will install all the necessary libraries needed)
3) Open Microsoft SQL Sever
4) In the database directory run all the SQL queries in order to create the database
5) Open terminal and run python application.py


In case you are having troubles trying to connect the database server
with the application check application.py line number 12,
the name after // will be your server name which will be different from mine
in order to fix this problem simply run a "Select @@SERVERNAME" in your SQL
Server and chance the name to the corresponding name.
Also, you may have a different SQL Server Driver installed in your computer.
to check that you can run a test file 

import pyodbc
for driver in pyodbc.drivers():
    print(driver)

After, this check what the version of your driver is and make the necessary changes 
to line 14 after 'Driver +'

If you do not have MSQL Server installed use the following link: https://www.microsoft.com/en-us/sql-server/sql-server-downloads
SQL Server installation guide: https://learn.microsoft.com/en-us/sql/database-engine/install-windows/install-sql-server?view=sql-server-ver17
