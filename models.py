from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import enum

db = SQLAlchemy()


# ──────────────────────────────────────────────
# ENUM lar
# ──────────────────────────────────────────────
class GenderEnum(enum.Enum):
    male = 'male'
    female = 'female'


class HerdStatusEnum(enum.Enum):
    active = 'active'
    inactive = 'inactive'
    archived = 'archived'


class DeviceTypeEnum(enum.Enum):
    gps = 'gps'
    rfid = 'rfid'
    relay = 'relay'          # retranslyator
    climate_sensor = 'climate_sensor'


class DeviceStatusEnum(enum.Enum):
    online = 'online'
    offline = 'offline'
    low_battery = 'low_battery'
    maintenance = 'maintenance'


class WaterSourceTypeEnum(enum.Enum):
    river = 'river'          # daryo
    canal = 'canal'          # ariq
    well = 'well'            # quduq
    lake = 'lake'            # ko'l
    reservoir = 'reservoir'  # suv ombori


class PastureStatusEnum(enum.Enum):
    available = 'available'
    full = 'full'
    resting = 'resting'      # dam olish rejimida
    blocked = 'blocked'


# ──────────────────────────────────────────────
# ASOSIY MODELLAR
# ──────────────────────────────────────────────

class Cattle(db.Model):
    __tablename__ = 'cattle'

    cattle_id   = db.Column(db.Integer, primary_key=True)
    rfid_code   = db.Column(db.String(50), unique=True, nullable=False)
    nickname    = db.Column(db.String(100))
    birth_date  = db.Column(db.Date)
    breed       = db.Column(db.String(100))
    gender      = db.Column(db.Enum(GenderEnum))
    owner_name  = db.Column(db.String(150))
    weight_kg   = db.Column(db.Numeric(6, 2))
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    gps_data     = db.relationship('GPSData',    backref='cattle', lazy=True)
    rfid_reads   = db.relationship('RFIDReads',  backref='cattle', lazy=True)
    animal_herds = db.relationship('AnimalHerd', backref='cattle', lazy=True)

    def to_dict(self):
        return {
            'cattle_id':  self.cattle_id,
            'rfid_code':  self.rfid_code,
            'nickname':   self.nickname,
            'birth_date': self.birth_date.isoformat() if self.birth_date else None,
            'breed':      self.breed,
            'gender':     self.gender.value if self.gender else None,
            'owner_name': self.owner_name,
            'weight_kg':  float(self.weight_kg) if self.weight_kg else None,
        }


class Pastures(db.Model):
    """Yaylov maydonlari"""
    __tablename__ = 'pastures'

    pasture_id       = db.Column(db.Integer, primary_key=True)
    name             = db.Column(db.String(100), nullable=False)
    region           = db.Column(db.String(100))
    district         = db.Column(db.String(100))
    area_ha          = db.Column(db.Numeric(10, 2))   # gektarda
    capacity_heads   = db.Column(db.Integer)           # max hayvon soni
    soil_type        = db.Column(db.String(100))
    vegetation_type  = db.Column(db.String(100))
    usage_type       = db.Column(db.String(100))
    status           = db.Column(db.Enum(PastureStatusEnum), default=PastureStatusEnum.available)
    grass_level_pct  = db.Column(db.Numeric(5, 2))    # o'tloq zaxirasi (%)
    latitude         = db.Column(db.Numeric(9, 6))
    longitude        = db.Column(db.Numeric(9, 6))
    description      = db.Column(db.Text)

    herds         = db.relationship('Herds',        backref='pasture', lazy=True)
    climate_data  = db.relationship('ClimateData',  backref='pasture', lazy=True)
    water_sources = db.relationship('WaterSource',  backref='pasture', lazy=True)

    def to_dict(self):
        return {
            'pasture_id':      self.pasture_id,
            'name':            self.name,
            'region':          self.region,
            'district':        self.district,
            'area_ha':         float(self.area_ha) if self.area_ha else None,
            'capacity_heads':  self.capacity_heads,
            'status':          self.status.value if self.status else None,
            'grass_level_pct': float(self.grass_level_pct) if self.grass_level_pct else None,
            'latitude':        float(self.latitude) if self.latitude else None,
            'longitude':       float(self.longitude) if self.longitude else None,
        }


