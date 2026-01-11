from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

# ============================
# UserMaster
# ============================
class UserMaster(db.Model):
    __tablename__ = 'UserMaster'

    UserId = db.Column(db.Integer, primary_key=True, autoincrement=True)
    Password = db.Column(db.String(255), nullable=False)
    UserName = db.Column(db.String(100), nullable=False)
    EmailId = db.Column(db.String(255))
    Phone = db.Column(db.String(20))
    LastUpdate = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    make_master = db.relationship('MakeMaster', backref='user', lazy=True)
    model_master = db.relationship('ModelMaster', backref='user', lazy=True)
    periodicity_master = db.relationship('PeriodicityMaster', backref='user', lazy=True)
    reminder_type_master = db.relationship('ReminderTypeMaster', backref='user', lazy=True)
    vehicle_master = db.relationship('VehicleMaster', backref='user', lazy=True)
    reminders = db.relationship('Reminders', backref='user', lazy=True)


class UserMasterArchive(db.Model):
    __tablename__ = 'UserMaster_Archive'
    __table_args__ = (
        db.PrimaryKeyConstraint('UserId', name='pk_UserMasterArchive'),
        {'extend_existing': True}
    )

    UserId = db.Column(db.Integer)
    Password = db.Column(db.String(255))
    UserName = db.Column(db.String(100))
    EmailId = db.Column(db.String(255))
    Phone = db.Column(db.String(20))
    LastUpdate = db.Column(db.DateTime)
    ArchivedDate = db.Column(db.DateTime, default=datetime.utcnow)



# ============================
# MakeMaster
# ============================
class MakeMaster(db.Model):
    __tablename__ = 'MakeMaster'

    Make = db.Column(db.String(50), primary_key=True)
    LastUpdate = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    LastUpdateUserId = db.Column(db.Integer, db.ForeignKey('UserMaster.UserId'), nullable=False)

    model_master = db.relationship('ModelMaster', backref='make', lazy=True)



class MakeMasterArchive(db.Model):
    __tablename__ = 'MakeMaster_Archive'
    __table_args__ = (
        db.PrimaryKeyConstraint('Make', name='pk_MakeMasterArchive'),
        {'extend_existing': True}
    )

    Make = db.Column(db.String(50))
    LastUpdate = db.Column(db.DateTime)
    LastUpdateUserId = db.Column(db.Integer)
    ArchivedDate = db.Column(db.DateTime, default=datetime.utcnow)


# ============================
# ModelMaster
# ============================
class ModelMaster(db.Model):
    __tablename__ = 'ModelMaster'

    Make = db.Column(db.String(50), db.ForeignKey('MakeMaster.Make'), primary_key=True)
    Model = db.Column(db.String(50), primary_key=True)
    LastUpdate = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    LastUpdateUserId = db.Column(db.Integer, db.ForeignKey('UserMaster.UserId'), nullable=False)

    vehicle_master = db.relationship('VehicleMaster', backref='model', lazy=True)


class ModelMasterArchive(db.Model):
    __tablename__ = 'ModelMaster_Archive'
    __table_args__ = (
        db.PrimaryKeyConstraint('Make', 'Model', name='pk_ModelMasterArchive'),
        {'extend_existing': True}
    )

    Make = db.Column(db.String(50))
    Model = db.Column(db.String(50))
    LastUpdate = db.Column(db.DateTime)
    LastUpdateUserId = db.Column(db.Integer)
    ArchivedDate = db.Column(db.DateTime, default=datetime.utcnow)
    


# ============================
# PeriodicityMaster
# ============================
class PeriodicityMaster(db.Model):
    __tablename__ = 'PeriodicityMaster'

    Periodicity = db.Column(db.String(50), primary_key=True)
    KM_Date = db.Column(db.String(50))
    LastUpdate = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    LastUpdateUserId = db.Column(db.Integer, db.ForeignKey('UserMaster.UserId'), nullable=False)

    reminder_type_master = db.relationship('ReminderTypeMaster', backref='periodicity', lazy=True)
    @property
    def unit(self):
        return self.KM_Date


class PeriodicityMasterArchive(db.Model):
    __tablename__ = 'PeriodicityMaster_Archive'
    __table_args__ = (
        db.PrimaryKeyConstraint('Periodicity', name='pk_PeriodicityMasterArchive'),
    )

    Periodicity = db.Column(db.String(50))
    KM_Date = db.Column(db.String(50))
    LastUpdate = db.Column(db.DateTime)
    LastUpdateUserId = db.Column(db.Integer)
    ArchivedDate = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)


# ============================
# ReminderTypeMaster
# ============================
class ReminderTypeMaster(db.Model):
    __tablename__ = 'ReminderTypeMaster'

    ReminderTypeId = db.Column(db.String(50), primary_key=True)
    Description = db.Column(db.String(255))
    Periodicity = db.Column(db.String(50), db.ForeignKey('PeriodicityMaster.Periodicity'))
    LastUpdate = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    LastUpdateUserId = db.Column(db.Integer, db.ForeignKey('UserMaster.UserId'), nullable=False)

    reminders = db.relationship('Reminders', backref='reminder_type', lazy=True)


