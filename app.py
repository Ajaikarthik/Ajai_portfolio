from flask import Flask, request, redirect
import mysql.connector
import datetime

# Initialize Flask app to serve static files from the current directory
app = Flask(__name__, static_url_path='', static_folder='.')

# Database configuration
DB_HOST = 'localhost'
DB_USER = 'root'
DB_PASSWORD = '2004'
DB_NAME = 'portfolio_db'

def init_db():
    """Create the MySQL database and table if they don't exist."""
    print("Connecting to MySQL Database...")
    try:
        # Connect to MySQL server
        conn = mysql.connector.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD
        )
        c = conn.cursor()
        
        # Create database
        c.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}")
        c.execute(f"USE {DB_NAME}")
        
        # Create table
        c.execute('''CREATE TABLE IF NOT EXISTS messages (
                      id INT AUTO_INCREMENT PRIMARY KEY,
                      name VARCHAR(255),
                      email VARCHAR(255),
                      message TEXT,
                      date DATETIME)''')
        
        conn.commit()
        c.close()
        conn.close()
        print("MySQL Database initialized successfully.")
    except Exception as e:
        print("Error initializing database! Please ensure XAMPP/MySQL server is running.", e)

@app.route('/')
def home():
    """Serve the main index.html file."""
    return app.send_static_file('index.html')

@app.route('/send_message', methods=['POST'])
def send_message():
    """Handle the contact form submission."""
    name = request.form.get('name')
    email = request.form.get('email')
    message = request.form.get('message')
    date = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    try:
        # Save to MySQL Database
        conn = mysql.connector.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME
        )
        c = conn.cursor()
        
        sql = "INSERT INTO messages (name, email, message, date) VALUES (%s, %s, %s, %s)"
        val = (name, email, message, date)
        c.execute(sql, val)
        
        conn.commit()
        c.close()
        conn.close()
        
        # Print to Server Console
        print("\n" + "="*50)
        print(f"NEW MESSAGE SAVED TO MYSQL!")
        print(f"Date: {date}")
        print(f"From: {name} <{email}>")
        print(f"Message:\n{message}")
        print("="*50 + "\n")
        
        # 3. Send Email Alert
        print("Attempting to send email alert to ajairagupathi2004@gmail.com...")
        import smtplib
        from email.mime.text import MIMEText
        
        # NOTE: You MUST change this password to a generated "App Password" from your Google Account
        # Normal Gmail passwords will NOT work for security reasons.
        sender_email = "ajairagupathi2004@gmail.com"
        app_password = "YOUR_16_DIGIT_APP_PASSWORD" 
        to_email = "ajairagupathi2004@gmail.com"
        
        msg = MIMEText(f"Name: {name}\nEmail: {email}\n\nMessage:\n{message}")
        msg['Subject'] = f"New Portfolio Message from {name}"
        msg['From'] = sender_email
        msg['To'] = to_email
        
        try:
            # Login and send
            server = smtplib.SMTP_SSL("smtp.gmail.com", 465)
            server.login(sender_email, app_password)
            server.sendmail(sender_email, to_email, msg.as_string())
            server.quit()
            print("Email alert successfully sent!")
        except Exception as e:
            print("Warning: Could not send email alert. Please check your App Password settings. Error:", e)
        
    except Exception as e:
        print("Error saving to database:", e)
    
    # Redirect back to the contact section
    return redirect('/#contact')

if __name__ == '__main__':
    # Ensure database is ready before starting
    init_db()
    print("Starting server... Access your website at http://localhost:5000")
    # Run the server on port 5000
    app.run(debug=True, port=5000)
