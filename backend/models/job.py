from sqlalchemy import Column,Integer,String
from models.user import Base

class Job(Base):

    __tablename__ = "jobs"

    id = Column(Integer,primary_key=True)

    title = Column(String)

    company = Column(String)

    description = Column(String)

    category = Column(String)

    match_score = Column(Integer)