from flask import Flask, render_template, request, redirect, url_for, jsonify, session
from supabase import create_client, Client
from gotrue.errors import AuthApiError
import httpx

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  # Needed for session management

SUPABASE_URL = "https://tfrqurduaxoxzavetdyj.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InRmcnF1cmR1YXhveHphdmV0ZHlqIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTA3NDY4MzksImV4cCI6MjA2NjMyMjgzOX0.vDesgZJgWmZbDvpX8eyVdmx1mRxYdkDCef3oPNEPRTA"
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

@app.route('/')
def index():
    try:
        users = supabase.table('profiles').select('*').execute().data
        return render_template('index.html', users=users)
    except httpx.ConnectError:
        return render_template('index.html', users=[], error="Unable to connect to database. Please check your internet connection.")

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'GET':
        return render_template('registrations1.html')
    # POST request handling
    try:
        data = request.get_json()
        # Register user with Supabase Auth
        auth_response = supabase.auth.sign_up({
            "email": data['email'],
            "password": data['password']
        })
        if hasattr(auth_response, 'error') and auth_response.error:
            return jsonify(success=False, message=str(auth_response.error))
        user = getattr(auth_response, 'user', None)
        if not user or not hasattr(user, 'id'):
            return jsonify(success=False, message="User creation failed.")
        user_id = user.id
        # Insert into profiles table
        supabase.table('profiles').insert({
            "id": user_id,
            "username": data['username'],
            "email": data['email'],
            "dob": data['dob'],
            "gender": data['gender']
        }).execute()
        return jsonify(success=True)
    except httpx.ConnectError:
        return jsonify(success=False, message="Unable to connect to database. Please check your internet connection.")
    except AuthApiError as e:
        return jsonify(success=False, message=str(e))
    except Exception as e:
        return jsonify(success=False, message=f"Registration failed: {str(e)}")

@app.route('/homepage')
def homepage():
    if 'user_id' not in session:
        return redirect(url_for('login_page'))
    # Fetch user info from Supabase
    try:
        user_id = session['user_id']
        user_profile = supabase.table('profiles').select('id, email, username').eq('id', user_id).single().execute().data
        return render_template('homepage.html', user=user_profile)
    except httpx.ConnectError:
        return render_template('homepage.html', user=None, error="Unable to connect to database. Please check your internet connection.")

@app.route('/login', methods=['GET'])
def login_page():
    return render_template('login1.html')

@app.route('/test')
def test():
    return render_template('test.html')

@app.route('/test1')
def test1():
    return render_template('test1.html')

@app.route('/timer')
def timer():
    return render_template('timer.html')

@app.route('/login', methods=['POST'])
def login_post():
    try:
        data = request.get_json()
        auth_response = supabase.auth.sign_in_with_password({
            "email": data['email'],
            "password": data['password']
        })
        if hasattr(auth_response, 'error') and auth_response.error:
            return jsonify(success=False, message=str(auth_response.error))
        user = getattr(auth_response, 'user', None)
        if not user or not hasattr(user, 'id'):
            return jsonify(success=False, message="Login failed.")
        # Set session variable
        session['user_id'] = user.id
        return jsonify(success=True)
    except httpx.ConnectError:
        return jsonify(success=False, message="Unable to connect to database. Please check your internet connection.")
    except AuthApiError as e:
        return jsonify(success=False, message=str(e))
    except Exception as e:
        return jsonify(success=False, message=f"Login failed: {str(e)}")

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login_page'))

if __name__ == '__main__':
    app.run(debug=True)
