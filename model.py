from typing import Optional, Dict, List
from pydantic import BaseModel


class BulkQuestion(BaseModel):
    qid: str
    question: str
    options: Optional[Dict[str, str]] = None
    
class BulkInsertRequest(BaseModel):
    userid: str
    questions: List[BulkQuestion]



class QText(BaseModel):
    question: str
    options: Optional[Dict[str, str]] = None


class QuestionPayload(BaseModel):
    userID: str
    QID: str
    competency: Optional[str]
    SBU: Optional[str]
    QText: QText
    threshold: Optional[float] = 0.8


class DeletePayload(BaseModel):
    userid: str
    qid: str