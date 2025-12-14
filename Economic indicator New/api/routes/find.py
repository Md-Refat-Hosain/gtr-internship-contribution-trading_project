from fastapi import APIRouter, HTTPException, Query
from database import transactionsBT as db
import pandas as pd

router = APIRouter(tags=["Find 'isDoneDate' column"])


@router.get("/find_date_update")
async def look_for_update():
    try:
        query = """
            SELECT SymName, dtDate
            FROM tblSplitProcess
            WHERE  IsDataDone = 0
        """
        rows_df = db.fncGetDataAsPanda(query, "P3Data")

        for row in rows_df.itertuples(index=False):
            symname = row.SymName
            dtdate = row.dtDate

            if isinstance(dtdate, pd.Timestamp):
                dtdate = dtdate.strftime("%Y-%m-%d")

            exc_proc_query = (
                f"EXEC prcUpdateSplitSymbol @Symname='{symname}', @dtDate='{dtdate}'"
            )

            db.fncUpdateData(exc_proc_query, "P3Data")

    except HTTPException as e:
        raise e
