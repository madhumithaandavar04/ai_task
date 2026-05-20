from fastapi import APIRouter,HTTPException,Depends,status,Response
from fastapi.responses import StreamingResponse
from services.vocabulary_services import add_vocabulary,list_vocabularies,modify_vocabulary,delete_vocabulary,retrieve_vocabulary
from core.security import get_current_user
from models.vocabulary_schema import UpdateVocabulary,VocabularyResponse,BaseWord
from core.database import get_db
from typing import Optional

vocabulary_router=APIRouter(prefix="/vocabularies",tags=['vocabularies'],dependencies=[Depends(get_current_user)])

@vocabulary_router.post("/",response_model=VocabularyResponse,status_code=status.HTTP_201_CREATED)
def create_vocabulary(vocabulary:BaseWord,db = Depends(get_db)):
    """
    Fetches definitions and saves a new word.
    Args: Vocabulary object and database connection.
    Returns: JSON response with 201 status.
    """
    try:
        return add_vocabulary(vocabulary,db)
    except HTTPException as e:
       raise e
    except Exception as e:
        raise HTTPException(status_code=500,detail=f"Unable to create vocabulary {e}")
    
@vocabulary_router.get("/",response_model=VocabularyResponse,status_code=status.HTTP_200_OK)
def all_vocabularies(mastered: Optional[bool] = None, 
    db= Depends(get_db)):
    """
    Retrieves all stored vocabularies.
    Args: Database connection,Optional mastered.
    Filters and fetches all words marked as mastered
    Returns: List of mastered vocabulary objects
    Returns: List of all words in the database.
    """
    try:
       return list_vocabularies(db,mastered)
    except HTTPException as e:
       raise e
    except Exception as e:
        raise HTTPException(status_code=500,detail=f"Unable to fetch vocabulary {e}")

@vocabulary_router.get("/{id}",status_code=status.HTTP_200_OK,response_class=StreamingResponse)
async def vocabulary(id:int,response:Response,db = Depends(get_db)):
    """
    Gets a single vocabulary record by ID.
    Args: Record ID and FastAPI response object.
    Returns: Word details or 404 error if missing.
    """
    try:
       return await retrieve_vocabulary(id,response,db)
    except HTTPException as e:
       raise e
    except Exception as e:
       raise HTTPException(status_code=500,detail=f"{e}")

@vocabulary_router.patch("/{id}",response_model=VocabularyResponse,status_code=status.HTTP_200_OK)
def update_vocabulary(id:int,vocabulary:UpdateVocabulary,response:Response,db = Depends(get_db)):
    """
    Updates notes or mastery status for a specific word
    Args: Record ID and update data
    Returns: Success message and updated record
    """
    try:
        return modify_vocabulary(id,vocabulary,response,db)
    except HTTPException as e:
       raise e
    except Exception as e:
        raise HTTPException(status_code=500,detail=f"Unable to update vocabulary {e}")

@vocabulary_router.delete("/{id}",response_model=VocabularyResponse,status_code=status.HTTP_200_OK)
def remove_vocabulary(id:int,response:Response,db = Depends(get_db)):
    """
    Permanently removes a word from the database
    Args: Record ID
    Returns: Deletion confirmation message
    """
    try:
        return delete_vocabulary(id,response,db)
    except HTTPException as e:
       raise e
    except Exception as e:
        raise HTTPException(status_code=500,detail=f"Unable to delete vocabulary {e}")

