from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_parking_sessions(
    request: Request,
    db: Session,
):

    query = db.query(models.ParkingSessions)

    parking_sessions_all = query.all()
    parking_sessions_all = (
        [new_data.to_dict() for new_data in parking_sessions_all]
        if parking_sessions_all
        else parking_sessions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"parking_sessions_all": parking_sessions_all},
    }
    return res


async def get_staff(
    request: Request,
    db: Session,
):

    query = db.query(models.Staff)

    staff_all = query.all()
    staff_all = (
        [new_data.to_dict() for new_data in staff_all] if staff_all else staff_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"staff_all": staff_all},
    }
    return res


async def get_staff_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Staff)
    query = query.filter(and_(models.Staff.id == id))

    staff_one = query.first()

    staff_one = (
        (staff_one.to_dict() if hasattr(staff_one, "to_dict") else vars(staff_one))
        if staff_one
        else staff_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"staff_one": staff_one},
    }
    return res


async def post_staff(
    request: Request,
    db: Session,
    raw_data: schemas.PostStaff,
):
    user_id: Union[int, float] = raw_data.user_id
    lot_id: Union[int, float] = raw_data.lot_id
    role: str = raw_data.role
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "role": role,
        "lot_id": lot_id,
        "user_id": user_id,
        "created_at_dt": created_at_dt,
    }
    new_staff = models.Staff(**record_to_be_added)
    db.add(new_staff)
    db.commit()
    db.refresh(new_staff)
    staff_inserted_record = new_staff.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"staff_inserted_record": staff_inserted_record},
    }
    return res


async def get_permits(
    request: Request,
    db: Session,
):

    query = db.query(models.Permits)

    permits_all = query.all()
    permits_all = (
        [new_data.to_dict() for new_data in permits_all] if permits_all else permits_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"permits_all": permits_all},
    }
    return res


async def get_parking_spaces(
    request: Request,
    db: Session,
):

    query = db.query(models.ParkingSpaces)

    parking_spaces_all = query.all()
    parking_spaces_all = (
        [new_data.to_dict() for new_data in parking_spaces_all]
        if parking_spaces_all
        else parking_spaces_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"parking_spaces_all": parking_spaces_all},
    }
    return res


async def get_rate_rules(
    request: Request,
    db: Session,
):

    query = db.query(models.RateRules)

    rate_rules_all = query.all()
    rate_rules_all = (
        [new_data.to_dict() for new_data in rate_rules_all]
        if rate_rules_all
        else rate_rules_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rate_rules_all": rate_rules_all},
    }
    return res


async def get_rate_rules_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RateRules)
    query = query.filter(and_(models.RateRules.id == id))

    rate_rules_one = query.first()

    rate_rules_one = (
        (
            rate_rules_one.to_dict()
            if hasattr(rate_rules_one, "to_dict")
            else vars(rate_rules_one)
        )
        if rate_rules_one
        else rate_rules_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rate_rules_one": rate_rules_one},
    }
    return res


async def post_rate_rules(
    request: Request,
    db: Session,
    raw_data: schemas.PostRateRules,
):
    lot_id: Union[int, float] = raw_data.lot_id
    name: str = raw_data.name
    rate_type: str = raw_data.rate_type
    amount: float = raw_data.amount
    currency: str = raw_data.currency
    applies_from_dt: str = convert_to_datetime(raw_data.applies_from_dt)
    applies_to_dt: str = convert_to_datetime(raw_data.applies_to_dt)
    is_peak_rate: Union[int, float] = raw_data.is_peak_rate
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "amount": amount,
        "lot_id": lot_id,
        "currency": currency,
        "rate_type": rate_type,
        "is_peak_rate": is_peak_rate,
        "applies_to_dt": applies_to_dt,
        "created_at_dt": created_at_dt,
        "applies_from_dt": applies_from_dt,
    }
    new_rate_rules = models.RateRules(**record_to_be_added)
    db.add(new_rate_rules)
    db.commit()
    db.refresh(new_rate_rules)
    rate_rules_inserted_record = new_rate_rules.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rate_rules_inserted_record": rate_rules_inserted_record},
    }
    return res


