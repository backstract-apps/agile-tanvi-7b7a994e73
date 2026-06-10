from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class ParkingLots(BaseModel):
    name: str
    address: Optional[str]=None
    total_spaces: Optional[Union[int, float]]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadParkingLots(BaseModel):
    name: str
    address: Optional[str]=None
    total_spaces: Optional[Union[int, float]]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ParkingSessions(BaseModel):
    lot_id: int
    space_id: int
    license_plate: str
    entry_time_dt: Any
    exit_time_dt: Optional[Any]=None
    duration_minutes: Optional[Union[int, float]]=None
    fee_charged: Optional[float]=None
    payment_status: str
    payment_method: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadParkingSessions(BaseModel):
    lot_id: int
    space_id: int
    license_plate: str
    entry_time_dt: Any
    exit_time_dt: Optional[Any]=None
    duration_minutes: Optional[Union[int, float]]=None
    fee_charged: Optional[float]=None
    payment_status: str
    payment_method: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ParkingSpaces(BaseModel):
    lot_id: int
    space_number: str
    type: str
    status: str
    floor_level: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadParkingSpaces(BaseModel):
    lot_id: int
    space_number: str
    type: str
    status: str
    floor_level: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Permits(BaseModel):
    lot_id: int
    license_plate: str
    holder_name: str
    holder_email: Optional[str]=None
    space_id: Optional[Union[int, float]]=None
    start_date_dt: Any
    end_date_dt: Any
    status: str
    fee_paid: Optional[float]=None
    created_at_dt: Optional[Any]=None


class ReadPermits(BaseModel):
    lot_id: int
    license_plate: str
    holder_name: str
    holder_email: Optional[str]=None
    space_id: Optional[Union[int, float]]=None
    start_date_dt: Any
    end_date_dt: Any
    status: str
    fee_paid: Optional[float]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class RateRules(BaseModel):
    lot_id: int
    name: str
    rate_type: str
    amount: float
    currency: str
    applies_from_dt: Optional[Any]=None
    applies_to_dt: Optional[Any]=None
    is_peak_rate: int
    created_at_dt: Optional[Any]=None


class ReadRateRules(BaseModel):
    lot_id: int
    name: str
    rate_type: str
    amount: float
    currency: str
    applies_from_dt: Optional[Any]=None
    applies_to_dt: Optional[Any]=None
    is_peak_rate: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Staff(BaseModel):
    user_id: int
    lot_id: Optional[Union[int, float]]=None
    role: str
    created_at_dt: Optional[Any]=None


class ReadStaff(BaseModel):
    user_id: int
    lot_id: Optional[Union[int, float]]=None
    role: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    is_active: int
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    is_active: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostStaff(BaseModel):
    user_id: Union[int, float] = Field(...)
    lot_id: Optional[Union[int, float]]=None
    role: str = Field(..., max_length=50)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostRateRules(BaseModel):
    lot_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    rate_type: str = Field(..., max_length=20)
    amount: Any = Field(...)
    currency: str = Field(..., max_length=3)
    applies_from_dt: Optional[str]=None
    applies_to_dt: Optional[str]=None
    is_peak_rate: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutRateRulesId(BaseModel):
    id: str = Field(..., max_length=100)
    lot_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    rate_type: str = Field(..., max_length=20)
    amount: Any = Field(...)
    currency: str = Field(..., max_length=3)
    applies_from_dt: Optional[str]=None
    applies_to_dt: Optional[str]=None
    is_peak_rate: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostParkingLots(BaseModel):
    name: str = Field(..., max_length=100)
    address: Optional[str]=None
    total_spaces: Optional[Union[int, float]]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutParkingLotsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    address: Optional[str]=None
    total_spaces: Optional[Union[int, float]]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPermits(BaseModel):
    lot_id: Union[int, float] = Field(...)
    license_plate: str = Field(..., max_length=20)
    holder_name: str = Field(..., max_length=100)
    holder_email: Optional[str]=None
    space_id: Optional[Union[int, float]]=None
    start_date_dt: str = Field(..., max_length=100)
    end_date_dt: str = Field(..., max_length=100)
    status: str = Field(..., max_length=20)
    fee_paid: Optional[Any]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPermitsId(BaseModel):
    id: str = Field(..., max_length=100)
    lot_id: Union[int, float] = Field(...)
    license_plate: str = Field(..., max_length=20)
    holder_name: str = Field(..., max_length=100)
    holder_email: Optional[str]=None
    space_id: Optional[Union[int, float]]=None
    start_date_dt: str = Field(..., max_length=100)
    end_date_dt: str = Field(..., max_length=100)
    status: str = Field(..., max_length=20)
    fee_paid: Optional[Any]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostParkingSessions(BaseModel):
    lot_id: Union[int, float] = Field(...)
    space_id: Union[int, float] = Field(...)
    license_plate: str = Field(..., max_length=20)
    entry_time_dt: str = Field(..., max_length=100)
    exit_time_dt: Optional[str]=None
    duration_minutes: Optional[Union[int, float]]=None
    fee_charged: Optional[Any]=None
    payment_status: str = Field(..., max_length=20)
    payment_method: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutParkingSessionsId(BaseModel):
    id: str = Field(..., max_length=100)
    lot_id: Union[int, float] = Field(...)
    space_id: Union[int, float] = Field(...)
    license_plate: str = Field(..., max_length=20)
    entry_time_dt: str = Field(..., max_length=100)
    exit_time_dt: Optional[str]=None
    duration_minutes: Optional[Union[int, float]]=None
    fee_charged: Optional[Any]=None
    payment_status: str = Field(..., max_length=20)
    payment_method: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostParkingSpaces(BaseModel):
    lot_id: Union[int, float] = Field(...)
    space_number: str = Field(..., max_length=20)
    type: str = Field(..., max_length=20)
    status: str = Field(..., max_length=20)
    floor_level: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutParkingSpacesId(BaseModel):
    id: str = Field(..., max_length=100)
    lot_id: Union[int, float] = Field(...)
    space_number: str = Field(..., max_length=20)
    type: str = Field(..., max_length=20)
    status: str = Field(..., max_length=20)
    floor_level: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStaffId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    lot_id: Optional[Union[int, float]]=None
    role: str = Field(..., max_length=50)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetStaffIdQueryParams(BaseModel):
    """Query parameter validation for get_staff_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRateRulesIdQueryParams(BaseModel):
    """Query parameter validation for get_rate_rules_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetParkingLotsIdQueryParams(BaseModel):
    """Query parameter validation for get_parking_lots_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPermitsIdQueryParams(BaseModel):
    """Query parameter validation for get_permits_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetParkingSessionsIdQueryParams(BaseModel):
    """Query parameter validation for get_parking_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteParkingSessionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_parking_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetParkingSpacesIdQueryParams(BaseModel):
    """Query parameter validation for get_parking_spaces_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteParkingSpacesIdQueryParams(BaseModel):
    """Query parameter validation for delete_parking_spaces_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStaffIdQueryParams(BaseModel):
    """Query parameter validation for delete_staff_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePermitsIdQueryParams(BaseModel):
    """Query parameter validation for delete_permits_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteParkingLotsIdQueryParams(BaseModel):
    """Query parameter validation for delete_parking_lots_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRateRulesIdQueryParams(BaseModel):
    """Query parameter validation for delete_rate_rules_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
