"""
Modelos do banco de dados - 2 tabelas simples
"""
from sqlalchemy import Column, Integer, String, DateTime, Text
from datetime import datetime
from app.database import Base


class LogEntry(Base):
    """Tabela para armazenar logs"""
    __tablename__ = "logs"
    
    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.now)
    raw_log = Column(Text, nullable=False)  # Log completo
    ip_address = Column(String(50))  # IP de origem
    username = Column(String(100))  # Usuário mencionado
    created_at = Column(DateTime, default=datetime.now)


class Alert(Base):
    """Tabela para armazenar alertas detectados"""
    __tablename__ = "alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    alert_type = Column(String(50), nullable=False)  # brute_force, invalid_user, sudo_abuse
    severity = Column(String(20), nullable=False)  # low, medium, high, critical
    description = Column(Text, nullable=False)
    ip_address = Column(String(50))
    username = Column(String(100))
    raw_log = Column(Text, nullable=False)
    detected_at = Column(DateTime, default=datetime.now)
