from sqlalchemy import select, and_
from sqlalchemy.exc import IntegrityError
from bot.database.models import User
from bot.database.repositories.base import BaseRepository
from bot.database.model_base import UserBase
import logging
from datetime import datetime, timedelta


class UserRepository(BaseRepository):
    def __init__(self):
        super().__init__(User)

    async def update_status(self, user_id: int, status: str):
        stmt = select(self.model).where(self.model.user_id == user_id)
        result = await self.session.execute(stmt)
        user: User = result.scalar()
        if user:
            user.status = status
            await self.commit()
        else:
            print('нет такого пользователя нельзя обговить статус')

    async def get_user_who_with_pay(self, time: datetime) -> list[User]:
        stmt = select(self.model).where(and_(
            self.model.last_pay >= time,
            self.model.last_pay - timedelta(days=5) <= time,
        ))
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def get_user_without_pay(self, time: datetime) -> list[User]:
        stmt = select(self.model).where(self.model.last_pay <= time)
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def update_last_pay(self, user_id: int, time: datetime, status: str = 'активен'):
        stmt = select(self.model).where(self.model.user_id == user_id)
        result = await self.session.execute(stmt)
        user: User = result.scalar()
        if user:
            flag = True
            if user.last_pay is None:
                user.last_pay = time
                flag = False
            elif user.last_pay <= datetime.now():
                user.last_pay = time
            else:
                user.last_pay = user.last_pay + timedelta(days=30)

            user.status = status

            data = {
                "last_pay": user.last_pay,
                "status": user.status
            }

            await self.session.commit()
            return (flag, data)
        else:
            print('нет такого пользователя')
            return None

    async def add_user(self, user: UserBase, status: str = 'заблокирован') -> dict[str, str] | None:
        db_user = User(
            user.user_id,
            user.username,
            status
        )

        try:
            self.session.add(db_user)
            await self.session.flush()
            data = {
                "create": str(db_user.created_at),
                "last_pay": str(db_user.last_pay)
            }
            await self.commit()
            return data
        except IntegrityError:
            await self.session.rollback()
            logging.info('Такой пользователесь уже существует')
            exist_user = await self.get_by_telegram_id(user.user_id)
            if exist_user:
                data = {
                "create": str(exist_user.created_at),
                "last_pay": str(exist_user.last_pay)
                }
                return data

    async def get_by_telegram_id(self, telegram_id: int):
        stmt = select(self.model).filter_by(user_id=telegram_id)
        result = await self.session.execute(stmt)
        return result.scalars().first()

    async def get_by_username(self, username: str):
        stmt = select(self.model).filter(self.model.username.ilike(username))
        result = await self.session.execute(stmt)
        return result.scalars().first()