from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from . import models, schemas, services, database
from .database import engine
from typing import List

# Создаём таблицы в БД
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Lead Distribution CRM",
    description="Мини-CRM для распределения лидов между операторами",
    version="1.0.0"
)


# Dependency для получения сессии БД
def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/")
def read_root():
    return {"message": "Lead Distribution API is running", "docs": "/docs"}


# ==================== ОПЕРАТОРЫ ====================
@app.post("/operators/", response_model=schemas.OperatorResponse)
def create_operator(
        operator_data: schemas.OperatorCreate,
        db: Session = Depends(get_db)
):
    """Создать нового оператора"""
    operator = models.Operator(**operator_data.dict())
    db.add(operator)
    db.commit()
    db.refresh(operator)
    return operator


@app.get("/operators/", response_model=List[schemas.OperatorResponse])
def get_operators(db: Session = Depends(get_db)):
    """Получить список всех операторов"""
    return db.query(models.Operator).all()


@app.get("/operators/{operator_id}", response_model=schemas.OperatorResponse)
def get_operator(operator_id: int, db: Session = Depends(get_db)):
    """Получить оператора по ID"""
    operator = db.query(models.Operator).filter(models.Operator.id == operator_id).first()
    if not operator:
        raise HTTPException(status_code=404, detail="Operator not found")
    return operator


@app.put("/operators/{operator_id}", response_model=schemas.OperatorResponse)
def update_operator(
        operator_id: int,
        operator_data: schemas.OperatorCreate,
        db: Session = Depends(get_db)
):
    """Обновить данные оператора"""
    operator = db.query(models.Operator).filter(models.Operator.id == operator_id).first()
    if not operator:
        raise HTTPException(status_code=404, detail="Operator not found")

    for key, value in operator_data.dict().items():
        setattr(operator, key, value)

    db.commit()
    db.refresh(operator)
    return operator


# ==================== ИСТОЧНИКИ ====================
@app.post("/sources/", response_model=schemas.SourceResponse)
def create_source(
        source_data: schemas.SourceCreate,
        db: Session = Depends(get_db)
):
    """Создать новый источник"""
    source = models.Source(**source_data.dict())
    db.add(source)
    db.commit()
    db.refresh(source)
    return source


@app.get("/sources/", response_model=List[schemas.SourceResponse])
def get_sources(db: Session = Depends(get_db)):
    """Получить список всех источников"""
    return db.query(models.Source).all()


@app.get("/sources/{source_id}", response_model=schemas.SourceResponse)
def get_source(source_id: int, db: Session = Depends(get_db)):
    """Получить источник по ID"""
    source = db.query(models.Source).filter(models.Source.id == source_id).first()
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")
    return source


# ==================== РАСПРЕДЕЛЕНИЯ ====================
@app.post("/distributions/", response_model=schemas.DistributionResponse)
def create_distribution(
        distribution_data: schemas.DistributionCreate,
        db: Session = Depends(get_db)
):
    """Настроить распределение оператора на источник"""
    # Проверяем существование оператора и источника
    operator = db.query(models.Operator).filter(
        models.Operator.id == distribution_data.operator_id
    ).first()
    if not operator:
        raise HTTPException(status_code=404, detail="Operator not found")

    source = db.query(models.Source).filter(
        models.Source.id == distribution_data.source_id
    ).first()
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")

    distribution = models.Distribution(**distribution_data.dict())
    db.add(distribution)
    db.commit()
    db.refresh(distribution)
    return distribution


@app.get("/distributions/", response_model=List[schemas.DistributionResponse])
def get_distributions(db: Session = Depends(get_db)):
    """Получить список всех распределений"""
    return db.query(models.Distribution).all()


# ==================== КОНТАКТЫ (ОСНОВНАЯ ЛОГИКА) ====================
@app.post("/contacts/", response_model=schemas.ContactResponse)
def create_contact(
        contact_data: schemas.ContactCreate,
        db: Session = Depends(get_db)
):
    """Регистрация нового обращения лида"""
    service = services.DistributionService(db)
    try:
        contact, operator = service.register_contact(
            external_id=contact_data.external_id,
            source_name=contact_data.source_name,
            message=contact_data.message
        )

        return {
            "contact_id": contact.id,
            "lead_id": contact.lead_id,
            "operator_assigned": operator.name if operator else None,
            "operator_id": operator.id if operator else None,
            "message": "Contact registered successfully"
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@app.get("/contacts/", response_model=List[schemas.ContactDetail])
def get_contacts(
        skip: int = 0,
        limit: int = 100,
        db: Session = Depends(get_db)
):
    """Получить список обращений"""
    contacts = db.query(models.Contact).offset(skip).limit(limit).all()
    return contacts


@app.get("/contacts/{contact_id}", response_model=schemas.ContactDetail)
def get_contact(contact_id: int, db: Session = Depends(get_db)):
    """Получить обращение по ID"""
    contact = db.query(models.Contact).filter(models.Contact.id == contact_id).first()
    if not contact:
        raise HTTPException(status_code=404, detail="Contact not found")
    return contact


# ==================== ЛИДЫ ====================
@app.get("/leads/", response_model=List[schemas.LeadResponse])
def get_leads(db: Session = Depends(get_db)):
    """Получить список всех лидов"""
    return db.query(models.Lead).all()


@app.get("/leads/{lead_id}", response_model=schemas.LeadResponse)
def get_lead(lead_id: int, db: Session = Depends(get_db)):
    """Получить лида по ID"""
    lead = db.query(models.Lead).filter(models.Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    return lead


@app.get("/leads/{lead_id}/contacts", response_model=List[schemas.ContactDetail])
def get_lead_contacts(lead_id: int, db: Session = Depends(get_db)):
    """Получить все обращения конкретного лида"""
    contacts = db.query(models.Contact).filter(models.Contact.lead_id == lead_id).all()
    if not contacts:
        raise HTTPException(status_code=404, detail="No contacts found for this lead")
    return contacts


# ==================== СТАТИСТИКА ====================
@app.get("/stats/operators")
def get_operator_stats(db: Session = Depends(get_db)):
    """Статистика по операторам (нагрузка, распределение)"""
    operators = db.query(models.Operator).all()
    stats = []

    for operator in operators:
        contacts_count = db.query(models.Contact).filter(
            models.Contact.operator_id == operator.id
        ).count()

        stats.append({
            "operator_id": operator.id,
            "operator_name": operator.name,
            "is_active": operator.is_active,
            "max_load": operator.max_load,
            "current_load": operator.current_load,
            "contacts_assigned": contacts_count,
            "load_percentage": (operator.current_load / operator.max_load * 100) if operator.max_load > 0 else 0
        })

    return stats


@app.get("/stats/sources")
def get_source_stats(db: Session = Depends(get_db)):
    """Статистика по источникам"""
    sources = db.query(models.Source).all()
    stats = []

    for source in sources:
        contacts_count = db.query(models.Contact).filter(
            models.Contact.source_id == source.id
        ).count()

        stats.append({
            "source_id": source.id,
            "source_name": source.name,
            "total_contacts": contacts_count
        })

    return stats