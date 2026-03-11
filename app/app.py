import os
import time

import psycopg2

from flask import Flask, request, render_template, session

app = Flask(__name__)
app.config["SECRET_KEY"] = "I_am_fucked"
cur = psycopg2.connect(
    host='postgres',
    database='db_test',
    user='postgres',
    password='1234',
    port=5432
)


def CREATE_TABLE(cur):
    create_table_query = ('CREATE TABLE IF NOT EXISTS t1('
                          'ID SERIAL PRIMARY KEY,'
                          'USERNAME VARCHAR(30),'
                          'PASSWORD VARCHAR(10))')
    with cur.cursor() as curs:
        curs.execute(create_table_query)
        cur.commit()


def INSERT_TABLE(cur, username, password):
    with cur.cursor() as curs:
        id = int(time.time())
        insert_query = """INSERT INTO t1(ID,USERNAME,PASSWORD)
                        VALUES (%s, %s, %s)"""
        curs.execute(insert_query, (id, username, password))
        cur.commit()
        return id


def SELECT_TABLE(cur, id):
    with cur.cursor() as curs:
        select_query = f"SELECT * from t1 where ID={id}"
        print(select_query)
        curs.execute(select_query)
        return curs.fetchall()


def DELETE_TABLE(cur, id):
    with cur.cursor() as curs:
        delete_query = f"delete from t1 where ID={id}"
        print(delete_query)
        curs.execute(delete_query)
        cur.commit()


@app.route(rule='/', methods=['POST', 'GET'])
def index():
    if "session" in session:
        print("Logged in")
    else:
        print("Logged out", os.getcwd())
        return render_template("login.html")


@app.route('/login', methods=['POST'])
def login():
    username = request.form['username']
    password = request.form['password']
    CREATE_TABLE(cur)
    id = INSERT_TABLE(cur, username, password)
    (u, p) = SELECT_TABLE(cur, id)[0][1:]
    session['username'] = u
    session['password'] = p
    DELETE_TABLE(cur, id)
    return render_template('home.html')


@app.route(rule='/logout', methods=['GET'])
def logout():
    session.clear()
    return render_template('login.html')


if __name__ == '__main__':
    print("START")
    app.run(host='0.0.0.0', port=8000, debug=True)
    print("END")
