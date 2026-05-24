from flask import Flask, render_template, request, redirect, session
from flask_socketio import SocketIO, send, emit
import sqlite3

app = Flask(__name__)

app.secret_key = "chat_secret_key"

socketio = SocketIO(app)

online_users = set()

# DATABASE CONNECTION

def connect_db():

    conn = sqlite3.connect("database/chat.db")

    return conn

# CREATE TABLE

conn = connect_db()

cursor = conn.cursor()

cursor.execute("""

CREATE TABLE IF NOT EXISTS users(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    username TEXT UNIQUE,

    password TEXT
)

""")

conn.commit()

conn.close()

# HOME PAGE

@app.route('/')
def home():

    return render_template("index.html")

# REGISTER PAGE

@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        username = request.form['username']

        password = request.form['password']

        conn = connect_db()

        cursor = conn.cursor()

        try:

            cursor.execute(
                "INSERT INTO users(username, password) VALUES (?, ?)",
                (username, password)
            )

            conn.commit()

        except:

            return "Username already exists"

        finally:

            conn.close()

        return redirect('/login')

    return render_template("register.html")

# LOGIN PAGE

@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        username = request.form['username']

        password = request.form['password']

        conn = connect_db()

        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (username, password)
        )

        user = cursor.fetchone()

        conn.close()

        if user:

            session['username'] = username

            return redirect('/chat')

        else:

            return "Invalid Username or Password"

    return render_template("login.html")

# CHAT PAGE

@app.route('/chat')
def chat():

    if 'username' not in session:

        return redirect('/login')

    return render_template(
        "chat.html",
        username=session['username']
    )

# LOGOUT

@app.route('/logout')
def logout():

    session.pop('username', None)

    return redirect('/')

# REAL TIME MESSAGE

@socketio.on('message')
def handle_message(msg):

    username = session.get('username')

    send(f"{username}: {msg}", broadcast=True)

# TYPING INDICATOR

@socketio.on('typing')
def typing(data):

    username = session.get('username')

    emit(
        'typing',
        f"{username} is typing...",
        broadcast=True
    )

# ONLINE USERS

@socketio.on('connect')
def connect():

    username = session.get('username')

    if username:

        online_users.add(username)

        emit(
            'online_users',
            list(online_users),
            broadcast=True
        )

@socketio.on('disconnect')
def disconnect():

    username = session.get('username')

    if username in online_users:

        online_users.remove(username)

        emit(
            'online_users',
            list(online_users),
            broadcast=True
        )

if __name__ == "__main__":

    socketio.run(app, debug=True)