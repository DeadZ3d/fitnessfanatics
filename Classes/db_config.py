

class Config:

    SECRET_KEY = 'software-capstone'

    SQLALCHEMY_DATABASE_URI = (
        "mssql+pyodbc://Eltoni/fitnessfanatics"
        "?driver=ODBC+Driver+17+for+SQL+Server"
        "&trusted_connection=yes"
        "&TrustServerCertificate=yes"
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = True