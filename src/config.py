SERVER_NAME = r"RITA\SQLEXPRESS"
DATABASE_NAME = "PharmaIQ"

CONNECTION_STRING = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    f"SERVER={SERVER_NAME};"
    f"DATABASE={DATABASE_NAME};"
    "Trusted_Connection=yes;"
)