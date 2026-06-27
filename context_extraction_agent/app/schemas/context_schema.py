from typing import Dict, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


class RunContextAgentRequest(BaseModel):
    company_id: str = Field(
        ...,
        alias="companyId",
        description="Company ID jiske basis par MongoDB se document find hoga.",
    )

    tender_id: str = Field(
        ...,
        alias="tenderId",
        description="Tender ID jiske basis par MongoDB se document find hoga.",
    )

    provided_id: Optional[str] = Field(
        default=None,
        alias="providedId",
        description="Optional trace ID. Agar user dega to use hoga, warna system traceId generate karega.",
    )

    target_api_url: Optional[str] = Field(
        default=None,
        alias="targetApiUrl",
        description="Target API URL jaha MongoDB ka same format wala data send hoga.",
    )

    headers: Dict[str, str] = Field(
        default_factory=dict,
        description="Optional headers for target API.",
    )

    @field_validator("company_id", "tender_id")
    @classmethod
    def validate_required_values(cls, value: str) -> str:
        cleaned_value = value.strip()
        if not cleaned_value:
            raise ValueError("companyId and tenderId cannot be empty.")
        return cleaned_value

    @field_validator("provided_id")
    @classmethod
    def validate_optional_provided_id(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None

        cleaned_value = value.strip()
        if not cleaned_value:
            return None

        return cleaned_value

    model_config = ConfigDict(
        populate_by_name=True,
        json_schema_extra={
            "example": {
                "companyId": "6a1d37b5b500467c0a6f03c5",
                "tenderId": "6a1d4ca365788fd338df68dc",
                "providedId": "REQ-001",
                "targetApiUrl": "http://127.0.0.1:8500/frnr-mapper/generate/by-company-tender",
                "headers": {}
            }
        },
    )
#  from typing import Any, Dict, List, Literal, Optional

# from pydantic import BaseModel, Field, field_validator


# class SortField(BaseModel):
#     field: str = Field(..., description="MongoDB field name for sorting.")
#     direction: Literal[1, -1] = Field(default=1, description="1 for ASC, -1 for DESC.")


# class MongoExtractRequest(BaseModel):
#     database_name: Optional[str] = Field(
#         default=None,
#         description="Optional MongoDB database name. If not provided, MONGO_DB_NAME from .env is used.",
#     )
#     collection_name: str = Field(
#         ...,
#         min_length=1,
#         description="MongoDB collection name.",
#         examples=["FunctionalAndNonFunctionalRequirements"],
#     )
#     filter: Dict[str, Any] = Field(
#         default_factory=dict,
#         description="MongoDB filter query.",
#         examples=[{"CompanyId": "6a14671b840b868dfd6bdc75"}],
#     )
#     projection: Optional[Dict[str, int]] = Field(
#         default=None,
#         description="Optional MongoDB projection. Example: {'field': 1, '_id': 0}",
#     )
#     sort: Optional[List[SortField]] = Field(
#         default=None,
#         description="Optional sorting list.",
#     )
#     limit: int = Field(
#         default=1,
#         ge=1,
#         le=500,
#         description="Maximum records to fetch when find_many=true.",
#     )
#     find_many: bool = Field(
#         default=False,
#         description="false = find_one, true = find many documents.",
#     )

#     @field_validator("collection_name")
#     @classmethod
#     def validate_collection_name(cls, value: str) -> str:
#         cleaned = value.strip()
#         if not cleaned:
#             raise ValueError("collection_name cannot be empty.")
#         return cleaned


# class ForwardRequest(MongoExtractRequest):
#     target_api_url: Optional[str] = Field(
#         default=None,
#         description="Target API URL. If not provided, DEFAULT_TARGET_API_URL from .env is used.",
#         examples=["http://localhost:9000/llm-agent"],
#     )
#     headers: Dict[str, str] = Field(
#         default_factory=dict,
#         description="Optional headers to send to target API.",
#         examples=[{"Authorization": "Bearer token"}],
#     )


# class ForwardResponse(BaseModel):
#     status: str
#     message: str
#     forwarded_to: str
#     downstream_status_code: int
#     forwarded_payload: Any
#     downstream_response: Any
