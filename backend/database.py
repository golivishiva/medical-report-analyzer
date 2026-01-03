# backend/database.py
"""
Database models and operations using SQLAlchemy
Handles all data persistence for medical records
"""

from sqlalchemy import create_engine, Column, String, Integer, Float, Date, DateTime, Boolean, Text, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
import uuid
from utils.config import Config

# Create database engine
engine = create_engine(Config.DATABASE_URL, echo=Config.DEBUG)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# ============================================================================
# DATABASE MODELS
# ============================================================================

class User(Base):
    """User account information"""
    __tablename__ = "users"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    username = Column(String, unique=True, nullable=False, index=True)
    email = Column(String, unique=True, index=True)
    password_hash = Column(String, nullable=False)
    full_name = Column(String)
    date_of_birth = Column(Date)
    gender = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_login = Column(DateTime)
    
    # Relationships
    documents = relationship("Document", back_populates="user", cascade="all, delete-orphan")
    lab_results = relationship("LabResult", back_populates="user", cascade="all, delete-orphan")
    medications = relationship("Medication", back_populates="user", cascade="all, delete-orphan")
    vital_signs = relationship("VitalSign", back_populates="user", cascade="all, delete-orphan")
    alerts = relationship("Alert", back_populates="user", cascade="all, delete-orphan")

class Document(Base):
    """Uploaded medical documents"""
    __tablename__ = "documents"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    document_type = Column(String, nullable=False)  # lab_report, prescription, radiology, etc.
    file_path = Column(String, nullable=False)
    file_name = Column(String, nullable=False)
    file_hash = Column(String)
    upload_date = Column(DateTime, default=datetime.utcnow)
    document_date = Column(Date)
    source = Column(String)  # Hospital/lab name
    raw_text = Column(Text)
    extracted_data = Column(Text)  # JSON string
    processed = Column(Boolean, default=False)
    
    # Relationships
    user = relationship("User", back_populates="documents")

class LabResult(Base):
    """Lab test results"""
    __tablename__ = "lab_results"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    document_id = Column(String, ForeignKey("documents.id"))
    test_date = Column(Date, nullable=False, index=True)
    test_name = Column(String, nullable=False)
    result_value = Column(String)
    result_numeric = Column(Float)  # For numeric values
    unit = Column(String)
    reference_range_min = Column(Float)
    reference_range_max = Column(Float)
    reference_range_text = Column(String)
    status = Column(String)  # normal, high, low, critical
    loinc_code = Column(String)
    notes = Column(Text)
    
    # Relationships
    user = relationship("User", back_populates="lab_results")

class Medication(Base):
    """Prescribed medications"""
    __tablename__ = "medications"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    document_id = Column(String, ForeignKey("documents.id"))
    medication_name = Column(String, nullable=False)
    dosage = Column(String)
    frequency = Column(String)
    route = Column(String)  # oral, injection, topical, etc.
    start_date = Column(Date)
    end_date = Column(Date)
    duration = Column(String)
    prescribing_doctor = Column(String)
    rxnorm_code = Column(String)
    active = Column(Boolean, default=True)
    instructions = Column(Text)
    
    # Relationships
    user = relationship("User", back_populates="medications")

class Diagnosis(Base):
    """Medical diagnoses"""
    __tablename__ = "diagnoses"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    document_id = Column(String, ForeignKey("documents.id"))
    diagnosis_date = Column(Date, nullable=False)
    condition_name = Column(String, nullable=False)
    icd10_code = Column(String)
    status = Column(String)  # active, resolved, chronic
    severity = Column(String)
    notes = Column(Text)

class VitalSign(Base):
    """Vital signs measurements"""
    __tablename__ = "vital_signs"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    measurement_date = Column(DateTime, default=datetime.utcnow, index=True)
    blood_pressure_systolic = Column(Integer)
    blood_pressure_diastolic = Column(Integer)
    heart_rate = Column(Integer)
    temperature = Column(Float)
    weight = Column(Float)
    height = Column(Float)
    bmi = Column(Float)
    oxygen_saturation = Column(Integer)
    respiratory_rate = Column(Integer)
    
    # Relationships
    user = relationship("User", back_populates="vital_signs")

