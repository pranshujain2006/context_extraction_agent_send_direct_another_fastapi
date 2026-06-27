from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = Field(default="Context Extraction Agent", alias="APP_NAME")
    app_version: str = Field(default="1.0.0", alias="APP_VERSION")
    environment: str = Field(default="local", alias="ENVIRONMENT")

    mongo_uri: str = Field(default="mongodb://localhost:27017", alias="MONGO_URI")
    mongo_db_name: str = Field(default="Doc_Ai", alias="MONGO_DB_NAME")
    mongo_collection_name: str = Field(
        default="FunctionalAndNonFunctionalRequirements",
        alias="MONGO_COLLECTION_NAME",
    )

    mongo_company_id_paths: str = Field(
        default="companyId,CompanyId,company_id,metadata.companyId",
        alias="MONGO_COMPANY_ID_PATHS",
    )
    mongo_tender_id_paths: str = Field(
        default="tenderId,TenderId,tender_id,metadata.tenderId",
        alias="MONGO_TENDER_ID_PATHS",
    )

    default_target_api_url: str = Field(
        default="http://localhost:9000/llm-agent",
        alias="DEFAULT_TARGET_API_URL",
    )
    api_timeout_seconds: int = Field(default=60, alias="API_TIMEOUT_SECONDS")

    cors_allow_origins: str = Field(default="*", alias="CORS_ALLOW_ORIGINS")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        populate_by_name=True,
    )


settings = Settings()
# from pydantic import Field
# from pydantic_settings import BaseSettings, SettingsConfigDict


# class Settings(BaseSettings):
#     app_name: str = Field(default="Context Extraction Agent", alias="APP_NAME")
#     app_version: str = Field(default="1.0.0", alias="APP_VERSION")
#     environment: str = Field(default="local", alias="ENVIRONMENT")

#     mongo_uri: str = Field(default="mongodb://localhost:27017", alias="MONGO_URI")
#     mongo_db_name: str = Field(default="test", alias="MONGO_DB_NAME")

#     default_target_api_url: str = Field(
#         default="http://localhost:9000/llm-agent",
#         alias="DEFAULT_TARGET_API_URL",
#     )
#     api_timeout_seconds: int = Field(default=60, alias="API_TIMEOUT_SECONDS")

#     cors_allow_origins: str = Field(default="*", alias="CORS_ALLOW_ORIGINS")

#     model_config = SettingsConfigDict(
#         env_file=".env",
#         env_file_encoding="utf-8",
#         extra="ignore",
#         populate_by_name=True,
#     )


# settings = Settings()
