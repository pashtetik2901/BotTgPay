from sqlalchemy import select, and_
from sqlalchemy.exc import IntegrityError
from bot.database.models import User, Dispatchers
from bot.database.repositories.base import BaseRepository
import logging
from datetime import datetime, timedelta


class DispatcherRepository(BaseRepository):
    def __init__(self):
        super().__init__(Dispatchers)

    async def get_dispatcher(self, username: str):
        stmt = select(self.model).where(self.model.username == username)
        result = await self.session.execute(stmt)
        disp = result.scalar()
        if disp is None:
            return False
        return True

    async def add_disp(self, username: str):
        disp = Dispatchers(username)
        try:
            self.session.add(disp)
            await self.session.commit()
        except IntegrityError:
            logging.info('Такой диспетчер уже существует')

    async def delete_disp(self, useraname: str):
        stmt = select(self.model).where(self.model.username == useraname)
        result = await self.session.execute(stmt)
        disp = result.scalar()
        if disp:
            await self.session.delete(disp)
            await self.commit()
        else:
            logging.info('Нет такого диспетчера, нельзя удалить')

    