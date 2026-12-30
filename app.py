
from flask import Flask
from models import db
from routes import main
from cart import cart
app = Flask(__name__)
app.config['SECRET_KEY'] = 'dev-only-change-later'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

with app.app_context():
    db.create_all()

app.register_blueprint(main)
app.register_blueprint(cart)
if __name__ == '__main__':
    app.run(debug=True)
