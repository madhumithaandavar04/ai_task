import sqlite3
import json
import asyncio
from fastapi.responses import StreamingResponse
from fastapi import status,HTTPException
from models.vocabulary_schema import ExternalDictionaryData,MeaningEntry
from utils.custom_response import create_response
from config import settings
import requests
from core.queries import INSERT_VOCABULARY,SELECT_ALL_VOCABULARIES,SELECT_VOCABULARY_BY_ID,SELECT_MASTERED_VOCABULARIES,UPDATE_VOCABULARY,DELETE_VOCABULARY,SELECT_UNMASTERED_VOCABULARIES

EXTERNAL_API_URL = settings.external_api_url
def add_vocabulary(vocabulary,db:sqlite3.Connection):
        """
        Fetches word definitions from an external API and saves the entry to the database.
        
        Args:
            vocabulary: The vocabulary schema containing the word, notes, and mastery status.
            db: SQLite connection instance.
            
        Returns:
            dict: Success message and 201 status code.
        """
        cursor=db.cursor()
        response=requests.get(f"{EXTERNAL_API_URL}{vocabulary.word}")
        dictionary_data=None
        if response.status_code==200:
            result=response.json()
            dictionary_data=ExternalDictionaryData(
                phonetic=result[0].get("phonetic"),
                meanings=[MeaningEntry(
                part_of_speech=mean["partOfSpeech"],
                definition=mean["definitions"][0]["definition"]
            ) for mean in result[0].get("meanings")
            ]
            )
            dictionary_data=dictionary_data.model_dump_json()
        cursor.execute(INSERT_VOCABULARY,(vocabulary.word,vocabulary.note,vocabulary.mastered,dictionary_data))
        db.commit()
        return create_response(status_code=status.HTTP_201_CREATED,success=True,message="Vocabulary created successfully")

def list_vocabularies(db:sqlite3.Connection,mastered:bool=None):
        """
        Retrieves all vocabulary from the database.
        
        Args:
            db: SQLite connection instance.
            
        Returns:
            dict: A list of all vocabulary records.
        """
        cursor=db.cursor()
        if mastered is True:
            cursor.execute(SELECT_MASTERED_VOCABULARIES)
        elif mastered is False:
            cursor.execute(SELECT_UNMASTERED_VOCABULARIES)
        else:
            cursor.execute(SELECT_ALL_VOCABULARIES)
        vocabularies=cursor.fetchall()
        vocabularies=[dict(voc) for voc in vocabularies]
        return create_response(status_code=status.HTTP_200_OK,success=True,data=vocabularies)

async def retrieve_vocabulary(id,response,db:sqlite3.Connection):
        """
        Retrieves a single vocabulary by its ID.
        
        Args:
            id: The unique identifier of the vocabulary.
            response: FastAPI response object to handle 404 errors.
            db: SQLite connection instance.
            
        Returns:
            dict: The vocabulary data or an error if not found.
        """
        cursor=db.cursor()
        cursor.execute(SELECT_VOCABULARY_BY_ID,(id,))
        
        vocabulary=cursor.fetchone()
        if vocabulary is None:
            response.status_code=status.HTTP_404_NOT_FOUND
            raise HTTPException(status_code=404, detail="Vocabulary does not exist")
        
        if vocabulary:
            vocabulary_dict=dict(vocabulary)
            vocabulary=json.dumps(vocabulary_dict)
        else:    
            vocabulary = "No definition found in database record."
        return StreamingResponse(
        stream_meaning(vocabulary),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
)

def modify_vocabulary(id,vocabulary,response,db:sqlite3.Connection):
        """
        Updates the notes and mastery status of an existing vocabulary entry.
        
        Args:
            id: The ID of the vocabulary to update.
            vocabulary: The schema containing updated note and mastered values.
            response: FastAPI response object.
            db: SQLite connection instance.
            
        Returns:
            dict: Success message and the updated data.
        """
        cursor=db.cursor()
        cursor.execute(SELECT_VOCABULARY_BY_ID,(id,))
        existingVocabulary=cursor.fetchone()
        vocabulary=dict(vocabulary)
        if  existingVocabulary is None:
            response.status_code=status.HTTP_404_NOT_FOUND
            create_response(status_code=status.HTTP_404_NOT_FOUND,success=False,error="Vocabulary is not exist")
        if vocabulary["note"] is None and vocabulary["mastered"] is None:
            raise HTTPException(status_code=400, detail="Field 'note' or 'mastered' is required ")
        if  vocabulary["note"] is None:
            note=existingVocabulary["note"]
        else:
            note=vocabulary["note"]

        if  vocabulary["mastered"] is None:
            print(not vocabulary["mastered"])
            mastered=existingVocabulary["mastered"]
        else:
            mastered=vocabulary["mastered"]

        cursor.execute(UPDATE_VOCABULARY,(note,mastered,id))
        db.commit()
        return create_response(status_code=status.HTTP_200_OK,success=True,message="vocabulary updated successfully")

def delete_vocabulary(id,response,db:sqlite3.Connection):
        """
        Deletes a vocabulary entry from the database.
        
        Args:
            id: The ID of the vocabulary to remove.
            response: FastAPI response object.
            db: SQLite connection instance.
            
        Returns:
            dict: Success message or a 404 error if the ID was not found.
        """
        cursor=db.cursor()
        cursor.execute(DELETE_VOCABULARY,(id,))
        if cursor.rowcount==0:
           response.status_code=status.HTTP_404_NOT_FOUND
           return create_response(status_code=status.HTTP_404_NOT_FOUND,success=False,error="Vocabulary is not exist")
        db.commit()
        return create_response(status_code=status.HTTP_200_OK,success=True,message="vocabulary deleted successfully")

async def stream_meaning(vocabulary: str):
    vocabulary_str=vocabulary
    try:
        for word in vocabulary_str.split():
            yield f"{word}"
            await asyncio.sleep(0.2)
    except Exception as e:
        yield f"Error: {str(e)}"
            
            
        