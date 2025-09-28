from flask import Blueprint, render_template, request, jsonify, flash, redirect, url_for
from PIL import Image
import io
import base64
from flask_login import current_user, login_user, logout_user, login_required

# Import our forms, models, and services
from .services import ml_service
from .forms import LoginForm, RegistrationForm
from .models import User, db

main_bp = Blueprint('main_bp', __name__)

# Landing page/Dashboard
@main_bp.route('/')
@main_bp.route('/index')
@login_required # <-- This is the decorator that protects the page
def index():
    """Renders the main dashboard page."""
    return render_template('index.html')

# API endpoint for predictions
@main_bp.route('/predict', methods=['POST'])
@login_required # <-- This protects the API endpoint as well
def predict():
    """Handles the image upload and returns the prediction."""
    if 'file' not in request.files:
        return jsonify({'error': 'No file part in the request'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected for uploading'}), 400

    try:
        img = Image.open(file.stream).convert('RGB')
        segmented_image, caption = ml_service.process_image(img)
        buffered = io.BytesIO()
        segmented_image.save(buffered, format="PNG")
        img_str = base64.b64encode(buffered.getvalue()).decode()
        return jsonify({'caption': caption, 'image': img_str})
    except Exception as e:
        print(f"Error processing image: {e}")
        return jsonify({'error': f'An error occurred: {str(e)}'}), 500

# User Login Route
@main_bp.route('/login', methods=['GET', 'POST'])
def login():
    # If user is already logged in, redirect them to the dashboard
    if current_user.is_authenticated:
        return redirect(url_for('main_bp.index'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = db.session.scalar(db.select(User).where(User.username == form.username.data))
        if user is None or not user.check_password(form.password.data):
            flash('Invalid username or password')
            return redirect(url_for('main_bp.login'))
        
        login_user(user, remember=form.remember_me.data)
        return redirect(url_for('main_bp.index'))
        
    return render_template('login.html', form=form)

# User Logout Route
@main_bp.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('main_bp.login'))

# User Registration Route
@main_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main_bp.index'))
    
    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(username=form.username.data, email=form.email.data)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash('Congratulations, you are now a registered user!')
        return redirect(url_for('main_bp.login'))
        
    return render_template('register.html', form=form)