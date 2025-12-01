from pydantic import BaseModel
from datetime import datetime
from typing import Optional


# Оператор
class OperatorBase(BaseModel):
    name: str
    is_active: bool = True
    max_load: int = 10


class OperatorCreate(OperatorBase):
    pass


class OperatorResponse(OperatorBase):
    id: int
    current_load: int

    class Config:
        from_attributes = True


# Источник
class SourceBase(BaseModel):
    name: str
    description: Optional[str] = None


class SourceCreate(SourceBase):
    pass


class SourceResponse(SourceBase):
    id: int

    class Config:
        from_attributes = True


# Лид
class LeadBase(BaseModel):
    external_id: str  # телефон или email
    name: Optional[str] = None


class LeadResponse(LeadBase):
    id: int

    class Config:
        from_attributes = True


# Обращение (контакт)
class ContactBase(BaseModel):
    external_id: str
    source_name: str
    message: Optional[str] = None


class ContactCreate(ContactBase):
    pass


class ContactResponse(BaseModel):
    contact_id: int
    lead_id: int
    operator_assigned: Optional[str] = None
    operator_id: Optional[int] = None
    message: str


class ContactDetail(BaseModel):
    id: int
    lead_id: int
    source_id: int
    operator_id: Optional[int] = None
    message: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


# Распределение
class DistributionBase(BaseModel):
    operator_id: int
    source_id: int
    weight: int = 1


class DistributionCreate(DistributionBase):
    pass


class DistributionResponse(DistributionBase):
    id: int

    class Config:
        from_attributes = True

# Для статистики
class OperatorStats(BaseModel):
    operator_id: int
    operator_name: str
    is_active: bool
    max_load: int
    current_load: int
    contacts_assigned: int
    load_percentage: float

class SourceStats(BaseModel):
    source_id: int
    source_name: str
    total_contacts: int