import os
from flask import Flask, render_template, request, redirect, url_for, session, flash
import mysql.connector
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'ma_cle_secrete_2026'

# --- CONFIGURATION DES UPLOADS ---
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'csv', 'xlsx', 'json'}

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Configuration BDD
db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'mon_application'
}

def get_db_connection():
    return mysql.connector.connect(**db_config)

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# --- ROUTE : INSCRIPTION ---
@app.route('/')
def home():
    return render_template('register.html')

@app.route('/submit-register', methods=['POST'])
def do_register():
    username = request.form.get('username')
    email = request.form.get('email')
    password = request.form.get('password')
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        sql = "INSERT INTO users (username, email, password) VALUES (%s, %s, %s)"
        cursor.execute(sql, (username, email, password))
        conn.commit()
        cursor.close()
        conn.close()
        return "Inscription réussie ! <a href='/login'>Se connecter ici</a>"
    except Exception as e:
        return f"Erreur : {e}"

# --- ROUTE : CONNEXION ---
@app.route('/login')
def login_page():
    return render_template('login.html')

@app.route('/submit-login', methods=['POST'])
def do_login():
    email = request.form.get('email')
    password = request.form.get('password')
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE email = %s AND password = %s", (email, password))
        user = cursor.fetchone()
        cursor.close()
        conn.close()

        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            return redirect(url_for('dashboard'))
        else:
            return "Identifiants incorrects. <a href='/login'>Réessayer</a>"
    except Exception as e:
        return f"Erreur : {e}"

# --- NOUVELLE ROUTE : MOT DE PASSE OUBLIÉ (Affichage) ---
@app.route('/forgot-password')
def forgot_password():
    return render_template('forgot_password.html')

# --- NOUVELLE ROUTE : RESET PASSWORD (Logique) ---
@app.route('/reset-password-request', methods=['POST'])
def reset_password_request():
    email = request.form.get('email')
    new_password = request.form.get('new_password')
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        # Vérifier si l'utilisateur existe
        cursor.execute("SELECT id FROM users WHERE email = %s", (email,))
        user = cursor.fetchone()
        
        if user:
            # Mise à jour du mot de passe
            sql = "UPDATE users SET password = %s WHERE email = %s"
            cursor.execute(sql, (new_password, email))
            conn.commit()
            cursor.close()
            conn.close()
            return "Mot de passe mis à jour avec succès ! <a href='/login'>Se connecter</a>"
        else:
            cursor.close()
            conn.close()
            return "Email introuvable. <a href='/forgot-password'>Réessayer</a>"
    except Exception as e:
        return f"Erreur : {e}"

# --- ROUTE : DASHBOARD ---
@app.route('/dashboard')
def dashboard():
    if 'username' in session:
        return render_template('dashboard.html', name=session['username'])
    return redirect(url_for('login_page'))

# --- ROUTE : DÉCONNEXION ---
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login_page'))

if __name__ == '__main__':
    app.run(debug=True)