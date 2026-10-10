CREATE TABLE IF NOT EXISTS exercises(
	 exercise_ID INTEGER PRIMARY KEY AUTOINCREMENT,
	 exercise_name TEXT not null,
	 muscle_group TEXT not null,
	 exercise_description TEXT not null,
	 video_url BLOB
);


CREATE TABLE IF NOT EXISTS users(
	 users_ID INTEGER PRIMARY KEY AUTOINCREMENT,
	 first_name TEXT NOT NULL,
	 last_name TEXT NOT NULL,
	 gender TEXT,
	 age INTEGER,
	 weight REAL,
	 height REAL,
	 account_created CURRENT_DATE
);


CREATE TABLE IF NOT EXISTS user_authentication(
	authentication_ID INTEGER PRIMARY KEY AUTOINCREMENT,
	user_email TEXT NOT NULL,
	hashed_password TEXT NOT NULL,
	id_user INTEGER,
	FOREIGN KEY (id_user) REFERENCES users(users_ID)
);


CREATE TABLE IF NOT EXISTS goal(
	goal_ID INTEGER PRIMARY KEY AUTOINCREMENT,
	goal_type TEXT,
	target_value INTEGER,
	start_value INTEGER,
	start_date DATE,
	deadline DATE,
	status TEXT,
	id_users INTEGER,
	FOREIGN KEY (id_users) REFERENCES users(users_ID)
);


CREATE TABLE IF NOT EXISTS meal_plan(
	meal_plan_ID INTEGER PRIMARY KEY AUTOINCREMENT,
	meal_plan_name TEXT,
	id_goal INTEGER,
	FOREIGN KEY (id_goal) REFERENCES goal(goal_ID)
);


CREATE TABLE IF NOT EXISTS meal_log(
	meal_log_ID INTEGER PRIMARY KEY AUTOINCREMENT,
	meal_type TEXT,
	date_taken DATE,
	userID INTEGER,
	FOREIGN KEY (userID) REFERENCES users(users_ID)
);

CREATE TABLE IF NOT EXISTS foods_log(
	eaten_id INTEGER PRIMARY KEY AUTOINCREMENT,
	quantity INTEGER,
	log_meal INTEGER,
	FOREIGN KEY (log_meal) REFERENCES meal_log(meal_log_ID)
);


CREATE TABLE IF NOT EXISTS food_items(
	food_id INTEGER PRIMARY KEY AUTOINCREMENT,
	food_name TEXT,
	calories_per_serving INTEGER,
	protein_per_serving INTEGER,
	carbs_per_serving INTEGER,
	fats_per_serving INTEGER,
	food_eaten INTEGER,
	FOREIGN KEY (food_eaten) REFERENCES foods_log(eaten_id)
);


CREATE TABLE IF NOT EXISTS training_program(
	program_ID INTEGER PRIMARY KEY AUTOINCREMENT,
	name_program TEXT,
	program_description TEXT,
	goal_ID_Fk INTEGER,
	users_ID_FK INTEGER,
	FOREIGN KEY (goal_ID_Fk) REFERENCES goal(goal_ID),
	FOREIGN KEY (users_ID_FK) REFERENCES users(users_ID)
);

CREATE TABLE IF NOT EXISTS cardio_session(
	ID_session INTEGER PRIMARY KEY AUTOINCREMENT,
	distance_target REAL,
	duration_target REAL,
	speed_target REAL,
	program_ID_FK INTEGER,
	FOREIGN KEY (program_ID_FK) REFERENCES training_program(program_ID)
);

CREATE TABLE IF NOT EXISTS cardio_session_log(
	cardio_log_ID INTEGER PRIMARY KEY AUTOINCREMENT,
	duration_taken REAL,
	distance_done REAL,
	date_taken DATE,
	ID_session_FK INTEGER,
	FOREIGN KEY (ID_session_FK) REFERENCES cardio_session(ID_session)
);


CREATE TABLE IF NOT EXISTS workout_plan(
	workout_plan_ID INTEGER PRIMARY KEY AUTOINCREMENT,
	set_target INTEGER,
	rep_target INTEGER,
	weight_target INTEGER,
	exercises_ID INTEGER,
	FOREIGN KEY (exercises_ID) REFERENCES exercises(exercise_ID)
);

CREATE TABLE IF NOT EXISTS workout_log(
	log_ID INTEGER PRIMARY KEY AUTOINCREMENT,
	sets_done INTEGER,
	reps_done INTEGER,
	weight_done INTEGER,
	exercise_ID_FK INTEGER,
	FOREIGN KEY (exercise_ID_FK) REFERENCES exercises(exercise_ID)
);

CREATE TABLE IF NOT EXISTS workout_plan_exercises(
	workout_plan_exercises INTEGER PRIMARY KEY AUTOINCREMENT,
	exercise_order INTEGER,
	set_target INTEGER,
	rep_target INTEGER,
	weight_target INTEGER,
	FK_exercise_ID INTEGER,
	FK_workout_ID INTEGER,
	FOREIGN KEY (FK_exercise_ID) REFERENCES exercises(exercise_ID),
	FOREIGN KEY (FK_workout_ID) REFERENCES workout_plan(workout_ID)
);

CREATE TABLE IF NOT EXISTS workouts_log(
	workout_log_ID INTEGER PRIMARY KEY AUTOINCREMENT,
	date_taken DATE,
	status TEXT,
	FK_workouts_ID INTEGER,
	FK_users_ID INTEGER,
	FOREIGN KEY (FK_workouts_ID) REFERENCES workout_plan(workout_ID),
	FOREIGN KEY (FK_users_ID) REFERENCES users(users_ID)
);


ALTER TABLE exercises ADD COLUMN equipment TEXT;