async def put_rate_rules_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRateRulesId,
):
    id: str = raw_data.id
    lot_id: Union[int, float] = raw_data.lot_id
    name: str = raw_data.name
    rate_type: str = raw_data.rate_type
    amount: float = raw_data.amount
    currency: str = raw_data.currency
    applies_from_dt: str = convert_to_datetime(raw_data.applies_from_dt)
    applies_to_dt: str = convert_to_datetime(raw_data.applies_to_dt)
    is_peak_rate: Union[int, float] = raw_data.is_peak_rate
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.RateRules)
    query = query.filter(and_(models.RateRules.id == id))
    rate_rules_edited_record = query.first()

    if rate_rules_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "amount": amount,
            "lot_id": lot_id,
            "currency": currency,
            "rate_type": rate_type,
            "is_peak_rate": is_peak_rate,
            "applies_to_dt": applies_to_dt,
            "created_at_dt": created_at_dt,
            "applies_from_dt": applies_from_dt,
        }.items():
            setattr(rate_rules_edited_record, key, value)

        db.commit()

        db.refresh(rate_rules_edited_record)

        rate_rules_edited_record = (
            rate_rules_edited_record.to_dict()
            if hasattr(rate_rules_edited_record, "to_dict")
            else vars(rate_rules_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rate_rules_edited_record": rate_rules_edited_record},
    }
    return res


async def get_parking_lots(
    request: Request,
    db: Session,
):

    query = db.query(models.ParkingLots)

    parking_lots_all = query.all()
    parking_lots_all = (
        [new_data.to_dict() for new_data in parking_lots_all]
        if parking_lots_all
        else parking_lots_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"parking_lots_all": parking_lots_all},
    }
    return res


async def get_parking_lots_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ParkingLots)
    query = query.filter(and_(models.ParkingLots.id == id))

    parking_lots_one = query.first()

    parking_lots_one = (
        (
            parking_lots_one.to_dict()
            if hasattr(parking_lots_one, "to_dict")
            else vars(parking_lots_one)
        )
        if parking_lots_one
        else parking_lots_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"parking_lots_one": parking_lots_one},
    }
    return res


async def post_parking_lots(
    request: Request,
    db: Session,
    raw_data: schemas.PostParkingLots,
):
    name: str = raw_data.name
    address: str = raw_data.address
    total_spaces: Union[int, float] = raw_data.total_spaces
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "status": status,
        "address": address,
        "total_spaces": total_spaces,
        "created_at_dt": created_at_dt,
    }
    new_parking_lots = models.ParkingLots(**record_to_be_added)
    db.add(new_parking_lots)
    db.commit()
    db.refresh(new_parking_lots)
    parking_lots_inserted_record = new_parking_lots.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"parking_lots_inserted_record": parking_lots_inserted_record},
    }
    return res


async def put_parking_lots_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutParkingLotsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    address: str = raw_data.address
    total_spaces: Union[int, float] = raw_data.total_spaces
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ParkingLots)
    query = query.filter(and_(models.ParkingLots.id == id))
    parking_lots_edited_record = query.first()

    if parking_lots_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "status": status,
            "address": address,
            "total_spaces": total_spaces,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(parking_lots_edited_record, key, value)

        db.commit()

        db.refresh(parking_lots_edited_record)

        parking_lots_edited_record = (
            parking_lots_edited_record.to_dict()
            if hasattr(parking_lots_edited_record, "to_dict")
            else vars(parking_lots_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"parking_lots_edited_record": parking_lots_edited_record},
    }
    return res


async def get_permits_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Permits)
    query = query.filter(and_(models.Permits.id == id))

    permits_one = query.first()

    permits_one = (
        (
            permits_one.to_dict()
            if hasattr(permits_one, "to_dict")
            else vars(permits_one)
        )
        if permits_one
        else permits_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"permits_one": permits_one},
    }
    return res


