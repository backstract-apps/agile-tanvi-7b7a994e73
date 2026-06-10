from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class ParkingLots(Base):
    __tablename__ = "parking_lots"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    address = Column(String, nullable=True)
    total_spaces = Column(Integer, nullable=True)
    status = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ParkingSessions(Base):
    __tablename__ = "parking_sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    lot_id = Column(Integer)
    space_id = Column(Integer)
    license_plate = Column(String)
    entry_time_dt = Column(DateTime, server_default=text_sql("now()"))
    exit_time_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    duration_minutes = Column(Integer, nullable=True)
    fee_charged = Column(Float, nullable=True)
    payment_status = Column(String)
    payment_method = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ParkingSpaces(Base):
    __tablename__ = "parking_spaces"

    id = Column(Integer, primary_key=True, autoincrement=True)
    lot_id = Column(Integer)
    space_number = Column(String)
    type = Column(String)
    status = Column(String)
    floor_level = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Permits(Base):
    __tablename__ = "permits"

    id = Column(Integer, primary_key=True, autoincrement=True)
    lot_id = Column(Integer)
    license_plate = Column(String)
    holder_name = Column(String)
    holder_email = Column(String, nullable=True)
    space_id = Column(Integer, nullable=True)
    start_date_dt = Column(DateTime, server_default=text_sql("now()"))
    end_date_dt = Column(DateTime, server_default=text_sql("now()"))
    status = Column(String)
    fee_paid = Column(Float, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class RateRules(Base):
    __tablename__ = "rate_rules"

    id = Column(Integer, primary_key=True, autoincrement=True)
    lot_id = Column(Integer)
    name = Column(String)
    rate_type = Column(String)
    amount = Column(Float)
    currency = Column(String)
    applies_from_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    applies_to_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    is_peak_rate = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Staff(Base):
    __tablename__ = "staff"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    lot_id = Column(Integer, nullable=True)
    role = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    is_active = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


