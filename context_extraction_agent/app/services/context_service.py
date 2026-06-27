from typing import Any, Dict, List, Optional
from uuid import uuid4

from bson import ObjectId
from fastapi import HTTPException, status

from app.core.config import settings
from app.db.mongo import get_database
from app.schemas.context_schema import RunContextAgentRequest
from app.utils.mongo_serializer import serialize_mongo_data


class ContextExtractionAgent:
    """
    Important:
    - Ye agent MongoDB document ka format change nahi karta.
    - Jis format me MongoDB me data stored hai, same JSON-safe format me return/forward hota hai.
    - Sirf companyId/tenderId search flexible hai.
    """

    async def extract_raw_document(
        self,
        request: RunContextAgentRequest,
    ) -> Dict[str, Any]:
        database = get_database(settings.mongo_db_name)
        collection = database[settings.mongo_collection_name]

        company_paths = self._split_paths(settings.mongo_company_id_paths)
        tender_paths = self._split_paths(settings.mongo_tender_id_paths)

        mongo_query = self._build_flexible_query(
            company_id=request.company_id,
            tender_id=request.tender_id,
            company_paths=company_paths,
            tender_paths=tender_paths,
        )

        document = await collection.find_one(mongo_query)

        if document is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={
                    "message": "No MongoDB document found for given companyId and tenderId.",
                    "database": settings.mongo_db_name,
                    "collection": settings.mongo_collection_name,
                    "companyId": request.company_id,
                    "tenderId": request.tender_id,
                    "companySearchPaths": company_paths,
                    "tenderSearchPaths": tender_paths,
                    "queryUsed": serialize_mongo_data(mongo_query),
                },
            )

        # Sirf ObjectId/datetime JSON-safe banega.
        # Document ka structure same rahega.
        safe_document = serialize_mongo_data(document)

        return {
            "document": safe_document,
            "matchedCompanyField": self._find_matched_path(
                document=safe_document,
                paths=company_paths,
                expected_value=request.company_id,
            ),
            "matchedTenderField": self._find_matched_path(
                document=safe_document,
                paths=tender_paths,
                expected_value=request.tender_id,
            ),
        }

    def build_forward_headers(
        self,
        request: RunContextAgentRequest,
        matched_company_field: Optional[str],
        matched_tender_field: Optional[str],
    ) -> Dict[str, str]:
        """
        MongoDB document ka body format same rahega.
        providedId body me add nahi hoga.

        Agar providedId user dega:
        - X-Provided-Id me jayega
        - X-Trace-Id bhi same providedId hoga

        Agar providedId user nahi dega:
        - System auto traceId generate karega
        """

        headers = dict(request.headers or {})

        trace_id = request.provided_id or str(uuid4())

        headers["X-Trace-Id"] = trace_id
        headers["X-Company-Id"] = request.company_id
        headers["X-Tender-Id"] = request.tender_id

        if request.provided_id:
            headers["X-Provided-Id"] = request.provided_id

        if matched_company_field:
            headers["X-Matched-Company-Field"] = matched_company_field

        if matched_tender_field:
            headers["X-Matched-Tender-Field"] = matched_tender_field

        return headers

    def _build_flexible_query(
        self,
        company_id: str,
        tender_id: str,
        company_paths: List[str],
        tender_paths: List[str],
    ) -> Dict[str, Any]:
        company_values = self._possible_id_values(company_id)
        tender_values = self._possible_id_values(tender_id)

        company_conditions = []
        tender_conditions = []

        for path in company_paths:
            for value in company_values:
                company_conditions.append({path: value})

        for path in tender_paths:
            for value in tender_values:
                tender_conditions.append({path: value})

        return {
            "$and": [
                {"$or": company_conditions},
                {"$or": tender_conditions},
            ]
        }

    @staticmethod
    def _possible_id_values(value: str) -> List[Any]:
        values: List[Any] = [value]

        if ObjectId.is_valid(value):
            values.append(ObjectId(value))

        return values

    @staticmethod
    def _split_paths(paths_text: str) -> List[str]:
        return [
            path.strip()
            for path in paths_text.split(",")
            if path.strip()
        ]

    def _find_matched_path(
        self,
        document: Dict[str, Any],
        paths: List[str],
        expected_value: str,
    ) -> Optional[str]:
        for path in paths:
            value = self._get_by_dot_path(document, path)

            if value is not None and str(value) == str(expected_value):
                return path

        return None

    @staticmethod
    def _get_by_dot_path(document: Dict[str, Any], path: str) -> Any:
        current: Any = document

        for part in path.split("."):
            if not isinstance(current, dict):
                return None

            if part not in current:
                return None

            current = current[part]

        return current
# from typing import Any, Dict, List, Tuple

# from fastapi import HTTPException, status

# from app.db.mongo import get_database
# from app.schemas.context_schema import MongoExtractRequest
# from app.utils.mongo_serializer import normalize_mongo_filter, serialize_mongo_data


# class ContextExtractionAgent:
#     """
#     Ye agent MongoDB se data uthata hai aur same Mongo document/list ko JSON-safe format me return karta hai.
#     Isme LLM call nahi hai. Ye only context extraction + raw formatting ka kaam karta hai.
#     """

#     async def extract_raw_context(self, request: MongoExtractRequest) -> Any:
#         database = get_database(request.database_name)
#         collection = database[request.collection_name]

#         mongo_filter: Dict[str, Any] = normalize_mongo_filter(request.filter or {})
#         projection = request.projection

#         if request.find_many:
#             cursor = collection.find(mongo_filter, projection)

#             sort_query = self._build_sort_query(request)
#             if sort_query:
#                 cursor = cursor.sort(sort_query)

#             documents = await cursor.limit(request.limit).to_list(length=request.limit)
#             serialized_documents = serialize_mongo_data(documents)

#             if not serialized_documents:
#                 raise HTTPException(
#                     status_code=status.HTTP_404_NOT_FOUND,
#                     detail="No MongoDB documents found for the given filter.",
#                 )

#             return serialized_documents

#         document = await collection.find_one(mongo_filter, projection)

#         if document is None:
#             raise HTTPException(
#                 status_code=status.HTTP_404_NOT_FOUND,
#                 detail="No MongoDB document found for the given filter.",
#             )

#         return serialize_mongo_data(document)

#     @staticmethod
#     def _build_sort_query(request: MongoExtractRequest) -> List[Tuple[str, int]]:
#         if not request.sort:
#             return []

#         return [(sort_item.field, sort_item.direction) for sort_item in request.sort]
