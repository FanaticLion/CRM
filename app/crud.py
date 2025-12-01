from sqlalchemy.orm import Session
from . import models
from .schemas import LeadBase

def get_lead_by_external_id(db: Session, external_id: str):
    """Найти лида по external_id"""
    return db.query(models.Lead).filter(
        models.Lead.external_id == external_id
    ).first()

def create_lead(db: Session, external_id: str):
    """Создать нового лида"""
    lead = models.Lead(external_id=external_id)
    db.add(lead)
    db.commit()
    db.refresh(lead)
    return lead

def get_source_by_name(db: Session, name: str):
    """Найти источник по имени"""
    return db.query(models.Source).filter(
        models.Source.name == name
    ).first()

def create_contact(db: Session, lead_id: int, source_id: int, operator_id: int = None, message: str = None):
    """Создать обращение (контакт)"""
    contact = models.Contact(
        lead_id=lead_id,
        source_id=source_id,
        operator_id=operator_id,
        message=message
    )
    db.add(contact)
    db.commit()
    db.refresh(contact)
    return contact