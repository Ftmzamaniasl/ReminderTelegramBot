
from sqlalchemy import Column, Integer, String, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

Base = declarative_base()
engine = create_engine('sqlite:///reminders.db', echo=False, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)


class Reminder(Base):
    __tablename__ = 'reminders'

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, nullable=False)
    text = Column(String, nullable=False)
    time = Column(String, nullable=False)

    # ---------------------
    # متد ذخیره
    @staticmethod
    def create(user_id, text, time):
        session = SessionLocal()
        reminder = Reminder(user_id=user_id, text=text, time=time)
        session.add(reminder)
        session.commit()
        session.close()
        return reminder

    # ---------------------
    # متد خوندن بر اساس user_id
    @staticmethod
    def get_by_user(user_id):
        session = SessionLocal()
        reminders = session.query(Reminder).filter_by(user_id=user_id).all()
        session.close()
        return reminders


    @staticmethod
    def get_by_time(time):
        session = SessionLocal()
        reminders = session.query(Reminder).filter_by(time=time).all()
        session.close()
        return reminders
    

    # ---------------------
    # متد آپدیت بر اساس id
    @staticmethod
    def update(reminder_id, new_text=None, new_time=None):
        session = SessionLocal()
        reminder = session.query(Reminder).filter_by(id=reminder_id).first()
        if reminder:
            if new_text:
                reminder.text = new_text
            if new_time:
                reminder.time = new_time
            session.commit()
        session.close()
        return reminder

    # ---------------------
    # متد حذف بر اساس id
    @staticmethod
    def delete(reminder):
        session = SessionLocal()
        session.delete(reminder)
        session.commit()




class UserTone(Base):
    __tablename__ = 'user_tones'

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, nullable=False, unique=True, index=True)
    tone = Column(String, nullable=False) 

    @staticmethod
    def set(user_id: int, tone: str):
        """upsert: اگر وجود داشت آپدیت، اگر نبود ایجاد"""
        session = SessionLocal()
        try:
            row = session.query(UserTone).filter_by(user_id=user_id).first()
            if row:
                row.tone = tone
            else:
                row = UserTone(user_id=user_id, tone=tone)
                session.add(row)
            session.commit()
            return row
        finally:
            session.close()

    @staticmethod
    def get(user_id: int):
        session = SessionLocal()
        try:
            tone = session.query(UserTone).filter_by(user_id=user_id).first()
            return tone
        finally:
            session.close()





Base.metadata.create_all(bind=engine)