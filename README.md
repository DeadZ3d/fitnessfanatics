Fitness Fanatics is a user-friendly Web Application that can help people who are starting or may want to start working out. The application does give a workout and meal plan based on preferences of the user. It will be as much adapted as possible to the user's preferences and also will be as accurate as possible.

~Requirements for the application: 

- IDE (of your choice)
- Python Installed on your local machine

~Steps to Run the Application:

- Download the project or clone the repository
- Open up PowerShell
- Inside the folder where you downloaded the repository write the following commands
  - python -m venv .venv
  - .venv\Scripts\Activate.ps1
  - Note: If you are using something different from PowerShell, you can try the following commands based on the terminal that you are using.
        - CMD (Windows) -- .\venv\Scripts\activate.bat
        - GIT Bash -- source venv/Scripts/activate
        - Mac -- source venv/bin/activate
- Install the projects dependencies
  - pip install -r requirements.txt
- On root directory create a .env file
  - In there you are going to put the SECRET_KEY used to connect the database
  - On the terminal write this code down, in order to generate a random SECRET_KEY 
    - python -c --"import secrets; print(secrets.token_hex(32))"
- Open the .env file and enter the generated value into a variable
    - SECRET_KEY=your-generated-key-here
    - NOTE: 1) Make sure you have already installed python-dotenv, if not run pip install python-dotenv
          2) On the file database_config.py make sure these lines are at the top of the file
              from dotenv import load_dotenv 
              load_dotenv()            

- Run the application with the command and also creating the tables
  - flask --app main init-db


For more information or you may need help with any of the steps:
https://docs.github.com/en/repositories/creating-and-managing-repositories/cloning-a-repository
https://docs.python.org/3/library/venv.html
https://flask.palletsprojects.com/en/stable/config/#SECRET_KEY
