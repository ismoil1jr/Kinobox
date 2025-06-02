from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import sqlite3
import os

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'

# Database initialization
def init_db():
    conn = sqlite3.connect('cinema.db')
    cursor = conn.cursor()
    
    # Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            full_name TEXT,
            phone TEXT,
            avatar TEXT DEFAULT 'default-avatar.jpg',
            subscription_type TEXT DEFAULT 'none',
            subscription_expires DATE,
            is_admin BOOLEAN DEFAULT FALSE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Movies table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS movies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            genre TEXT,
            year INTEGER,
            rating REAL,
            duration INTEGER,
            poster_url TEXT,
            trailer_url TEXT,
            movie_url TEXT,
            is_series BOOLEAN DEFAULT FALSE,
            featured BOOLEAN DEFAULT FALSE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Watchlist table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS watchlist (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            movie_id INTEGER,
            added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id),
            FOREIGN KEY (movie_id) REFERENCES movies (id)
        )
    ''')
    
    # Messages table for admin contact
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            subject TEXT,
            message TEXT,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    # Insert sample admin user
    admin_password = generate_password_hash('admin123')
    cursor.execute('''
        INSERT OR IGNORE INTO users (username, email, password_hash, full_name, is_admin)
        VALUES (?, ?, ?, ?, ?)
    ''', ('admin', 'admin@cinema.com', admin_password, 'Administrator', True))
    
    # Insert sample movies
    sample_movies = [
        ('The Dark Knight', 'A superhero thriller about Batman facing the Joker', 'Action', 2008, 9.0, 152, 'dark-knight.jpg', 'trailer1.mp4', 'movie1.mp4', False, True),
        ('Breaking Bad', 'A high school chemistry teacher turned meth producer', 'Drama', 2008, 9.5, 47, 'breaking-bad.jpg', 'trailer2.mp4', 'series1.mp4', True, True),
        ('Inception', 'A thief who steals corporate secrets through dream-sharing', 'Sci-Fi', 2010, 8.8, 148, 'inception.jpg', 'trailer3.mp4', 'movie2.mp4', False, True),
        ('Stranger Things', 'Supernatural events in a small town', 'Horror', 2016, 8.7, 51, 'stranger-things.jpg', 'trailer4.mp4', 'series2.mp4', True, True),
        ('Avengers: Endgame', 'The final battle against Thanos', 'Action', 2019, 8.4, 181, 'endgame.jpg', 'trailer5.mp4', 'movie3.mp4', False, False),
        ('The Witcher', 'A monster hunter in a fantasy world', 'Fantasy', 2019, 8.2, 60, 'witcher.jpg', 'trailer6.mp4', 'series3.mp4', True, False)
    ]
    
    for movie in sample_movies:
        cursor.execute('''
            INSERT OR IGNORE INTO movies (title, description, genre, year, rating, duration, poster_url, trailer_url, movie_url, is_series, featured)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', movie)
    
    conn.commit()
    conn.close()

# Initialize database on startup
init_db()

@app.route('/')
def home():
    conn = sqlite3.connect('cinema.db')
    cursor = conn.cursor()
    
    # Get featured movies
    cursor.execute('SELECT * FROM movies WHERE featured = 1 ORDER BY rating DESC LIMIT 6')
    featured_movies = cursor.fetchall()
    
    # Get all movies
    cursor.execute('SELECT * FROM movies ORDER BY rating DESC')
    all_movies = cursor.fetchall()
    
    conn.close()
    
    return render_template('index.html', featured_movies=featured_movies, all_movies=all_movies)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = sqlite3.connect('cinema.db')
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
        user = cursor.fetchone()
        conn.close()
        
        if user and check_password_hash(user[3], password):
            session['user_id'] = user[0]
            session['username'] = user[1]
            session['is_admin'] = user[9]
            flash('Login successful!', 'success')
            
            if user[9]:  # is_admin
                return redirect(url_for('admin_dashboard'))
            return redirect(url_for('home'))
        else:
            flash('Invalid username or password!', 'error')
    
    return render_template('auth/login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        full_name = request.form['full_name']
        phone = request.form['phone']
        
        password_hash = generate_password_hash(password)
        
        conn = sqlite3.connect('cinema.db')
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO users (username, email, password_hash, full_name, phone)
                VALUES (?, ?, ?, ?, ?)
            ''', (username, email, password_hash, full_name, phone))
            conn.commit()
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Username or email already exists!', 'error')
        finally:
            conn.close()
    
    return render_template('auth/register.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('home'))

@app.route('/profile')
def profile():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = sqlite3.connect('cinema.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM users WHERE id = ?', (session['user_id'],))
    user = cursor.fetchone()
    conn.close()
    
    return render_template('user/profile.html', user=user)

@app.route('/edit_profile', methods=['GET', 'POST'])
def edit_profile():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        full_name = request.form['full_name']
        phone = request.form['phone']
        
        conn = sqlite3.connect('cinema.db')
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE users SET full_name = ?, phone = ? WHERE id = ?
        ''', (full_name, phone, session['user_id']))
        conn.commit()
        conn.close()
        
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('profile'))
    
    conn = sqlite3.connect('cinema.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM users WHERE id = ?', (session['user_id'],))
    user = cursor.fetchone()
    conn.close()
    
    return render_template('user/edit_profile.html', user=user)

