"""Routes for search functionality."""
from fastapi import APIRouter, HTTPException, Query
from services import fred_service
from utils import formatters

router = APIRouter(tags=["Search Economic Indicators"])

@router.get("/search")
async def search_series(
    search_term: str = Query(..., description="Term to search in FRED database"),
    limit: int = Query(10, description="Maximum number of results to return")
):
    """Search FRED for series matching the search term."""
    try:
        data = fred_service.search_series(search_term, limit)
        results = formatters.format_search_results(data)
        return {"search_term": search_term, "results": results}
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error searching series: {str(e)}")
