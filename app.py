from flask import Flask, render_template, request, redirect, session
from scraper import scrape_url
import os

app = Flask(__name__)
app.secret_key = os.urandom(24)  # Secret key for sessions

# Simple in-memory user store (for demo purposes only)
users = {}

@app.route('/')
def index():
    # Get the user from session (if logged in)
    user = session.get('user')
    return render_template('index.html', user=user)

@app.route('/search')
def search_page():
    return render_template('search.html')

@app.route('/scrape', methods=['POST'])
def scrape():
    url = request.form.get('url')
    results = scrape_url(url)
    return render_template('search.html', results=results)

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        if email in users:
            return render_template('signup.html', message="User already exists.")
        users[email] = password
        return render_template('signup.html', message="Account created successfully!")

    return render_template('signup.html')

@app.route('/signin', methods=['GET', 'POST'])
def signin():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        if email in users and users[email] == password:
            session['user'] = email  # Store user in session
            return redirect('/')
        return render_template('signin.html', message="Invalid email or password.")

    return render_template('signin.html')

@app.route('/logout')
def logout():
    session.pop('user', None)  # Remove user from session
    return redirect('/')

if __name__ == '__main__':
    app.run(debug=True)
