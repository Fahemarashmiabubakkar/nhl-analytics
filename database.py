import pymysql


def get_connection():

    conn = pymysql.connect(
        host="localhost",
        user="root",
        password="root",
        database="nhl_analytics",
        cursorclass=pymysql.cursors.DictCursor
    )

    return conn
