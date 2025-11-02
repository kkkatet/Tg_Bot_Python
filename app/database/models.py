from sqlalchemy import Column, Integer, String, BigInteger, ForeignKey, Date, Time, Boolean
from sqlalchemy.orm import declarative_base, relationship, Mapped, mapped_column 
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession, AsyncAttrs
from datetime import date, time


Base = declarative_base(cls=AsyncAttrs)

engine = create_async_engine(url='sqlite+aiosqlite:///db.sqlite3')
async_session = async_sessionmaker(engine, expire_on_commit=False)

class User(Base):
    __tablename__ = 'users'

    id: Mapped[int] = mapped_column(primary_key=True)
    tg_id: Mapped[int] = mapped_column(BigInteger, unique=True, index=True)

    tasks: Mapped[list["Task"]] = relationship(back_populates="user")
    notes: Mapped[list["Note"]] = relationship(back_populates="user")

    def __repr__(self):
        return f"<User(id={self.id}, tg_id={self.tg_id})>"


class Task(Base):
    __tablename__ = 'tasks'

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id'))
    name: Mapped[str] = mapped_column(String(25))
    date: Mapped[date] = mapped_column(Date)
    time_start: Mapped[time] = mapped_column(Time) 
    time_over: Mapped[time] = mapped_column(Time)
    description: Mapped[str] = mapped_column(String(350), nullable=True)
    completed: Mapped[bool] = mapped_column(Boolean, default=False)

    user: Mapped["User"] = relationship(back_populates="tasks")

    def __repr__(self):
        return (f"<Task(id={self.id}, name='{self.name}', date={self.date}, "
                f"time_start={self.time_start}, completed={self.completed})>")


class Note(Base):
    __tablename__ = 'notes'

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id'))
    name: Mapped[str] = mapped_column(String(25))
    description: Mapped[str] = mapped_column(String(350), nullable=True)

    user: Mapped["User"] = relationship(back_populates="notes")

    def __repr__(self):
        return f"<Note(id={self.id}, name='{self.name}')>"