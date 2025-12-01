import random
from sqlalchemy.orm import Session
from . import models, crud


class DistributionService:
    def __init__(self, db: Session):
        self.db = db

    def register_contact(self, external_id: str, source_name: str, message: str = None):
        """Основной метод: регистрация обращения с распределением"""

        # 1. Найти или создать лида
        lead = crud.get_lead_by_external_id(self.db, external_id)
        if not lead:
            lead = crud.create_lead(self.db, external_id)

        # 2. Найти источник
        source = crud.get_source_by_name(self.db, source_name)
        if not source:
            raise ValueError(f"Источник '{source_name}' не найден")

        # 3. Найти доступных операторов для этого источника
        available_operators = self._get_available_operators(source.id)

        # 4. Выбрать оператора по весам
        operator = None
        if available_operators:
            operator = self._select_operator_by_weight(available_operators)

        # 5. Создать обращение
        contact = crud.create_contact(
            self.db,
            lead_id=lead.id,
            source_id=source.id,
            operator_id=operator.id if operator else None,
            message=message
        )

        # 6. Обновить нагрузку оператора
        if operator:
            operator.current_load += 1
            self.db.commit()
            self.db.refresh(operator)

        return contact, operator

    def _get_available_operators(self, source_id: int):
        """Получить доступных операторов для источника"""
        # Получаем все распределения для этого источника
        distributions = self.db.query(models.Distribution).filter(
            models.Distribution.source_id == source_id
        ).all()

        available = []
        for dist in distributions:
            operator = dist.operator

            # Проверяем условия:
            # 1. Оператор активен
            # 2. Не превышен лимит нагрузки
            if operator.is_active and operator.current_load < operator.max_load:
                available.append((operator, dist.weight))

        return available

    def _select_operator_by_weight(self, operators_with_weights):
        """Выбор оператора с учетом весов (вероятностный)"""
        if not operators_with_weights:
            return None

        operators, weights = zip(*operators_with_weights)

        # Вероятность выбора = вес / сумма всех весов
        total_weight = sum(weights)
        if total_weight == 0:
            return None

        # Выбираем случайного оператора с учетом весов
        chosen = random.choices(operators, weights=weights, k=1)
        return chosen[0] if chosen else None