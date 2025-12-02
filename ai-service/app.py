from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

app = FastAPI(title="Holst AI Service")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class BlockRequest(BaseModel):
    block_id: int
    project_path: str
    context: Optional[dict] = None

async def generate_block_description(block_id: int, context: dict) -> str:
    """Generate a description for a block using AI"""
    # Extract block information from context
    x = context.get('x', 0)
    y = context.get('y', 0)
    width = context.get('width', 0)
    height = context.get('height', 0)
    
    # This is a placeholder for AI implementation
    return f"""Блок #{block_id} представляет собой прямоугольную область на схеме.

Характеристики:
- Позиция: ({int(x)}, {int(y)})
- Размер: {int(width)}×{int(height)} пикселей
- Площадь: {int(width * height)} кв. пикселей

Это описание было сгенерировано автоматически. В реальном приложении здесь было бы осмысленное описание, основанное на анализе проекта.
"""

@app.post("/api/generate-description")
async def get_block_description(request: BlockRequest):
    try:
        description = await generate_block_description(
            request.block_id, 
            request.context or {}
        )
        
        return {
            "success": True,
            "description": description,
            "block_id": request.block_id,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "ok",
        "service": "Holst AI Service",
        "timestamp": datetime.utcnow().isoformat()
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