@app.route('/subscription')
def subscription():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = sqlite3.connect('cinema.db')
    cursor = conn.cursor()
    cursor.execute('SELECT subscription_type, subscription_expires FROM users WHERE id = ?', (session['user_id'],))
    user_sub = cursor.fetchone()
    conn.close()
    
    return render_template('user/subscription.html', user_sub=user_sub)

@app.route('/contact_admin', methods=['GET', 'POST'])
def contact_admin():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        subject = request.form['subject']
        message = request.form['message']
        
        conn = sqlite3.connect('cinema.db')
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO messages (user_id, subject, message)
            VALUES (?, ?, ?)
        ''', (session['user_id'], subject, message))
        conn.commit()
        conn.close()
        
        flash('Message sent to admin successfully!', 'success')
        return redirect(url_for('profile'))
    
    return render_template('user/contact_admin.html')

@app.route('/admin')
def admin_dashboard():
    if 'user_id' not in session or not session.get('is_admin'):
        return redirect(url_for('login'))
    
    conn = sqlite3.connect('cinema.db')
    cursor = conn.cursor()
    
    # Get all users
    cursor.execute('SELECT * FROM users WHERE is_admin = 0')
    users = cursor.fetchall()
    
    # Get pending messages
    cursor.execute('''
        SELECT m.*, u.username FROM messages m 
        JOIN users u ON m.user_id = u.id 
        WHERE m.status = "pending"
    ''')
    messages = cursor.fetchall()
    
    conn.close()
    
    return render_template('admin/dashboard.html', users=users, messages=messages)

@app.route('/admin/assign_subscription', methods=['POST'])
def assign_subscription():
    if 'user_id' not in session or not session.get('is_admin'):
        return redirect(url_for('login'))
    
    user_id = request.form['user_id']
    subscription_type = request.form['subscription_type']
    
    # Calculate expiry date (1 month from now)
    expiry_date = datetime.now() + timedelta(days=30)
    
    conn = sqlite3.connect('cinema.db')
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE users SET subscription_type = ?, subscription_expires = ?
        WHERE id = ?
    ''', (subscription_type, expiry_date.strftime('%Y-%m-%d'), user_id))
    conn.commit()
    conn.close()
    
    flash('Subscription assigned successfully!', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/movie/<int:movie_id>')
def movie_detail(movie_id):
    conn = sqlite3.connect('cinema.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM movies WHERE id = ?', (movie_id,))
    movie = cursor.fetchone()
    conn.close()
    
    if not movie:
        flash('Movie not found!', 'error')
        return redirect(url_for('home'))
    
    return render_template('movies/detail.html', movie=movie)

@app.route('/watch/<int:movie_id>')
def watch_movie(movie_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    # Check if user has active subscription
    conn = sqlite3.connect('cinema.db')
    cursor = conn.cursor()
    cursor.execute('SELECT subscription_type, subscription_expires FROM users WHERE id = ?', (session['user_id'],))
    user_sub = cursor.fetchone()
    
    if not user_sub[0] or user_sub[0] == 'none':
        flash('You need an active subscription to watch movies!', 'error')
        return redirect(url_for('subscription'))
    
    # Check if subscription is expired
    if user_sub[1]:
        expiry_date = datetime.strptime(user_sub[1], '%Y-%m-%d')
        if expiry_date < datetime.now():
            flash('Your subscription has expired!', 'error')
            return redirect(url_for('subscription'))
    
    cursor.execute('SELECT * FROM movies WHERE id = ?', (movie_id,))
    movie = cursor.fetchone()
    conn.close()
    
    if not movie:
        flash('Movie not found!', 'error')
        return redirect(url_for('home'))
    
    return render_template('movies/watch.html', movie=movie)

if __name__ == '__main__':
    app.run(debug=True)
