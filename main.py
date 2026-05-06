from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
import jwt
import datetime

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///jwt.db'
app.config['SECRET_KEY'] = 'secret123'

db = SQLAlchemy(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100))
    password = db.Column(db.String(100))

@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()

    user = User.query.filter_by(
        username=data['username'],
        password=data['password']
    ).first()

    if user:
        token = jwt.encode({
            'user_id': user.id,
            'exp': datetime.datetime.utcnow() + datetime.timedelta(minutes=30)
        }, app.config['SECRET_KEY'], algorithm='HS256')

        return jsonify({"token": token})

    return jsonify({"error": "Invalid credentials"})

@app.route('/profile')
def profile():
    token = request.headers.get('Authorization')

    try:
        data = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
        user = User.query.get(data['user_id'])
        return jsonify({"username": user.username})
    except:
        return jsonify({"error": "Token invalid"})

with app.app_context():
    db.create_all()
