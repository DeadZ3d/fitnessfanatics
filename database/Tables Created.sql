create database fitnessfanatics;

create table exercises(
	exercise_ID int primary key,
	exercise_name varchar(25) not null,
	muscle_group varchar(25) not null,
	exercise_description varchar(100) not null,
	video_url varchar(2048),
);


create table users(
	users_ID int primary key,
	first_name varchar(15),
	last_name varchar(20),
	gender varchar(6),
	age int,
	weight float,
	height float,
	account_created date
);


create table user_authentication(
	authentication_ID int primary key,
	user_email nvarchar(30),
	hashed_password varchar(50),
	users_ID int,
	constraint id_user foreign key (users_ID)
		references users(users_ID)
)


create table goal(
	goal_ID int primary key,
	goal_type char(25),
	target_value int,
	start_value int,
	start_date date,
	deadline date,
	status char(10),
	users_ID int,
	constraint id_users foreign key (users_ID)
		references users(users_ID)

);


create table meal_plan(
	meal_plan_ID int primary key,
	meal_plan_name char(15),
	goal_ID int,
	constraint id_goal foreign key (goal_ID)
		references goal(goal_ID)
);


create table meal_log(
	meal_log_ID int primary key,
	meal_type char(10),
	date_taken date,
	users_ID int,
	constraint userID foreign key (users_ID)
		references users(users_ID)
);

create table foods_log(
	eaten_id int primary key,
	quantity int,
	meal_log_ID int,
	constraint log_meal foreign key (meal_log_ID)
		references meal_log(meal_log_ID)
);


create table food_items(
	food_id int primary key,
	food_name char(10),
	calories_per_serving int,
	protein_per_serving int,
	carbs_per_serving int,
	fats_per_serving int,
	eaten_id int,
	constraint food_eaten foreign key (eaten_id)
		references foods_log(eaten_id)
);


create table training_program(
	program_ID int primary key,
	name_program char(10),
	program_description char(50),
	goal_ID int,
	constraint goal_ID_FK foreign key (goal_ID)
		references goal(goal_ID),
	users_ID int,
	constraint users_ID_FK foreign key (users_ID)
		references users(users_ID)
);

create table cardio_session(
	ID_session int primary key,
	distance_target float,
	duration_target float,
	speed_target float,
	program_ID int,
	constraint program_ID_FK foreign key (program_ID)
		references training_program(program_ID)
);

create table cardio_session_log(
	cardio_log_ID int primary key,
	duration_taken float,
	distance_done float,
	date_taken date,
	ID_session int,
	constraint ID_session_FK foreign key (ID_session)
		references cardio_session(ID_session)
);


create table workout_plan(
	workout_plan_ID int primary key,
	set_target int,
	rep_target int,
	weight_target int,
	exercise_ID int,
	constraint exercises_ID foreign key (exercise_ID)
		references exercises(exercise_ID)
);

create table workout_log(
	log_ID int primary key,
	sets_done int,
	reps_done int,
	weight_done int,
	exercise_ID int,
	constraint exercise_ID_FK foreign key (exercise_ID)
		references exercises(exercise_ID)
);



create table workout_plan_exercises(
	workout_plan_exercises int primary key,
	exercise_order int,
	set_target int,
	rep_target int,
	weight_target int,
	exercise_ID int,
	constraint FK_exercise_ID foreign key (exercise_ID)
		references exercises(exercise_ID),
	workout_ID int
	constraint FK_workout_ID foreign key (workout_ID)
		references workout_plan(workout_ID)
);

create table workouts_log(
	workout_log_ID int primary key,
	date_taken date,
	status char(10),
	workout_ID int,
	constraint FK_workouts_ID foreign key (workout_ID)
		references workout_plan(workout_ID),
	users_ID int
	constraint FK_users_ID foreign key (users_ID)
		references users(users_ID)

);