class Herds(db.Model):
    """Podalar"""
    __tablename__ = 'herds'

    herd_id    = db.Column(db.Integer, primary_key=True)
    name       = db.Column(db.String(100), nullable=False)
    pasture_id = db.Column(db.Integer, db.ForeignKey('pastures.pasture_id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    status     = db.Column(db.Enum(HerdStatusEnum), default=HerdStatusEnum.active)

    animal_herds = db.relationship('AnimalHerd', backref='herd', lazy=True)

    def to_dict(self):
        return {
            'herd_id':    self.herd_id,
            'name':       self.name,
            'pasture_id': self.pasture_id,
            'status':     self.status.value if self.status else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }


class AnimalHerd(db.Model):
    """Hayvon — Poda bog'lanish jadvali"""
    __tablename__ = 'animal_herd'

    animal_herd_id = db.Column(db.Integer, primary_key=True)
    cattle_id      = db.Column(db.Integer, db.ForeignKey('cattle.cattle_id'), nullable=False)
    herd_id        = db.Column(db.Integer, db.ForeignKey('herds.herd_id'),   nullable=False)
    joined_at      = db.Column(db.DateTime, default=datetime.utcnow)
    left_at        = db.Column(db.DateTime)


# ──────────────────────────────────────────────
# KUZATUV VA LOKALIZATSIYA
# ──────────────────────────────────────────────

class GPSData(db.Model):
    """Hayvonlar GPS koordinatalari"""
    __tablename__ = 'gps_data'

    gps_id     = db.Column(db.Integer, primary_key=True)
    cattle_id  = db.Column(db.Integer, db.ForeignKey('cattle.cattle_id'), nullable=False)
    latitude   = db.Column(db.Numeric(9, 6), nullable=False)
    longitude  = db.Column(db.Numeric(9, 6), nullable=False)
    altitude_m = db.Column(db.Numeric(7, 2))
    speed_kmh  = db.Column(db.Numeric(5, 2))
    timestamp  = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'gps_id':    self.gps_id,
            'cattle_id': self.cattle_id,
            'latitude':  float(self.latitude),
            'longitude': float(self.longitude),
            'timestamp': self.timestamp.isoformat() if self.timestamp else None,
        }


class RFIDReads(db.Model):
    """RFID o'qish loglari"""
    __tablename__ = 'rfid_reads'

    rfid_id       = db.Column(db.Integer, primary_key=True)
    cattle_id     = db.Column(db.Integer, db.ForeignKey('cattle.cattle_id'), nullable=False)
    location_code = db.Column(db.String(100))
    read_time     = db.Column(db.DateTime, default=datetime.utcnow)


# ──────────────────────────────────────────────
# INVENTARIZATSIYA — YAYLOV UCHUN
# ──────────────────────────────────────────────

class Device(db.Model):
    """GPS, RFID, sensor qurilmalari"""
    __tablename__ = 'devices'

    device_id    = db.Column(db.Integer, primary_key=True)
    serial_no    = db.Column(db.String(100), unique=True, nullable=False)
    device_type  = db.Column(db.Enum(DeviceTypeEnum), nullable=False)
    cattle_id    = db.Column(db.Integer, db.ForeignKey('cattle.cattle_id'), nullable=True)
    pasture_id   = db.Column(db.Integer, db.ForeignKey('pastures.pasture_id'), nullable=True)
    battery_pct  = db.Column(db.Integer)              # 0–100
    status       = db.Column(db.Enum(DeviceStatusEnum), default=DeviceStatusEnum.online)
    last_seen    = db.Column(db.DateTime, default=datetime.utcnow)
    installed_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'device_id':   self.device_id,
            'serial_no':   self.serial_no,
            'device_type': self.device_type.value if self.device_type else None,
            'cattle_id':   self.cattle_id,
            'pasture_id':  self.pasture_id,
            'battery_pct': self.battery_pct,
            'status':      self.status.value if self.status else None,
            'last_seen':   self.last_seen.isoformat() if self.last_seen else None,
        }


