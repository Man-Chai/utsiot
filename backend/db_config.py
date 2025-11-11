import mysql.connector

def get_db_connection():
    return mysql.connector.connect(
        host="localhost",      # sesuaikan
        user="root",           # username MySQL
        password="",           # isi password MySQL kamu
        database="iot_hidroponik"      # nama database kamu
    )
