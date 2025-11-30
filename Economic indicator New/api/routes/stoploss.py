from fastapi import APIRouter, HTTPException
from api.models.stoploss import StoplossRequest, StoplossResponse, StoplossConfig
from services.stoploss_service import StoplossCalculator

router = APIRouter(tags=["Check Stoploss"])

@router.post("/calculate-stoploss", response_model=StoplossResponse)
async def calculate_stoploss(request: StoplossRequest):
    """
    Calculate stoploss based on market conditions and existing position
    
    - **position_type**: "long" or "short"
    - **prices**: Original and current prices for the symbol and market indices
    - **current_price_data**: Current price information for the symbol
    - **tenth_close**: The tenth close price (technical indicator)
    - **last_stoploss**: The previous stoploss value
    - **order_date**: Optional date for AFTERDAYS check
    - **stoploss_remark**: Optional special handling instruction
    - **config**: Optional stoploss configuration parameters
    """
    try:
        # Use provided config or default
        config = request.config if request.config else StoplossConfig()
        
        # Create calculator with config
        calculator = StoplossCalculator(config)
        
        # Calculate stoploss
        result = calculator.calculate_stoploss(request)
        
        return StoplossResponse(**result)
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
