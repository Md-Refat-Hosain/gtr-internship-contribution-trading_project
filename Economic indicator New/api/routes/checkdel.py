from fastapi import APIRouter, HTTPException
from database import transactionsBT as db
import os
import httpx

router = APIRouter(tags=["Look for 'isActiveTrading'"])

FMP_API_KEY = os.getenv("FMP_API_KEY")


@router.get("/is_ac_tr")
async def check_isAcTr():
    query = """
        SELECT SymName, IsActivelyTrading
        FROM tblSymbol
        WHERE IsActivelyTrading = 1 AND isIndex = 0
        ORDER BY SymName
    """
    try:
        df = db.fncGetDataAsPanda(query, "dbTrade")
    except Exception as e:
        # This is how you "return e" properly
        raise HTTPException(status_code=500, detail=str(e))

    updated = []
    failed = []

    async with httpx.AsyncClient(timeout=20) as client:
        for row in df.itertuples(index=False):
            symname = row.SymName
            url = f"https://financialmodelingprep.com/stable/profile?symbol={symname}&apikey={FMP_API_KEY}"

            try:
                r = await client.get(url)
                if r.status_code != 200:
                    failed.append({"symbol": symname, "status_code": r.status_code})
                    continue

                data = r.json()

                if data and data[0].get("isActivelyTrading") is False:
                    update_q = f"UPDATE tblSymbol SET IsActivelyTrading = 0 WHERE SymName = '{symname}'"
                    db.fncUpdateData(update_q, "dbTrade")
                    updated.append(symname)

            except Exception as e:
                failed.append({"symbol": symname, "error": str(e)})
                continue

    return {"updated": updated, "failed": failed}
