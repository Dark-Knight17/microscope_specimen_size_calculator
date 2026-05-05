import os
import sys
from flask import Flask, render_template, request, redirect, url_for, flash, send_from_directory
from werkzeug.utils import secure_filename

# Add project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from core.microscopes import get_microscope_names
from core.units import get_supported_units
from core.validators import validate_username, validate_measured_size
from core.calculator import calculate_real_size
from core.database import save_calculation, get_all_calculations, delete_calculation

app = Flask(__name__)
app.secret_key = 'super-secret-scientific-key'

# Configuration
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    return render_template('index.html', 
                           microscopes=get_microscope_names(), 
                           units=get_supported_units())

@app.route('/calculate', methods=['POST'])
def calculate():
    username = request.form.get('username')
    size_str = request.form.get('measured_size')
    microscope = request.form.get('microscope_type')
    unit = request.form.get('output_unit')
    
    # Validation
    user_err = validate_username(username)
    size_err = validate_measured_size(size_str)
    
    if user_err or size_err:
        flash(user_err or size_err, 'danger')
        return redirect(url_for('index'))
    
    measured_size = float(size_str)
    
    # Handle Image Upload
    image_path = None
    if 'image' in request.files:
        file = request.files['image']
        if file and file.filename != '' and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            # Add timestamp to filename to avoid collisions
            from datetime import datetime
            filename = f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{filename}"
            image_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(image_path)
    
    # Calculate
    results = calculate_real_size(measured_size, microscope, unit)
    
    # Save to Database
    db_data = {
        'username': username,
        'measured_size': measured_size,
        'microscope_type': microscope,
        'magnification_factor': results['magnification_factor'],
        'real_size': results['real_size_converted'],
        'output_unit': unit,
        'image_path': image_path
    }
    save_calculation(db_data)
    
    # Prepare result for display
    display_result = results.copy()
    if image_path:
        display_result['image_url'] = url_for('uploaded_file', filename=os.path.basename(image_path))
    
    flash('Calculation successful!', 'success')
    return render_template('index.html', 
                           microscopes=get_microscope_names(), 
                           units=get_supported_units(),
                           result=display_result)

@app.route('/history')
def history():
    calc_history = get_all_calculations()
    return render_template('history.html', history=calc_history)

@app.route('/delete/<int:calc_id>', methods=['POST'])
def delete(calc_id):
    if delete_calculation(calc_id):
        flash(f'Record {calc_id} deleted.', 'success')
    else:
        flash('Could not delete record.', 'danger')
    return redirect(url_for('history'))

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

if __name__ == '__main__':
    app.run(debug=True)
