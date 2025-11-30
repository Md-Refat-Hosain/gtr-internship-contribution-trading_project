from fastapi import FastAPI
from api.routes import indicators, search, stoploss, economicdata

def create_app():
    """Create and configure the FastAPI application."""
    app = FastAPI(
        title="FRED Economic Indicators API",
        description="API for fetching economic indicators from FRED and other sources",
        version="1.0.0"
    )

    # Include routers
    app.include_router(indicators.router)
    app.include_router(search.router)
    app.include_router(stoploss.router)
    app.include_router(economicdata.router)
    
    return app

app=create_app()

# if __name__ == "__main__":
#     import uvicorn
#     uvicorn.run("main:app",  port=8000, reload=True)
