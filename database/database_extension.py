from flask_bcrypt import Bcrypt
from flask_sqlalchemy import SQLAlchemy

# Database objects that are needed for other files.

db = SQLAlchemy()
bcrypt = Bcrypt()