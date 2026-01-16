"""
Schemas Pydantic para validação de dados
"""
from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List


# === SCHEMAS PARA LOGS ===
class LogBase(BaseModel):
    """Base para Log"""
    raw_log: str
    ip_address: Optional[str] = None
    username: Optional[str] = None


class LogResponse(LogBase):
    """Resposta de Log"""
    id: int
    timestamp: datetime
    created_at: datetime
    
    class Config:
        from_attributes = True


# === SCHEMAS PARA ALERTAS ===
class AlertBase(BaseModel):
    """Base para Alert"""
    alert_type: str
    severity: str
    description: str
    ip_address: Optional[str] = None
    username: Optional[str] = None
    raw_log: str


class AlertResponse(AlertBase):
    """Resposta de Alert"""
    id: int
    detected_at: datetime
    
    class Config:
        from_attributes = True


# === SCHEMAS PARA UPLOAD ===
class LogUpload(BaseModel):
    """Upload de conteúdo de log"""
    content: str


# === SCHEMAS PARA ANÁLISE ===
class AnalysisResult(BaseModel):
    """Resultado da análise"""
    total_lines: int
    alerts_found: int
    brute_force_count: int
    invalid_user_count: int
    sudo_abuse_count: int
    alerts: List[AlertResponse]
