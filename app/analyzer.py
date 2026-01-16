"""
Serviço de análise de logs com REGEX
Detecta 3 tipos de ameaças: Força Bruta, Usuário Inválido e Abuso de Sudo
"""
import re
from typing import List, Dict, Tuple
from datetime import datetime
from sqlalchemy.orm import Session
from app.models import LogEntry, Alert


class LogAnalyzer:
    """Analisador de logs de autenticação"""
    
    # === REGEX PATTERNS - 3 TIPOS DE AMEAÇAS ===
    
    # 1. FORÇA BRUTA - Múltiplas tentativas de login
    BRUTE_FORCE_PATTERNS = [
        r'Failed password for (?:invalid user )?(\w+) from ([\d.]+)',
        r'authentication failure.*rhost=([\d.]+).*user=(\w+)',
        r'maximum authentication attempts exceeded.*from ([\d.]+)',
    ]
    
    # 2. USUÁRIO INVÁLIDO - Tentativa com usuário que não existe
    INVALID_USER_PATTERNS = [
        r'Invalid user (\w+) from ([\d.]+)',
        r'Illegal user (\w+) from ([\d.]+)',
        r'User (\w+) from ([\d.]+) not allowed',
    ]
    
    # 3. ABUSO DE SUDO - Uso suspeito de privilégios
    SUDO_ABUSE_PATTERNS = [
        r'sudo:.*NOT in sudoers.*user=(\w+)',
        r'sudo:.*authentication failure.*user=(\w+)',
        r'sudo:.*3 incorrect password attempts.*user=(\w+)',
    ]
    
    def __init__(self, db: Session):
        self.db = db
    
    def analyze_log_content(self, content: str) -> Dict:
        """
        Analisa o conteúdo do log e retorna alertas detectados.
        
        Args:
            content: Conteúdo completo do arquivo de log
            
        Returns:
            Dicionário com resultados da análise
        """
        lines = content.strip().split('\n')
        alerts = []
        
        # Contadores
        brute_force_count = 0
        invalid_user_count = 0
        sudo_abuse_count = 0
        
        for line in lines:
            if not line.strip():
                continue
            
            # Salva o log no banco
            log_entry = self._save_log(line)
            
            # Detecta FORÇA BRUTA
            alert = self._detect_brute_force(line)
            if alert:
                alert_obj = self._create_alert(alert, line)
                alerts.append(alert_obj)
                brute_force_count += 1
                continue
            
            # Detecta USUÁRIO INVÁLIDO
            alert = self._detect_invalid_user(line)
            if alert:
                alert_obj = self._create_alert(alert, line)
                alerts.append(alert_obj)
                invalid_user_count += 1
                continue
            
            # Detecta ABUSO DE SUDO
            alert = self._detect_sudo_abuse(line)
            if alert:
                alert_obj = self._create_alert(alert, line)
                alerts.append(alert_obj)
                sudo_abuse_count += 1
        
        self.db.commit()
        
        return {
            'total_lines': len(lines),
            'alerts_found': len(alerts),
            'brute_force_count': brute_force_count,
            'invalid_user_count': invalid_user_count,
            'sudo_abuse_count': sudo_abuse_count,
            'alerts': alerts
        }
    
    def _detect_brute_force(self, line: str) -> Dict | None:
        """Detecta ataques de força bruta"""
        for pattern in self.BRUTE_FORCE_PATTERNS:
            match = re.search(pattern, line, re.IGNORECASE)
            if match:
                groups = match.groups()
                return {
                    'alert_type': 'brute_force',
                    'severity': 'high',
                    'description': 'Tentativa de força bruta detectada',
                    'ip_address': self._extract_ip(groups),
                    'username': self._extract_username(groups)
                }
        return None
    
    def _detect_invalid_user(self, line: str) -> Dict | None:
        """Detecta tentativas com usuário inválido"""
        for pattern in self.INVALID_USER_PATTERNS:
            match = re.search(pattern, line, re.IGNORECASE)
            if match:
                groups = match.groups()
                return {
                    'alert_type': 'invalid_user',
                    'severity': 'medium',
                    'description': 'Tentativa de acesso com usuário inválido',
                    'ip_address': self._extract_ip(groups),
                    'username': self._extract_username(groups)
                }
        return None
    
    def _detect_sudo_abuse(self, line: str) -> Dict | None:
        """Detecta abuso de sudo"""
        for pattern in self.SUDO_ABUSE_PATTERNS:
            match = re.search(pattern, line, re.IGNORECASE)
            if match:
                groups = match.groups()
                return {
                    'alert_type': 'sudo_abuse',
                    'severity': 'critical',
                    'description': 'Tentativa suspeita de uso de sudo',
                    'ip_address': None,
                    'username': self._extract_username(groups)
                }
        return None
    
    def _extract_ip(self, groups: Tuple) -> str | None:
        """Extrai IP dos grupos capturados pelo regex"""
        ip_pattern = r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}'
        for group in groups:
            if group and re.match(ip_pattern, group):
                return group
        return None
    
    def _extract_username(self, groups: Tuple) -> str | None:
        """Extrai username dos grupos capturados pelo regex"""
        ip_pattern = r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}'
        for group in groups:
            if group and not re.match(ip_pattern, group):
                return group
        return None
    
    def _save_log(self, line: str) -> LogEntry:
        """Salva a linha de log no banco"""
        # Extrai informações básicas
        ip = self._extract_ip_from_line(line)
        username = self._extract_username_from_line(line)
        
        log = LogEntry(
            raw_log=line,
            ip_address=ip,
            username=username
        )
        self.db.add(log)
        return log
    
    def _create_alert(self, alert_data: Dict, raw_log: str) -> Alert:
        """Cria e salva um alerta no banco"""
        alert = Alert(
            alert_type=alert_data['alert_type'],
            severity=alert_data['severity'],
            description=alert_data['description'],
            ip_address=alert_data.get('ip_address'),
            username=alert_data.get('username'),
            raw_log=raw_log
        )
        self.db.add(alert)
        return alert
    
    def _extract_ip_from_line(self, line: str) -> str | None:
        """Extrai IP de qualquer parte da linha"""
        ip_pattern = r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}'
        match = re.search(ip_pattern, line)
        return match.group(0) if match else None
    
    def _extract_username_from_line(self, line: str) -> str | None:
        """Extrai username de qualquer parte da linha"""
        patterns = [
            r'user[=\s]+(\w+)',
            r'for\s+(?:invalid\s+)?user\s+(\w+)',
        ]
        for pattern in patterns:
            match = re.search(pattern, line, re.IGNORECASE)
            if match:
                return match.group(1)
        return None
    
    def get_all_alerts(self, limit: int = 100) -> List[Alert]:
        """Retorna todos os alertas salvos"""
        return self.db.query(Alert).order_by(Alert.detected_at.desc()).limit(limit).all()
    
    def get_alerts_by_type(self, alert_type: str) -> List[Alert]:
        """Retorna alertas de um tipo específico"""
        return self.db.query(Alert).filter(Alert.alert_type == alert_type).all()
