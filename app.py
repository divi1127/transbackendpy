from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from config import Config
from models import db, UserMaster, VehicleMaster, MakeMaster, ModelMaster , PeriodicityMaster, ReminderTypeMaster, Reminders

from flask import session
from datetime import datetime, timezone
import re
from flask import request, jsonify





app = Flask(__name__)
CORS(app, origins="http://localhost:5173", supports_credentials=True)
app.config.from_object(Config)

db.init_app(app)

# ✅ Add user endpoint
@app.route('/api/add_user', methods=['POST'])
def add_user():
    try:
        data = request.json
        
        # ❌ No password hashing — directly store the given password
        user = UserMaster(
            UserName=data['UserName'],
            Password=data['Password'],  # store as plain text
            EmailId=data.get('EmailId'),
            Phone=data.get('Phone')
        )
        
        db.session.add(user)
        db.session.commit()
        
        return jsonify({"success": True, "message": "User added"}), 201
    
    except Exception as e:
        print("❌ Error adding user:", e)
        return jsonify({"success": False, "message": "Internal server error"}), 500

# ✅ Login endpoint
@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json()
    username = data.get("username", "").strip()
    password = data.get("password", "").strip()

    # Validate username (only letters)
    if not re.fullmatch(r"[A-Za-z]+", username):
        return jsonify({"field": "username", "message": "Username must contain only letters"}), 400

    # Validate password (min 6 chars, letters & numbers)
    if not re.fullmatch(r"^(?=.*[A-Za-z])(?=.*\d)[A-Za-z\d]{6,}$", password):
        return jsonify({"field": "password", "message": "Password must be at least 6 characters and include letters & numbers"}), 400

    # Admin login
    if username == "admin" and password == "admin123":
        return jsonify({
            "message": "Admin login successful",
            "role": "admin",
            "userId": 0
        }), 200

    # Check regular user
    user = UserMaster.query.filter_by(UserName=username).first()
    if user and user.Password == password:
        return jsonify({
            "message": "User login successful",
            "role": "user",
            "username": user.UserName,
            "userId": user.UserId
        }), 200

    return jsonify({"message": "Invalid username or password"}), 401
    

    

def parse_date(date_str):
    if date_str and date_str.strip():
        try:
            return datetime.strptime(date_str, '%Y-%m-%d')  # datetime class's strptime
        except ValueError:
            return None
    return None


# ------------------ MakeMaster ----------------------

@app.route('/api/makes', methods=['GET'])
def get_makes():
    makes = MakeMaster.query.all()
    return jsonify([
        {
            "Make": m.Make,
            "LastUpdate": m.LastUpdate.isoformat(),
            "LastUpdateUserId": m.LastUpdateUserId
        }
        for m in makes
    ])

@app.route('/api/makes', methods=['POST'])
def add_make():
    data = request.get_json()
    make_name = data.get('Make')
    user_id = data.get('LastUpdateUserId')

    if not make_name or not user_id:
        return jsonify({"error": "Make and LastUpdateUserId are required"}), 400

    existing = MakeMaster.query.filter_by(Make=make_name).first()
    if existing:
        return jsonify({"error": "Make already exists"}), 400

    new_make = MakeMaster(
        Make=make_name,
        LastUpdate=datetime.now(timezone.utc),
        LastUpdateUserId=user_id
    )

    db.session.add(new_make)
    db.session.commit()

    return jsonify({"message": "Make added successfully"}), 201

@app.route('/api/makes/<string:make_name>', methods=['PUT'])
def update_make(make_name):
    data = request.get_json()
    new_make_name = data.get("Make")
    user_id = data.get("LastUpdateUserId")

    if not new_make_name or not user_id:
        return jsonify({"error": "Make and LastUpdateUserId are required"}), 400

    make = MakeMaster.query.filter_by(Make=make_name).first()
    if not make:
        return jsonify({"error": "Make not found"}), 404

    # Update the make
    make.Make = new_make_name
    make.LastUpdate = datetime.now(timezone.utc)
    make.LastUpdateUserId = user_id

    db.session.commit()

    return jsonify({"message": "Make updated successfully"}), 200

# ------------------ ModelMaster ----------------------

@app.route('/api/models', methods=['GET'])
def get_models():
    models = ModelMaster.query.all()
    result = []
    for m in models:
        result.append({
            "Make": m.Make,
            "Model": m.Model,
            "LastUpdate": m.LastUpdate.isoformat() if m.LastUpdate else None,
            "LastUpdateUserId": m.LastUpdateUserId
        })
    return jsonify(result), 200

