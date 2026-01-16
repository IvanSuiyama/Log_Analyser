"""
API FastAPI - Security Log Analyzer
Endpoints para análise de logs de autenticação
"""
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List

from app.database import engine, get_db
from app.models import Base, Alert
from app.schemas import LogUpload, AnalysisResult, AlertResponse
from app.analyzer import LogAnalyzer

# Cria as tabelas no banco
Base.metadata.create_all(bind=engine)

# Cria a aplicação FastAPI
app = FastAPI(
    title="Security Log Analyzer API",
    description="API para análise de logs de autenticação e detecção de ameaças",
    version="1.0.0"
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    """Página inicial da API"""
    return {
        "message": "Security Log Analyzer API",
        "version": "1.0.0",
        "endpoints": {
            "POST /analyze": "Analisa logs e retorna alertas",
            "GET /alerts": "Lista todos os alertas",
            "GET /alerts/{alert_type}": "Filtra alertas por tipo"
        }
    }


@app.post("/analyze", response_model=AnalysisResult)
def analyze_logs(
    upload: LogUpload,
    db: Session = Depends(get_db)
):
    """
    Analisa conteúdo de log e detecta ameaças.
    
    Detecta 3 tipos:
    - brute_force: Tentativas de força bruta
    - invalid_user: Usuários inválidos
    - sudo_abuse: Abuso de privilégios sudo
    """
    try:
        analyzer = LogAnalyzer(db)
        result = analyzer.analyze_log_content(upload.content)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro na análise: {str(e)}")


@app.get("/alerts", response_model=List[AlertResponse])
def get_alerts(
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Lista todos os alertas detectados"""
    alerts = db.query(Alert).order_by(Alert.detected_at.desc()).limit(limit).all()
    return alerts


@app.get("/alerts/{alert_type}", response_model=List[AlertResponse])
def get_alerts_by_type(
    alert_type: str,
    db: Session = Depends(get_db)
):
    """
    Filtra alertas por tipo.
    
    Tipos válidos:
    - brute_force
    - invalid_user
    - sudo_abuse
    """
    valid_types = ['brute_force', 'invalid_user', 'sudo_abuse']
    if alert_type not in valid_types:
        raise HTTPException(
            status_code=400,
            detail=f"Tipo inválido. Use: {', '.join(valid_types)}"
        )
    
    alerts = db.query(Alert).filter(Alert.alert_type == alert_type).all()
    return alerts


@app.delete("/alerts/{alert_id}")
def delete_alert(alert_id: int, db: Session = Depends(get_db)):
    """Deleta um alerta específico"""
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alerta não encontrado")
    
    db.delete(alert)
    db.commit()
    return {"message": "Alerta deletado com sucesso"}


@app.get("/stats")
def get_statistics(db: Session = Depends(get_db)):
    """Retorna estatísticas dos alertas"""
    total = db.query(Alert).count()
    brute_force = db.query(Alert).filter(Alert.alert_type == 'brute_force').count()
    invalid_user = db.query(Alert).filter(Alert.alert_type == 'invalid_user').count()
    sudo_abuse = db.query(Alert).filter(Alert.alert_type == 'sudo_abuse').count()
    
    return {
        "total_alerts": total,
        "brute_force": brute_force,
        "invalid_user": invalid_user,
        "sudo_abuse": sudo_abuse
    }
