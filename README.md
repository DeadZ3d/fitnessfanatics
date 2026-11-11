# Fitness Fanatics

A simple web app for people who are starting to work out. It gives you a workout plan and a weekly meal plan based on your goal.

## What you need

- Python 3 installed
- A code editor (VS Code, PyCharm, etc.)

## Setup (do this once)

**1. Open a terminal inside the project folder** (the folder that contains `main.py`).

**2. Create a virtual environment:**
```
python -m venv .venv
```

**3. Turn it on:**

| Terminal | Command |
|---|---|
| PowerShell (Windows) | `.venv\Scripts\Activate.ps1` |
| Command Prompt (Windows) | `.venv\Scripts\activate.bat` |
| Git Bash | `source .venv/Scripts/activate` |
| Mac / Linux | `source .venv/bin/activate` |

You should now see `(.venv)` at the start of your terminal line.

> PowerShell says "running scripts is disabled"? Run this once, then try step 3 again:
> `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`

**4. Install what the app needs:**
```
pip install -r requirements.txt
```

**5. Create a file named `.env`** in the same folder as `main.py`.
Make it in your code editor (New File, named exactly `.env`) and put this inside:
```
SECRET_KEY=paste-your-key-here
USDA_API_KEY=paste-your-usda-key-here
```

- To get a `SECRET_KEY`, run this and paste the result:
  ```
  python -c "import secrets; print(secrets.token_hex(32))"
  ```
- To get a `USDA_API_KEY` (free, used for meal plan nutrition data), sign up at https://fdc.nal.usda.gov/api-key-signup.
  You can leave this line out, but the app then uses a shared key that is limited to 30 requests per hour.
- Never share your keys or upload the `.env` file. It is already ignored by Git.

**6. Create the database tables** (only if there is no `database/fitnessfanatics.db` file):
```
flask --app main init-db
```

## Run the app

```
python main.py
```

Then open http://127.0.0.1:5000 in your browser. Press `Ctrl+C` in the terminal to stop it.

## Using the app

1. Click **Register** and create an account. Weight is in **pounds** and height is in **inches**.
2. Log in and answer the setup questions.
3. Use the menu on the left:
   - **Home**: your current goal.
   - **Workouts**: pick a muscle group to get a workout.
   - **Meal Plan**: your meal plan for the week.
   - **Food Search**: look up nutrition for any food.
   - **Profile & Goals**: change your goal, experience, equipment and workout length.

## Optional meal planner commands

| Command | What it does |
|---|---|
| `flask --app main fetch-foods` | Downloads nutrition info for all planner foods ahead of time, so pages load faster. |
| `flask --app main upgrade-meal-tables` | Only needed if you have an older database that was made before the meal planner existed. It never deletes users, goals or exercises. |

## Something not working?

- **Meal plan foods show "est."**: USDA could not be reached or your hourly limit ran out. Add your own `USDA_API_KEY`, wait a bit, and click "Give me a different plan".
- **A "no such column" error on the Meal Plan page**: run `flask --app main upgrade-meal-tables`.
- **The app cannot find your keys**: make sure `.env` sits next to `main.py` and is named exactly `.env` (not `.env.txt`).

## More help

- Cloning a repository: https://docs.github.com/en/repositories/creating-and-managing-repositories/cloning-a-repository
- Virtual environments: https://docs.python.org/3/library/venv.html
- Flask SECRET_KEY: https://flask.palletsprojects.com/en/stable/config/#SECRET_KEY
