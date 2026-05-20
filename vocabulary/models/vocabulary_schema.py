from pydantic import BaseModel
from typing import Optional
from .auth_schema import BaseResponse

class MeaningEntry(BaseModel):
   part_of_speech:Optional[str]=''
   definition:Optional[str]=''

class ExternalDictionaryData(BaseModel):
  phonetic:Optional[str]=""
  meanings:Optional[list[MeaningEntry]]=[]

class BaseWord(BaseModel):
   word:str
   note:Optional[str]=None
   mastered:bool=False

class Vocabulary(BaseWord):
   meaning:Optional[ExternalDictionaryData]=None

class UpdateVocabulary(BaseModel):
   note:Optional[str]=None
   mastered:Optional[bool]=None

class VocabularyResponse(BaseResponse):
   data:Optional[dict|list[dict]]=None

