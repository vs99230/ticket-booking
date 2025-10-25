from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'dev-secret-change-me'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///{}'.format(
    os.path.join(app.instance_path, 'bookings.db')
)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# ensure instance folder exists
os.makedirs(app.instance_path, exist_ok=True)

db = SQLAlchemy(app)


# ------------------------------
# DATABASE MODELS
# ------------------------------
class Event(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120), nullable=False)
    date = db.Column(db.String(50), nullable=False)
    venue = db.Column(db.String(120), nullable=False)
    price = db.Column(db.Float, nullable=False)
    seats = db.Column(db.Integer, nullable=False)


class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.Integer, db.ForeignKey('event.id'), nullable=False)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    seats_booked = db.Column(db.Integer, nullable=False)
    booked_at = db.Column(db.DateTime, default=datetime.utcnow)
    event = db.relationship('Event')


# ------------------------------
# CREATE DATABASE + SAMPLE DATA (Flask 3 compatible)
# ------------------------------
with app.app_context():
    db.create_all()
    if Event.query.count() == 0:
        sample = [
            Event(title='Indie Music Night', date='2025-11-20', venue='Blue Hall', price=499.0, seats=120),
            Event(title='Tech Talk: AI Today', date='2025-12-05', venue='Conference Center', price=299.0, seats=200),
            Event(title='Standup Comedy', date='2025-12-18', venue='Laugh Arena', price=399.0, seats=150),
        ]
        db.session.bulk_save_objects(sample)
        db.session.commit()


# ------------------------------
# ROUTES
# ------------------------------
@app.route('/')
def index():
    events = Event.query.all()
    return render_template('index.html', events=events)


@app.route('/event')
def events_list():
    events = Event.query.all()
    return render_template('event.html', events=events)


@app.route('/book/<int:event_id>', methods=['GET', 'POST'])
def book(event_id):
    event = Event.query.get_or_404(event_id)
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        seats = int(request.form.get('seats'))

        if seats <= 0:
            flash('Please select at least 1 seat')
            return redirect(url_for('book', event_id=event_id))
        if seats > event.seats:
            flash(f'Only {event.seats} seats remaining')
            return redirect(url_for('book', event_id=event_id))

        booking = Booking(event_id=event.id, name=name, email=email, seats_booked=seats)
        event.seats -= seats
        db.session.add(booking)
        db.session.commit()
        return redirect(url_for('confirm', booking_id=booking.id))

    return render_template('book.html', event=event)


@app.route('/confirm/<int:booking_id>')
def confirm(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    return render_template('confirm.html', booking=booking)


# ------------------------------
# MAIN ENTRY
# ------------------------------
if __name__ == '__main__':
    app.run(debug=True)