class WaterSource(db.Model):
    """Yaylovdagi suv manbalari"""
    __tablename__ = 'water_sources'

    source_id   = db.Column(db.Integer, primary_key=True)
    pasture_id  = db.Column(db.Integer, db.ForeignKey('pastures.pasture_id'), nullable=False)
    name        = db.Column(db.String(100))
    source_type = db.Column(db.Enum(WaterSourceTypeEnum))
    latitude    = db.Column(db.Numeric(9, 6))
    longitude   = db.Column(db.Numeric(9, 6))
    is_active   = db.Column(db.Boolean, default=True)
    capacity_l  = db.Column(db.Numeric(10, 2))        # litrda
    notes       = db.Column(db.Text)

    def to_dict(self):
        return {
            'source_id':   self.source_id,
            'pasture_id':  self.pasture_id,
            'name':        self.name,
            'source_type': self.source_type.value if self.source_type else None,
            'latitude':    float(self.latitude) if self.latitude else None,
            'longitude':   float(self.longitude) if self.longitude else None,
            'is_active':   self.is_active,
            'capacity_l':  float(self.capacity_l) if self.capacity_l else None,
        }


class PastureTransport(db.Model):
    """Yaylovdagi transport va uskunalar"""
    __tablename__ = 'pasture_transport'

    transport_id  = db.Column(db.Integer, primary_key=True)
    pasture_id    = db.Column(db.Integer, db.ForeignKey('pastures.pasture_id'))
    name          = db.Column(db.String(100))          # masalan: UAZ-452, Traktor
    plate_number  = db.Column(db.String(20))
    is_available  = db.Column(db.Boolean, default=True)
    notes         = db.Column(db.Text)

    def to_dict(self):
        return {
            'transport_id': self.transport_id,
            'pasture_id':   self.pasture_id,
            'name':         self.name,
            'plate_number': self.plate_number,
            'is_available': self.is_available,
        }


# ──────────────────────────────────────────────
# IQLIM MA'LUMOTLARI
# ──────────────────────────────────────────────

class ClimateData(db.Model):
    """Yaylov iqlim ma'lumotlari"""
    __tablename__ = 'climate_data'

    climate_id       = db.Column(db.Integer, primary_key=True)
    pasture_id       = db.Column(db.Integer, db.ForeignKey('pastures.pasture_id'), nullable=False)
    recorded_at      = db.Column(db.DateTime, default=datetime.utcnow)
    temperature_avg  = db.Column(db.Numeric(4, 2))
    temperature_max  = db.Column(db.Numeric(4, 2))
    temperature_min  = db.Column(db.Numeric(4, 2))
    humidity         = db.Column(db.Numeric(5, 2))
    wind_speed       = db.Column(db.Numeric(5, 2))
    solar_radiation  = db.Column(db.Numeric(8, 2))
    precipitation    = db.Column(db.Numeric(6, 2))
    soil_moisture    = db.Column(db.Numeric(5, 2))

    def to_dict(self):
        return {
            'climate_id':      self.climate_id,
            'pasture_id':      self.pasture_id,
            'recorded_at':     self.recorded_at.isoformat() if self.recorded_at else None,
            'temperature_avg': float(self.temperature_avg) if self.temperature_avg else None,
            'humidity':        float(self.humidity) if self.humidity else None,
            'wind_speed':      float(self.wind_speed) if self.wind_speed else None,
            'soil_moisture':   float(self.soil_moisture) if self.soil_moisture else None,
        }