@app.route('/api/models', methods=['POST'])
def add_model():
    data = request.get_json()
    make_name = data.get('Make')
    model_name = data.get('Model')
    user_id = data.get('LastUpdateUserId')

    if not make_name or not model_name:
        return jsonify({"error": "Make and Model are required"}), 400

    # Check if Make exists (optional, but recommended)
    make = MakeMaster.query.filter_by(Make=make_name).first()
    if not make:
        return jsonify({"error": "Make does not exist"}), 400

    # Check if model already exists
    existing = ModelMaster.query.filter_by(Make=make_name, Model=model_name).first()
    if existing:
        return jsonify({"error": "Model already exists"}), 400

    new_model = ModelMaster(
        Make=make_name,
        Model=model_name,
        LastUpdate=datetime.utcnow(),
        LastUpdateUserId=user_id
    )
    db.session.add(new_model)
    db.session.commit()

    return jsonify({"message": "Model added successfully"}), 201

@app.route('/api/models/<string:make>/<string:model>', methods=['PUT'])
def update_model(make, model):
    data = request.get_json()
    new_make = data.get("Make")
    new_model = data.get("Model")
    user_id = data.get("LastUpdateUserId")

    if not new_make or not new_model or not user_id:
        return jsonify({"error": "Make, Model, and LastUpdateUserId are required"}), 400

    existing_model = ModelMaster.query.filter_by(Make=make, Model=model).first()
    if not existing_model:
        return jsonify({"error": "Model not found"}), 404

    # Check for duplicate by Make/Model, exclude current record
    duplicate = ModelMaster.query.filter_by(Make=new_make, Model=new_model).first()
    if duplicate and duplicate.id != existing_model.id:  # assuming `id` is PK
        return jsonify({"error": "Model with this Make already exists"}), 400

    try:
        existing_model.Make = new_make
        existing_model.Model = new_model
        existing_model.LastUpdate = datetime.utcnow()
        existing_model.LastUpdateUserId = user_id

        db.session.commit()
        return jsonify({"message": "Model updated successfully"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500



# ------------------ VehicleMaster ----------------------

from datetime import date, datetime

def safe_isoformat(value):
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    return None

@app.route('/api/vehicles', methods=['GET'])
def get_vehicles():
    vehicles = VehicleMaster.query.all()
    result = []
    for v in vehicles:
        result.append({
            "VehicleNo": v.VehicleNo,
            "Make": v.Make,
            "Model": v.Model,
            "YearOfManufacture": v.YearOfManufacture,
            "Fuel": v.Fuel,
            "Colour": v.Colour,
            "EngineNumber": v.EngineNumber,
            "SeatingCapacity": v.SeatingCapacity,
            "Seating": v.Seating,
            "OwnerName": v.OwnerName,
            "OwnerPhone": v.OwnerPhone,
            "PreviousOwnerCount": v.PreviousOwnerCount,
            "Tonnage": str(v.Tonnage) if v.Tonnage is not None else None,
            "BodyBuiltBy": v.BodyBuiltBy,
            "RTO": v.RTO,
            "RCValidUpto": safe_isoformat(v.RCValidUpto),
            "GPSInstalledOn": safe_isoformat(v.GPSInstalledOn),
            "PollutionCheck": safe_isoformat(v.PollutionCheck),
            "FC": safe_isoformat(v.FC),
            "Km": v.Km,
            "LastUpdate": safe_isoformat(v.LastUpdate),
            "LastUpdateUserId": v.LastUpdateUserId
        })
    return jsonify(result), 200

@app.route('/api/add_vehicle', methods=['POST'])
def add_vehicle():
    try:
        data = request.get_json()

        vehicle = VehicleMaster(
            VehicleNo=data.get('VehicleNo'),
            Make=data.get('Make'),
            Model=data.get('Model'),
            YearOfManufacture=data.get('YearOfManufacture'),
            Fuel=data.get('Fuel'),
            Colour=data.get('Colour'),
            EngineNumber=data.get('EngineNumber'),
            SeatingCapacity=data.get('SeatingCapacity'),
            Seating=data.get('Seating'),
            OwnerName=data.get('OwnerName'),
            OwnerPhone=data.get('OwnerPhone'),
            PreviousOwnerCount=data.get('PreviousOwnerCount', 0),
            Tonnage=data.get('Tonnage'),
            BodyBuiltBy=data.get('BodyBuiltBy'),
            RTO=data.get('RTO'),
            RCValidUpto=parse_date(data.get('RCValidUpto')),
            GPSInstalledOn=parse_date(data.get('GPSInstalledOn')),
            PollutionCheck=parse_date(data.get('PollutionCheck')),
            FC=parse_date(data.get('FC')),
            Km=data.get('Km'),
            LastUpdate=datetime.utcnow(),
            LastUpdateUserId=data.get('LastUpdateUserId')
        )

        db.session.add(vehicle)
        db.session.commit()

        return jsonify({"message": "Vehicle added successfully"}), 201

    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500
    
@app.route('/api/vehicles/<string:vehicle_no>', methods=['PUT'])
def update_vehicle(vehicle_no):
    try:
        vehicle = VehicleMaster.query.get(vehicle_no)
        if not vehicle:
            return jsonify({"error": "Vehicle not found"}), 404

        data = request.get_json()
        
        # Update fields
        for field, value in data.items():
            if hasattr(vehicle, field):
                setattr(vehicle, field, value)

        vehicle.LastUpdate = datetime.utcnow()

        db.session.commit()
        return jsonify({"message": "Vehicle updated successfully"}), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    
    


@app.route('/api/periodicities', methods=['GET'])
def get_periodicities():
    periodicities = PeriodicityMaster.query.all()
    return jsonify([
        {
            "Periodicity": p.Periodicity,
            "KM_Date": p.KM_Date,
            "LastUpdate": p.LastUpdate.strftime("%Y-%m-%d %H:%M:%S"),
            "LastUpdateUserId": p.LastUpdateUserId
        }
        for p in periodicities
    ])

@app.route('/api/periodicities', methods=['POST'])
def add_periodicity():
    data = request.json
    existing = PeriodicityMaster.query.get(data['Periodicity'])
    if existing:
        return jsonify({"error": "Periodicity already exists"}), 400

    new_p = PeriodicityMaster(
        Periodicity=data['Periodicity'],
        KM_Date=data['KM_Date'],
        
        LastUpdate = datetime.now(timezone.utc),
        LastUpdateUserId=data['LastUpdateUserId']
    )
    db.session.add(new_p)
    db.session.commit()
    return jsonify({"message": "Periodicity added successfully"}), 201

@app.route('/api/periodicities/<string:periodicity_id>', methods=['PUT'])
def update_periodicity(periodicity_id):
    data = request.json
    periodicity = PeriodicityMaster.query.get(periodicity_id)
    if not periodicity:
        return jsonify({"error": "Periodicity not found"}), 404

    periodicity.KM_Date = data.get('KM_Date', periodicity.KM_Date)
    periodicity.LastUpdate = datetime.utcnow()
    periodicity.LastUpdateUserId = data['LastUpdateUserId']

    db.session.commit()
    return jsonify({"message": "Periodicity updated successfully"})

# --------------------------
# REMINDER TYPE API
# --------------------------
@app.route('/api/reminder_types', methods=['GET'])
def get_reminder_types():
    reminder_types = ReminderTypeMaster.query.all()
    return jsonify([
        {
            "ReminderTypeId": r.ReminderTypeId,
            "Description": r.Description,
            "Periodicity": r.Periodicity,
            "LastUpdate": r.LastUpdate.strftime("%Y-%m-%d %H:%M:%S"),
            "LastUpdateUserId": r.LastUpdateUserId
        }
        for r in reminder_types
    ])

@app.route('/api/reminder_types', methods=['POST'])
def add_reminder_type():
    data = request.json
    new_r = ReminderTypeMaster(
        ReminderTypeId=data['ReminderTypeId'],
        Description=data['Description'],
        Periodicity=data['Periodicity'],
        LastUpdate=datetime.utcnow(),
        LastUpdateUserId=data['LastUpdateUserId']
    )
    db.session.add(new_r)
    db.session.commit()
    return jsonify({"message": "Reminder type added successfully"}), 201


# --------------------------
# REMINDERS API
# --------------------------
@app.route('/api/reminders', methods=['GET'])
def get_reminders():
    filters = request.args
    query = Reminders.query

    # ✅ Filtering by Date or KM if provided from frontend
    if 'ReminderDate' in filters and filters['ReminderDate']:
        query = query.filter(Reminders.ReminderDate == filters['ReminderDate'])

    if 'KM' in filters and filters['KM']:
        query = query.filter(Reminders.KM == int(filters['KM']))

    reminders = query.all()
    return jsonify([
        {
            "VehicleNo": r.VehicleNo,
            "ReminderType": r.ReminderType,
            "ReminderDate": r.ReminderDate.strftime("%Y-%m-%d") if r.ReminderDate else None,
            "KM": r.KM,
            "LastUpdate": r.LastUpdate.strftime("%Y-%m-%d %H:%M:%S"),
            "LastUpdateUserId": r.LastUpdateUserId
        }
        for r in reminders
    ])

@app.route('/api/reminders', methods=['POST'])
def add_reminder():
    data = request.json
    new_reminder = Reminders(
        VehicleNo=data['VehicleNo'],
        ReminderType=data['ReminderType'],
        ReminderDate=datetime.strptime(data['ReminderDate'], "%Y-%m-%d").date() if data.get('ReminderDate') else None,
        KM=data.get('KM'),
        LastUpdate=datetime.utcnow(),
        LastUpdateUserId=data['LastUpdateUserId']
    )
    db.session.add(new_reminder)
    db.session.commit()
    return jsonify({"message": "Reminder added successfully"}), 201


if __name__ == "__main__":
    app.run(debug=True)



