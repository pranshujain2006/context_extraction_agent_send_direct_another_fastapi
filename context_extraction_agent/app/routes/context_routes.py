from fastapi import APIRouter, Body

from app.schemas.context_schema import RunContextAgentRequest
from app.services.context_service import ContextExtractionAgent
from app.services.forward_service import ForwardService

router = APIRouter(prefix="/context", tags=["Context Extraction Agent"])

context_agent = ContextExtractionAgent()
forward_service = ForwardService()


@router.post("/run")
async def run_context_agent(
    request: RunContextAgentRequest = Body(
        ...,
        openapi_examples={
            "with_provided_id": {
                "summary": "Run with providedId",
                "value": {
                    "companyId": "6a1d37b5b500467c0a6f03c5",
                    "tenderId": "6a1d4ca365788fd338df68dc",
                    "providedId": "REQ-001",
                    "targetApiUrl": "http://127.0.0.1:8500/frnr-mapper/generate/by-company-tender",
                    "headers": {}
                },
            },
            "without_provided_id": {
                "summary": "Run without providedId",
                "value": {
                    "companyId": "6a1d37b5b500467c0a6f03c5",
                    "tenderId": "6a1d4ca365788fd338df68dc",
                    "targetApiUrl": "http://127.0.0.1:8500/frnr-mapper/generate/by-company-tender",
                    "headers": {}
                },
            },
        },
    )
):
    """
    Only one main method.

    Flow:
    1. User companyId, tenderId dega.
    2. providedId optional hai.
    3. Agent MongoDB se flexible search karega.
    4. MongoDB document jis exact format me stored hai, wahi body target API ko jayegi.
    5. providedId body me add nahi hoga; header me jayega.
    6. Agar providedId nahi mila to auto traceId generate hoga.
    """

    extracted_result = await context_agent.extract_raw_document(request)

    mongo_document_same_format = extracted_result["document"]

    headers = context_agent.build_forward_headers(
        request=request,
        matched_company_field=extracted_result.get("matchedCompanyField"),
        matched_tender_field=extracted_result.get("matchedTenderField"),
    )

    downstream_result = await forward_service.forward_to_api(
        payload=mongo_document_same_format,
        target_api_url=request.target_api_url,
        headers=headers,
    )

    return {
        "status": downstream_result["status"],
        "message": downstream_result["message"],
        "providedId": request.provided_id,
        "traceId": headers.get("X-Trace-Id"),
        "forwardedTo": downstream_result["forwarded_to"],
        "downstreamStatusCode": downstream_result["downstream_status_code"],
        "forwardedPayload": downstream_result["forwarded_payload"],
        "downstreamResponse": downstream_result["downstream_response"],
        "matchedCompanyField": extracted_result.get("matchedCompanyField"),
        "matchedTenderField": extracted_result.get("matchedTenderField"),
    }

# from fastapi import APIRouter
# from fastapi.responses import JSONResponse

# from app.schemas.context_schema import ForwardRequest, ForwardResponse, MongoExtractRequest
# from app.services.context_service import ContextExtractionAgent
# from app.services.forward_service import ForwardService

# router = APIRouter(prefix="/context", tags=["Context Extraction Agent"])

# context_agent = ContextExtractionAgent()
# forward_service = ForwardService()


# @router.post("/extract/raw")
# async def extract_raw_context(request: MongoExtractRequest):
#     """
#     MongoDB se data uthakar same JSON-safe format me direct return karta hai.
#     Ye endpoint wrapper nahi lagata, taaki output direct dusri API ke input jaisa use ho sake.
#     """
#     raw_context = await context_agent.extract_raw_context(request)
#     return JSONResponse(content=raw_context)


# @router.post("/extract-and-forward", response_model=ForwardResponse)
# async def extract_and_forward(request: ForwardRequest):
#     """
#     MongoDB se data uthata hai aur same raw JSON body target API ko POST karta hai.
#     """
#     raw_context = await context_agent.extract_raw_context(request)
#     result = await forward_service.forward_to_api(
#         payload=raw_context,
#         target_api_url=request.target_api_url,
#         headers=request.headers,
#     )
#     return result
