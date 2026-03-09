import time
from sqlalchemy import Column, BigInteger, String, Boolean, JSON
from backend.app.db.database import Base

# ---------- MODELS ----------

class AwsApiKeys(Base):
    __tablename__ = "apikeys"

    id = Column(String, primary_key=True)
    customerId = Column(String, nullable=False)
    description = Column(String, nullable=True)
    enabled = Column(Boolean, default=True)
    generateDistinctId = Column(Boolean, default=False)
    name = Column(String, nullable=False)
    
    stageKeys = Column(JSON, default=list) 
    tags = Column(JSON, default=dict)
    value = Column(String, nullable=True)
    
    createdDate = Column(BigInteger, default=lambda: int(time.time()))
    lastUpdatedDate = Column(BigInteger, default=lambda: int(time.time()), onupdate=lambda: int(time.time()))