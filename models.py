from sqlalchemy.orm import declarative_base
Base = declarative_base()

from sqlalchemy import(
    Column,
    Integer,
    DateTime,
    Text,
)

class suspicious_log(Base):
    __tablename__ = "suspicious_log"

    id = Column(Integer, primary_key=True)
    log = Column(Text, nullable=True)
    type = Column(Text, nullable=True)
    msg = Column(Text, nullable=True)
    creation_date_time = Column(DateTime)