async def post_permits(
    request: Request,
    db: Session,
    raw_data: schemas.PostPermits,
):
    lot_id: Union[int, float] = raw_data.lot_id
    license_plate: str = raw_data.license_plate
    holder_name: str = raw_data.holder_name
    holder_email: str = raw_data.holder_email
    space_id: Union[int, float] = raw_data.space_id
    start_date_dt: str = convert_to_datetime(raw_data.start_date_dt)
    end_date_dt: str = convert_to_datetime(raw_data.end_date_dt)
    status: str = raw_data.status
    fee_paid: float = raw_data.fee_paid
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "lot_id": lot_id,
        "status": status,
        "fee_paid": fee_paid,
        "space_id": space_id,
        "end_date_dt": end_date_dt,
        "holder_name": holder_name,
        "holder_email": holder_email,
        "created_at_dt": created_at_dt,
        "license_plate": license_plate,
        "start_date_dt": start_date_dt,
    }
    new_permits = models.Permits(**record_to_be_added)
    db.add(new_permits)
    db.commit()
    db.refresh(new_permits)
    permits_inserted_record = new_permits.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"permits_inserted_record": permits_inserted_record},
    }
    return res


async def put_permits_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPermitsId,
):
    id: str = raw_data.id
    lot_id: Union[int, float] = raw_data.lot_id
    license_plate: str = raw_data.license_plate
    holder_name: str = raw_data.holder_name
    holder_email: str = raw_data.holder_email
    space_id: Union[int, float] = raw_data.space_id
    start_date_dt: str = convert_to_datetime(raw_data.start_date_dt)
    end_date_dt: str = convert_to_datetime(raw_data.end_date_dt)
    status: str = raw_data.status
    fee_paid: float = raw_data.fee_paid
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Permits)
    query = query.filter(and_(models.Permits.id == id))
    permits_edited_record = query.first()

    if permits_edited_record:
        for key, value in {
            "id": id,
            "lot_id": lot_id,
            "status": status,
            "fee_paid": fee_paid,
            "space_id": space_id,
            "end_date_dt": end_date_dt,
            "holder_name": holder_name,
            "holder_email": holder_email,
            "created_at_dt": created_at_dt,
            "license_plate": license_plate,
            "start_date_dt": start_date_dt,
        }.items():
            setattr(permits_edited_record, key, value)

        db.commit()

        db.refresh(permits_edited_record)

        permits_edited_record = (
            permits_edited_record.to_dict()
            if hasattr(permits_edited_record, "to_dict")
            else vars(permits_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"permits_edited_record": permits_edited_record},
    }
    return res


async def get_parking_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ParkingSessions)
    query = query.filter(and_(models.ParkingSessions.id == id))

    parking_sessions_one = query.first()

    parking_sessions_one = (
        (
            parking_sessions_one.to_dict()
            if hasattr(parking_sessions_one, "to_dict")
            else vars(parking_sessions_one)
        )
        if parking_sessions_one
        else parking_sessions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"parking_sessions_one": parking_sessions_one},
    }
    return res


async def post_parking_sessions(
    request: Request,
    db: Session,
    raw_data: schemas.PostParkingSessions,
):
    lot_id: Union[int, float] = raw_data.lot_id
    space_id: Union[int, float] = raw_data.space_id
    license_plate: str = raw_data.license_plate
    entry_time_dt: str = convert_to_datetime(raw_data.entry_time_dt)
    exit_time_dt: str = convert_to_datetime(raw_data.exit_time_dt)
    duration_minutes: Union[int, float] = raw_data.duration_minutes
    fee_charged: float = raw_data.fee_charged
    payment_status: str = raw_data.payment_status
    payment_method: str = raw_data.payment_method
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "lot_id": lot_id,
        "space_id": space_id,
        "fee_charged": fee_charged,
        "exit_time_dt": exit_time_dt,
        "created_at_dt": created_at_dt,
        "entry_time_dt": entry_time_dt,
        "license_plate": license_plate,
        "payment_method": payment_method,
        "payment_status": payment_status,
        "duration_minutes": duration_minutes,
    }
    new_parking_sessions = models.ParkingSessions(**record_to_be_added)
    db.add(new_parking_sessions)
    db.commit()
    db.refresh(new_parking_sessions)
    parking_sessions_inserted_record = new_parking_sessions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"parking_sessions_inserted_record": parking_sessions_inserted_record},
    }
    return res


async def put_parking_sessions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutParkingSessionsId,
):
    id: str = raw_data.id
    lot_id: Union[int, float] = raw_data.lot_id
    space_id: Union[int, float] = raw_data.space_id
    license_plate: str = raw_data.license_plate
    entry_time_dt: str = convert_to_datetime(raw_data.entry_time_dt)
    exit_time_dt: str = convert_to_datetime(raw_data.exit_time_dt)
    duration_minutes: Union[int, float] = raw_data.duration_minutes
    fee_charged: float = raw_data.fee_charged
    payment_status: str = raw_data.payment_status
    payment_method: str = raw_data.payment_method
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ParkingSessions)
    query = query.filter(and_(models.ParkingSessions.id == id))
    parking_sessions_edited_record = query.first()

    if parking_sessions_edited_record:
        for key, value in {
            "id": id,
            "lot_id": lot_id,
            "space_id": space_id,
            "fee_charged": fee_charged,
            "exit_time_dt": exit_time_dt,
            "created_at_dt": created_at_dt,
            "entry_time_dt": entry_time_dt,
            "license_plate": license_plate,
            "payment_method": payment_method,
            "payment_status": payment_status,
            "duration_minutes": duration_minutes,
        }.items():
            setattr(parking_sessions_edited_record, key, value)

        db.commit()

        db.refresh(parking_sessions_edited_record)

        parking_sessions_edited_record = (
            parking_sessions_edited_record.to_dict()
            if hasattr(parking_sessions_edited_record, "to_dict")
            else vars(parking_sessions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"parking_sessions_edited_record": parking_sessions_edited_record},
    }
    return res


async def delete_parking_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ParkingSessions)
    query = query.filter(and_(models.ParkingSessions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        parking_sessions_deleted = record_to_delete.to_dict()
    else:
        parking_sessions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"parking_sessions_deleted": parking_sessions_deleted},
    }
    return res


async def get_parking_spaces_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ParkingSpaces)
    query = query.filter(and_(models.ParkingSpaces.id == id))

    parking_spaces_one = query.first()

    parking_spaces_one = (
        (
            parking_spaces_one.to_dict()
            if hasattr(parking_spaces_one, "to_dict")
            else vars(parking_spaces_one)
        )
        if parking_spaces_one
        else parking_spaces_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"parking_spaces_one": parking_spaces_one},
    }
    return res


async def post_parking_spaces(
    request: Request,
    db: Session,
    raw_data: schemas.PostParkingSpaces,
):
    lot_id: Union[int, float] = raw_data.lot_id
    space_number: str = raw_data.space_number
    type: str = raw_data.type
    status: str = raw_data.status
    floor_level: Union[int, float] = raw_data.floor_level
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "type": type,
        "lot_id": lot_id,
        "status": status,
        "floor_level": floor_level,
        "space_number": space_number,
        "created_at_dt": created_at_dt,
    }
    new_parking_spaces = models.ParkingSpaces(**record_to_be_added)
    db.add(new_parking_spaces)
    db.commit()
    db.refresh(new_parking_spaces)
    parking_spaces_inserted_record = new_parking_spaces.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"parking_spaces_inserted_record": parking_spaces_inserted_record},
    }
    return res


async def put_parking_spaces_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutParkingSpacesId,
):
    id: str = raw_data.id
    lot_id: Union[int, float] = raw_data.lot_id
    space_number: str = raw_data.space_number
    type: str = raw_data.type
    status: str = raw_data.status
    floor_level: Union[int, float] = raw_data.floor_level
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ParkingSpaces)
    query = query.filter(and_(models.ParkingSpaces.id == id))
    parking_spaces_edited_record = query.first()

    if parking_spaces_edited_record:
        for key, value in {
            "id": id,
            "type": type,
            "lot_id": lot_id,
            "status": status,
            "floor_level": floor_level,
            "space_number": space_number,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(parking_spaces_edited_record, key, value)

        db.commit()

        db.refresh(parking_spaces_edited_record)

        parking_spaces_edited_record = (
            parking_spaces_edited_record.to_dict()
            if hasattr(parking_spaces_edited_record, "to_dict")
            else vars(parking_spaces_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"parking_spaces_edited_record": parking_spaces_edited_record},
    }
    return res


async def delete_parking_spaces_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ParkingSpaces)
    query = query.filter(and_(models.ParkingSpaces.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        parking_spaces_deleted = record_to_delete.to_dict()
    else:
        parking_spaces_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"parking_spaces_deleted": parking_spaces_deleted},
    }
    return res


async def put_staff_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStaffId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    lot_id: Union[int, float] = raw_data.lot_id
    role: str = raw_data.role
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Staff)
    query = query.filter(and_(models.Staff.id == id))
    staff_edited_record = query.first()

    if staff_edited_record:
        for key, value in {
            "id": id,
            "role": role,
            "lot_id": lot_id,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(staff_edited_record, key, value)

        db.commit()

        db.refresh(staff_edited_record)

        staff_edited_record = (
            staff_edited_record.to_dict()
            if hasattr(staff_edited_record, "to_dict")
            else vars(staff_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"staff_edited_record": staff_edited_record},
    }
    return res


async def delete_staff_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Staff)
    query = query.filter(and_(models.Staff.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        staff_deleted = record_to_delete.to_dict()
    else:
        staff_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"staff_deleted": staff_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """xNiLXoSTz4ogwYfkW__hizqBvEYKbIavalBSO_pPDSw="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def delete_permits_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Permits)
    query = query.filter(and_(models.Permits.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        permits_deleted = record_to_delete.to_dict()
    else:
        permits_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"permits_deleted": permits_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJzaGl2YW0uc3JpdmFzdGF2YSswMDAwMUBub3Zvc3RhY2suY29tIiwgInVzZXJfaWQiOiAiZDZjMzU5NmY0Nzc3NDZkZTliZTRiNmY0ODljYTlmNWQiLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjEwMSIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAiZDZjMzU5NmY0Nzc3NDZkZTliZTRiNmY0ODljYTlmNWQiLCAic2lnbnVwX3F1ZXN0aW9uIjogMywgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODE2NzE4NzksICJleHBpcnlfdGltZSI6IDE3ODE2NzE4Nzl9q1tJg81tWt4eakwwj9lL-45_8tsMuMEt3nDgawg9oPafMfXkftqJs5BO6dKkI7pmDiTOoK8Z6yUS12hTQchzCw",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://api.beemerbenzbentley.site/sigma/api/v1/sso/auth/google/login?collection_id=coll_0098ce8c16c94813af9962dec08a0f65",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def delete_parking_lots_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ParkingLots)
    query = query.filter(and_(models.ParkingLots.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        parking_lots_deleted = record_to_delete.to_dict()
    else:
        parking_lots_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"parking_lots_deleted": parking_lots_deleted},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def delete_rate_rules_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RateRules)
    query = query.filter(and_(models.RateRules.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        rate_rules_deleted = record_to_delete.to_dict()
    else:
        rate_rules_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rate_rules_deleted": rate_rules_deleted},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "is_active": is_active,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "is_active": is_active,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """xNiLXoSTz4ogwYfkW__hizqBvEYKbIavalBSO_pPDSw="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """xNiLXoSTz4ogwYfkW__hizqBvEYKbIavalBSO_pPDSw=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
