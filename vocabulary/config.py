from pydantic_settings import BaseSettings

class Settings(BaseSettings):
        db_path:str
        external_api_url:str
        jwt_secret:str
        jwt_token_expire:int
        class Config:
                env_file=".env"

settings=Settings()