import sqlite3


def connect():
    return sqlite3.connect("DataBase.db")


def create_admins_table():
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS admins(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            login TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


def check_admin(login, password):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id FROM admins WHERE login = ? AND password = ?",
        (login, password)
    )

    admin = cursor.fetchone()
    conn.close()

    return admin is not None


def insert_admin(login, password):
    conn = connect()
    cursor = conn.cursor()

    try:
        cursor.execute(
            "INSERT INTO admins(login, password) VALUES (?, ?)",
            (login, password)
        )

        conn.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        conn.close()

def delete_admin(login):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM admins WHERE login = ?",
        (login,)
    )

    conn.commit()

    result = cursor.rowcount > 0

    conn.close()

    return result

def get_admins():
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("SELECT login FROM admins")

    admins = cursor.fetchall()

    conn.close()

    return admins

def update_admin_password(login, new_password):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE admins SET password = ? WHERE login = ?",
        (new_password, login)
    )

    conn.commit()

    result = cursor.rowcount > 0

    conn.close()

    return result