class ReminderTypeMasterArchive(db.Model):
    __tablename__ = 'ReminderTypeMaster_Archive'
    __table_args__ = (
        db.PrimaryKeyConstraint('ReminderTypeId', name='pk_ReminderTypeMasterArchive'),
    )

    ReminderTypeId = db.Column(db.String(50))
    Description = db.Column(db.String(255))
    Periodicity = db.Column(db.String(50))
    LastUpdate = db.Column(db.DateTime)
    LastUpdateUserId = db.Column(db.Integer)
    ArchivedDate = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)


# ============================
# VehicleMaster
# ============================
class VehicleMaster(db.Model):
    __tablename__ = 'VehicleMaster'

    VehicleNo = db.Column(db.String(50), primary_key=True)
    Make = db.Column(db.String(50), nullable=False)
    Model = db.Column(db.String(50), nullable=False)
    YearOfManufacture = db.Column(db.Integer)
    Fuel = db.Column(db.String(50))
    Colour = db.Column(db.String(50))
    EngineNumber = db.Column(db.String(100))
    SeatingCapacity = db.Column(db.Integer)
    Seating = db.Column(db.String(50))
    OwnerName = db.Column(db.String(100))
    OwnerPhone = db.Column(db.String(20), default='0')
    PreviousOwnerCount = db.Column(db.Integer)
    Tonnage = db.Column(db.Numeric(10, 2))
    BodyBuiltBy = db.Column(db.String(100))
    RTO = db.Column(db.String(100))
    RCValidUpto = db.Column(db.Date)
    GPSInstalledOn = db.Column(db.Date)
    PollutionCheck = db.Column(db.Date, nullable=True)  # Added
    FC = db.Column(db.Date, nullable=True)              # Added
    Km = db.Column(db.Integer, nullable=True)           # Added
    LastUpdate = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    LastUpdateUserId = db.Column(db.Integer, db.ForeignKey('UserMaster.UserId'), nullable=False)

    __table_args__ = (
        db.ForeignKeyConstraint(['Make', 'Model'], ['ModelMaster.Make', 'ModelMaster.Model']),
    )

    reminders = db.relationship('Reminders', backref='vehicle', lazy=True)

class VehicleMasterArchive(db.Model):
    __tablename__ = 'VehicleMaster_Archive'
    __table_args__ = (
        db.PrimaryKeyConstraint('VehicleNo', name='pk_VehicleMasterArchive'),
    )

    VehicleNo = db.Column(db.String(50))
    Make = db.Column(db.String(50))
    Model = db.Column(db.String(50))
    YearOfManufacture = db.Column(db.Integer)
    Fuel = db.Column(db.String(50))
    Colour = db.Column(db.String(50))
    EngineNumber = db.Column(db.String(100))
    SeatingCapacity = db.Column(db.Integer)
    Seating = db.Column(db.String(50))
    OwnerName = db.Column(db.String(100))
    OwnerPhone = db.Column(db.String(20))
    PreviousOwnerCount = db.Column(db.Integer)
    Tonnage = db.Column(db.Numeric(10, 2))
    BodyBuiltBy = db.Column(db.String(100))
    RTO = db.Column(db.String(100))
    RCValidUpto = db.Column(db.Date)
    GPSInstalledOn = db.Column(db.Date)
    PollutionCheck = db.Column(db.Date, nullable=True)   # Added
    FC = db.Column(db.Date, nullable=True)                # Added
    Km = db.Column(db.Integer, nullable=True)             # Added
    LastUpdate = db.Column(db.DateTime)
    LastUpdateUserId = db.Column(db.Integer)
    ArchivedDate = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)


# ============================
# Reminders
# ============================
class Reminders(db.Model):
    __tablename__ = 'Reminders'

    VehicleNo = db.Column(db.String(50), db.ForeignKey('VehicleMaster.VehicleNo'), primary_key=True)
    ReminderType = db.Column(db.String(50), db.ForeignKey('ReminderTypeMaster.ReminderTypeId'), primary_key=True)
    ReminderDate = db.Column(db.Date)
    KM = db.Column(db.Integer)
    LastUpdate = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    LastUpdateUserId = db.Column(db.Integer, db.ForeignKey('UserMaster.UserId'), nullable=False)


class RemindersArchive(db.Model):
    __tablename__ = 'Reminders_Archive'
    __table_args__ = (
        db.PrimaryKeyConstraint('VehicleNo', 'ReminderType', name='pk_RemindersArchive'),
    )

    VehicleNo = db.Column(db.String(50))
    ReminderType = db.Column(db.String(50))
    ReminderDate = db.Column(db.Date)
    KM = db.Column(db.Integer)
    LastUpdate = db.Column(db.DateTime)
    LastUpdateUserId = db.Column(db.Integer)
    ArchivedDate = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)