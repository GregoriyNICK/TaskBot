import sqlite3
import time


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


def create_tasks_table():
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            chat_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'new',
            created_at REAL NOT NULL,
            deadline REAL
        )
    """)

    conn.commit()
    conn.close()


def insert_task(user_id, chat_id, title, description):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO tasks(
            user_id, chat_id, title, description, created_at
        )
        VALUES (?, ?, ?, ?, ?)
        """,
        (user_id, chat_id, title, description, time.time())
    )

    task_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return task_id


def get_new_tasks(user_id):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id, title FROM tasks WHERE user_id = ? AND status = 'new'",
        (user_id,)
    )

    tasks = cursor.fetchall()

    conn.close()

    return tasks


def get_task(task_id, user_id):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT id, title, description, status, deadline
        FROM tasks
        WHERE id = ? AND user_id = ?
        """,
        (task_id, user_id)
    )

    task = cursor.fetchone()

    conn.close()

    return task


def start_task(task_id, user_id, deadline):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute(
        """
        UPDATE tasks
        SET status = 'in_progress', deadline = ?
        WHERE id = ? AND user_id = ? AND status = 'new'
        """,
        (deadline, task_id, user_id)
    )

    conn.commit()

    result = cursor.rowcount > 0

    conn.close()

    return result


def get_active_tasks():
    conn = connect()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT id, chat_id, deadline
        FROM tasks
        WHERE status = 'in_progress'
        """
    )

    tasks = cursor.fetchall()

    conn.close()

    return tasks


def set_task_awaiting_result(task_id):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute(
        """
        UPDATE tasks
        SET status = 'awaiting_result'
        WHERE id = ? AND status = 'in_progress'
        """,
        (task_id,)
    )

    conn.commit()

    result = cursor.rowcount > 0

    conn.close()

    return result


def finish_task(task_id, user_id, completed):
    conn = connect()
    cursor = conn.cursor()

    if completed:
        status = "completed"
    else:
        status = "overdue"

    cursor.execute(
        """
        UPDATE tasks
        SET status = ?
        WHERE id = ? AND user_id = ? AND status = 'awaiting_result'
        """,
        (status, task_id, user_id)
    )

    conn.commit()

    result = cursor.rowcount > 0

    conn.close()

    return result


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


def get_user_tasks(user_id):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT id, title, description, status, deadline
        FROM tasks
        WHERE user_id = ?
        ORDER BY id ASC
        """,
        (user_id,)
    )

    tasks = cursor.fetchall()

    conn.close()

    return tasks

def delete_task(task_id, user_id):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM tasks WHERE id = ? AND user_id = ?",
        (task_id, user_id)
    )

    conn.commit()

    result = cursor.rowcount > 0

    conn.close()

    return result

def delete_all_tasks(user_id):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM tasks WHERE user_id = ?",
        (user_id,)
    )

    conn.commit()

    result = cursor.rowcount

    conn.close()

    return result

def update_task_status(task_id, user_id, status):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute(
        """
        UPDATE tasks
        SET status = ?
        WHERE id = ? AND user_id = ?
        """,
        (status, task_id, user_id)
    )

    conn.commit()

    result = cursor.rowcount > 0

    conn.close()

    return result


def get_overdue_tasks(user_id):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT id, title, description, created_at, deadline
        FROM tasks
        WHERE user_id = ? AND status = 'overdue'
        ORDER BY id ASC
        """,
        (user_id,)
    )

    tasks = cursor.fetchall()

    conn.close()

    return tasks


def get_all_tasks():
    conn = connect()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT id, user_id, title, description, status, deadline
        FROM tasks
        ORDER BY id ASC
        """
    )

    tasks = cursor.fetchall()

    conn.close()

    return tasks


def delete_task_by_id(task_id):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM tasks WHERE id = ?",
        (task_id,)
    )

    conn.commit()

    result = cursor.rowcount > 0

    conn.close()

    return result
