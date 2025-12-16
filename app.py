from flask import Flask,render_template,request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import os

app=Flask(__name__)


app.config['SECRET_KEY'] = 'xyz'  # Replace with a strong key  for hashing the password
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False


# DB and Login manager
db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# User model
# defining the table structure
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(150), nullable=False)

# Load user
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Step 1 : Load all the saved model
import pickle
with open("models/flight_dt_model.pkl","rb")as f:
    dt_model=pickle.load(f)
with open("models/lb_flight.pkl","rb")as f:
    lb_flight=pickle.load(f)    



# Step 2 : Defining the function
def predict_flight(airline='Vistara',flight='UK-832',source_city='Chennai',departure_time='Early_Morning',stops='one',arrival_time='Night',destination_city='Hyderabad',travel_class='Business',duration=13.83,days_left=49):
    
    lst=[]
    
    #airline
    if airline=='SpiceJet':
        lst=lst+[0]
    elif airline=='AirAsia':
        lst=lst+[1]
    elif airline=='Vistara':
        lst=lst+[2]
    elif airline=='GO_FIRST':
        lst=lst+[3]
    elif airline=='Indigo':
        lst=lst+[4]
    elif airline=='Air_India':
        lst=lst+[5]


    # flight
    flight=lb_flight.transform([flight])
    lst=lst+list(flight)

    # source_city
    if source_city=='Delhi':
        lst=lst+[0]
    elif source_city=='Mumbai':
        lst=lst+[1]
    elif source_city=='Bangalore':
        lst=lst+[2]
    elif source_city=='Kolkata':
        lst=lst+[3]
    elif source_city=='Hyderabad':
        lst=lst+[4]
    elif source_city=='Chennai':
        lst=lst+[5]

    # departure time
    if departure_time=='Evening':
        lst=lst+[0]
    elif departure_time=='Early_Morning':
        lst=lst+[1]
    elif departure_time=='Morning':
        lst=lst+[2]
    elif departure_time=='Afternoon':
        lst=lst+[3]
    elif departure_time=='Night':
        lst=lst+[4]
    elif departure_time=='Late_Night':
        lst=lst+[5]

     # stops
    if stops=='zero':
        lst=lst+[0]
    elif stops=='one':
        lst=lst+[1]
    elif stops=='two_or_more':
        lst=lst+[2]

    # arrival time
    if arrival_time=='Evening':
        lst=lst+[0]
    elif arrival_time=='Early_Morning':
        lst=lst+[1]
    elif arrival_time=='Morning':
        lst=lst+[2]
    elif arrival_time=='Afternoon':
        lst=lst+[3]
    elif arrival_time=='Night':
        lst=lst+[4]
    elif arrival_time=='Late_Night':
        lst=lst+[5]

    # destination city
    if destination_city=='Delhi':
        lst=lst+[0]
    elif destination_city=='Mumbai':
        lst=lst+[1]
    elif destination_city=='Bangalore':
        lst=lst+[2]
    elif destination_city=='Kolkata':
        lst=lst+[3]
    elif destination_city=='Hyderabad':
        lst=lst+[4]
    elif destination_city=='Chennai':
        lst=lst+[5]

    # class
    if travel_class=='Economy':
        lst=lst+[0]
    elif travel_class=='Business':
        lst=lst+[1]

    #duration
    lst=lst+[duration]

    #days left
    lst=lst+[days_left]
    


    #Print List
    print(lst)

    
    result=dt_model.predict([lst])
    return result[0]


@app.route('/predict',methods=['GET','POST']) #end point
@login_required     
def predict():
    if request.method=='POST':
      
        airline=request.form.get('airline')
        flight=request.form.get('flight')
        source_city=request.form.get('source_city')
        destination_city=request.form.get('destination_city')
        departure_time=request.form.get('departure_time')
        arrival_time=request.form.get('arrival_time')
        stops=request.form.get('stops')
        travel_class=request.form.get('travel_class')
        duration=float(request.form.get('duration'))
        days_left=request.form.get('days_left')



        # Cross checking whether it is fetching the data or not
        print(airline,flight,source_city,departure_time,stops,arrival_time,destination_city,travel_class,duration,days_left)

        result=predict_flight(airline,flight,source_city,departure_time,stops,arrival_time,destination_city,travel_class,duration,days_left)
        print(result)
        return render_template('predict.html',prediction=result)

    return render_template('predict.html')
   

#Creating the route
@app.route("/")
@login_required
def index():
    return render_template("index.html");


# Register
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        # Check if user exists
        user = User.query.filter_by(email=email).first()
        if user:
            flash('Email already registered.', 'warning')
            return redirect(url_for('register'))

        # Create new user
        new_user = User(email=email, password=generate_password_hash(password, method='pbkdf2:sha256'))

        db.session.add(new_user)
        db.session.commit()

        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')


# Login
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            flash('Logged in successfully!', 'success')
            return redirect(url_for('index'))
        else:
            flash('Invalid email or password', 'danger')

    return render_template('login.html')


# Logout
@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out successfully.', 'info')
    return redirect(url_for('login'))


# Create DB on first run
if __name__ == '__main__':
    with app.app_context():
        if not os.path.exists('users.db'):
            db.create_all()
    app.run(debug=True,port=5000)