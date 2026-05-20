from fastapi import FastAPI,Request
from contextlib import asynccontextmanager
from core.database import init_db
from routers.auth import auth_router
from routers.vocabulary import vocabulary_router
from models.vocabulary_schema import VocabularyResponse
from fastapi.exceptions import HTTPException
from fastapi.responses import JSONResponse

@asynccontextmanager
async def lifespan(app):
   init_db()
   print("DB initialized (lifespan startup)")
   print("App started")
   yield
   print("App shutdown")

app=FastAPI(title="vocabulary_tracker",lifespan=lifespan)

@app.get('/health',include_in_schema=False)
def root():
   return{"message":"hello world"}

@app.exception_handler(HTTPException)
async def custom_http_exception_handler(req:Request,exc:HTTPException):
   """intercept all raised HTTPException and format them to standard response"""
   return JSONResponse(
      status_code=exc.status_code,
      content={
         "status_code":exc.status_code,
         "success":False,
         "error":exc.detail
      }
   )

app.include_router(auth_router)
app.include_router(vocabulary_router)