class Alert(Base):
    """Health alerts and notifications"""
    __tablename__ = "alerts"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    alert_date = Column(DateTime, default=datetime.utcnow, index=True)
    alert_type = Column(String, nullable=False)  # critical_value, trend, medication, etc.
    severity = Column(String, nullable=False)  # low, medium, high, critical
    title = Column(String, nullable=False)
    message = Column(Text, nullable=False)
    related_test_id = Column(String)
    related_medication_id = Column(String)
    acknowledged = Column(Boolean, default=False)
    acknowledged_date = Column(DateTime)
    
    # Relationships
    user = relationship("User", back_populates="alerts")

# ============================================================================
# DATABASE OPERATIONS
# ============================================================================

class DatabaseManager:
    """Database operations manager"""
    
    def __init__(self):
        self.engine = engine
        self.SessionLocal = SessionLocal
    
    def init_db(self):
        """Initialize database tables"""
        Base.metadata.create_all(bind=self.engine)
        print("✅ Database initialized successfully!")
    
    def get_session(self):
        """Get database session"""
        return self.SessionLocal()
    
    # ========== USER OPERATIONS ==========
    
    def create_user(self, username, password_hash, email=None, full_name=None, dob=None, gender=None):
        """Create new user"""
        session = self.get_session()
        try:
            user = User(
                username=username,
                password_hash=password_hash,
                email=email,
                full_name=full_name,
                date_of_birth=dob,
                gender=gender
            )
            session.add(user)
            session.commit()
            session.refresh(user)
            return user
        except Exception as e:
            session.rollback()
            print(f"Error creating user: {e}")
            return None
        finally:
            session.close()
    
    def get_user_by_username(self, username):
        """Get user by username"""
        session = self.get_session()
        try:
            user = session.query(User).filter(User.username == username).first()
            return user
        finally:
            session.close()
    
    def update_last_login(self, user_id):
        """Update user's last login time"""
        session = self.get_session()
        try:
            user = session.query(User).filter(User.id == user_id).first()
            if user:
                user.last_login = datetime.utcnow()
                session.commit()
        finally:
            session.close()
    
    # ========== DOCUMENT OPERATIONS ==========
    
    def save_document(self, user_id, doc_type, file_path, file_name, file_hash=None, 
                     document_date=None, source=None, raw_text=None):
        """Save uploaded document"""
        session = self.get_session()
        try:
            doc = Document(
                user_id=user_id,
                document_type=doc_type,
                file_path=file_path,
                file_name=file_name,
                file_hash=file_hash,
                document_date=document_date,
                source=source,
                raw_text=raw_text
            )
            session.add(doc)
            session.commit()
            session.refresh(doc)
            return doc
        except Exception as e:
            session.rollback()
            print(f"Error saving document: {e}")
            return None
        finally:
            session.close()
    
    def get_user_documents(self, user_id, doc_type=None):
        """Get all documents for a user"""
        session = self.get_session()
        try:
            query = session.query(Document).filter(Document.user_id == user_id)
            if doc_type:
                query = query.filter(Document.document_type == doc_type)
            return query.order_by(Document.upload_date.desc()).all()
        finally:
            session.close()
    
    def update_document_extraction(self, document_id, extracted_data):
        """Update document with extracted data"""
        session = self.get_session()
        try:
            doc = session.query(Document).filter(Document.id == document_id).first()
            if doc:
                doc.extracted_data = extracted_data
                doc.processed = True
                session.commit()
                return True
            return False
        finally:
            session.close()
    
    # ========== LAB RESULT OPERATIONS ==========
    
    def save_lab_result(self, user_id, document_id, test_date, test_name, 
                       result_value, unit=None, ref_range_min=None, ref_range_max=None,
                       status=None, loinc_code=None):
        """Save lab test result"""
        session = self.get_session()
        try:
            # Try to convert result to numeric
            result_numeric = None
            try:
                result_numeric = float(result_value)
            except:
                pass
            
            lab_result = LabResult(
                user_id=user_id,
                document_id=document_id,
                test_date=test_date,
                test_name=test_name,
                result_value=result_value,
                result_numeric=result_numeric,
                unit=unit,
                reference_range_min=ref_range_min,
                reference_range_max=ref_range_max,
                status=status,
                loinc_code=loinc_code
            )
            session.add(lab_result)
            session.commit()
            session.refresh(lab_result)
            return lab_result
        except Exception as e:
            session.rollback()
            print(f"Error saving lab result: {e}")
            return None
        finally:
            session.close()
    
    def get_user_lab_results(self, user_id, test_name=None, start_date=None, end_date=None):
        """Get lab results for user with optional filters"""
        session = self.get_session()
        try:
            query = session.query(LabResult).filter(LabResult.user_id == user_id)
            
            if test_name:
                query = query.filter(LabResult.test_name.ilike(f"%{test_name}%"))
            if start_date:
                query = query.filter(LabResult.test_date >= start_date)
            if end_date:
                query = query.filter(LabResult.test_date <= end_date)
            
            return query.order_by(LabResult.test_date.desc()).all()
        finally:
            session.close()
    
    # ========== MEDICATION OPERATIONS ==========
    
    def save_medication(self, user_id, document_id, med_name, dosage=None, 
                       frequency=None, start_date=None, duration=None, doctor=None):
        """Save medication record"""
        session = self.get_session()
        try:
            medication = Medication(
                user_id=user_id,
                document_id=document_id,
                medication_name=med_name,
                dosage=dosage,
                frequency=frequency,
                start_date=start_date,
                duration=duration,
                prescribing_doctor=doctor,
                active=True
            )
            session.add(medication)
            session.commit()
            session.refresh(medication)
            return medication
        except Exception as e:
            session.rollback()
            print(f"Error saving medication: {e}")
            return None
        finally:
            session.close()
    
    def get_active_medications(self, user_id):
        """Get all active medications for user"""
        session = self.get_session()
        try:
            return session.query(Medication).filter(
                Medication.user_id == user_id,
                Medication.active == True
            ).all()
        finally:
            session.close()
    
    # ========== VITAL SIGNS OPERATIONS ==========
    
    def save_vital_signs(self, user_id, **kwargs):
        """Save vital signs measurement"""
        session = self.get_session()
        try:
            vital = VitalSign(user_id=user_id, **kwargs)
            session.add(vital)
            session.commit()
            session.refresh(vital)
            return vital
        except Exception as e:
            session.rollback()
            print(f"Error saving vital signs: {e}")
            return None
        finally:
            session.close()
    
    def get_vital_signs_history(self, user_id, days=30):
        """Get vital signs history for specified days"""
        session = self.get_session()
        try:
            from datetime import timedelta
            cutoff_date = datetime.utcnow() - timedelta(days=days)
            
            return session.query(VitalSign).filter(
                VitalSign.user_id == user_id,
                VitalSign.measurement_date >= cutoff_date
            ).order_by(VitalSign.measurement_date.desc()).all()
        finally:
            session.close()
    
    # ========== ALERT OPERATIONS ==========
    
    def create_alert(self, user_id, alert_type, severity, title, message, 
                    related_test_id=None, related_medication_id=None):
        """Create new health alert"""
        session = self.get_session()
        try:
            alert = Alert(
                user_id=user_id,
                alert_type=alert_type,
                severity=severity,
                title=title,
                message=message,
                related_test_id=related_test_id,
                related_medication_id=related_medication_id
            )
            session.add(alert)
            session.commit()
            session.refresh(alert)
            return alert
        except Exception as e:
            session.rollback()
            print(f"Error creating alert: {e}")
            return None
        finally:
            session.close()
    
    def get_unacknowledged_alerts(self, user_id):
        """Get all unacknowledged alerts for user"""
        session = self.get_session()
        try:
            return session.query(Alert).filter(
                Alert.user_id == user_id,
                Alert.acknowledged == False
            ).order_by(Alert.alert_date.desc()).all()
        finally:
            session.close()
    
    def acknowledge_alert(self, alert_id):
        """Mark alert as acknowledged"""
        session = self.get_session()
        try:
            alert = session.query(Alert).filter(Alert.id == alert_id).first()
            if alert:
                alert.acknowledged = True
                alert.acknowledged_date = datetime.utcnow()
                session.commit()
                return True
            return False
        finally:
            session.close()
    
    # ========== STATISTICS ==========
    
    def get_user_stats(self, user_id):
        """Get user statistics"""
        session = self.get_session()
        try:
            stats = {
                'total_documents': session.query(Document).filter(Document.user_id == user_id).count(),
                'total_lab_results': session.query(LabResult).filter(LabResult.user_id == user_id).count(),
                'active_medications': session.query(Medication).filter(
                    Medication.user_id == user_id,
                    Medication.active == True
                ).count(),
                'unread_alerts': session.query(Alert).filter(
                    Alert.user_id == user_id,
                    Alert.acknowledged == False
                ).count()
            }
            return stats
        finally:
            session.close()

# Initialize database manager
db_manager = DatabaseManager()

# Initialize database on import
try:
    db_manager.init_db()
except Exception as e:
    print(f"Warning: Could not initialize database: {e}")