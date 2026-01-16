"""
Testes para o módulo analyzer
Testa detecção de ameaças com regex
"""
import pytest
from app.analyzer import LogAnalyzer
from app.database import SessionLocal
from app.models import Alert


@pytest.fixture
def db_session():
    """Cria sessão de banco para testes"""
    db = SessionLocal()
    yield db
    # Limpa alertas de teste
    db.query(Alert).delete()
    db.commit()
    db.close()


@pytest.fixture
def analyzer(db_session):
    """Cria instância do analyzer"""
    return LogAnalyzer(db_session)


class TestBruteForceDetection:
    """Testes de detecção de força bruta"""
    
    def test_detect_failed_password(self, analyzer):
        """Testa detecção de senha falhada"""
        log = "Jan 15 10:30:45 server sshd[1234]: Failed password for admin from 192.168.1.100 port 22 ssh2"
        alert = analyzer._detect_brute_force(log)
        
        assert alert is not None
        assert alert['alert_type'] == 'brute_force'
        assert alert['severity'] == 'high'
        assert alert['ip_address'] == '192.168.1.100'
    
    def test_detect_authentication_failure(self, analyzer):
        """Testa falha de autenticação"""
        log = "Jan 15 10:30:45 server sshd: authentication failure rhost=10.0.0.5 user=john"
        alert = analyzer._detect_brute_force(log)
        
        assert alert is not None
        assert alert['alert_type'] == 'brute_force'
        assert '10.0.0.5' in alert['ip_address']
    
    def test_detect_max_attempts(self, analyzer):
        """Testa máximo de tentativas excedido"""
        log = "Jan 15 10:30:45 server sshd: maximum authentication attempts exceeded from 192.168.1.50"
        alert = analyzer._detect_brute_force(log)
        
        assert alert is not None
        assert alert['severity'] == 'high'
    
    def test_no_brute_force_in_normal_log(self, analyzer):
        """Log normal não deve gerar alerta"""
        log = "Jan 15 10:30:45 server systemd: Started session."
        alert = analyzer._detect_brute_force(log)
        
        assert alert is None


class TestInvalidUserDetection:
    """Testes de detecção de usuário inválido"""
    
    def test_detect_invalid_user(self, analyzer):
        """Testa detecção de usuário inválido"""
        log = "Jan 15 10:30:45 server sshd[1234]: Invalid user hacker from 10.0.0.50 port 22"
        alert = analyzer._detect_invalid_user(log)
        
        assert alert is not None
        assert alert['alert_type'] == 'invalid_user'
        assert alert['severity'] == 'medium'
        assert alert['username'] == 'hacker'
        assert alert['ip_address'] == '10.0.0.50'
    
    def test_detect_illegal_user(self, analyzer):
        """Testa detecção de usuário ilegal"""
        log = "Jan 15 10:30:45 server sshd: Illegal user test from 192.168.1.200"
        alert = analyzer._detect_invalid_user(log)
        
        assert alert is not None
        assert alert['alert_type'] == 'invalid_user'
    
    def test_no_invalid_user_alert(self, analyzer):
        """Log sem usuário inválido"""
        log = "Jan 15 10:30:45 server sshd: Accepted publickey for admin"
        alert = analyzer._detect_invalid_user(log)
        
        assert alert is None


class TestSudoAbuseDetection:
    """Testes de detecção de abuso de sudo"""
    
    def test_detect_not_in_sudoers(self, analyzer):
        """Testa usuário não autorizado no sudo"""
        log = "Jan 15 10:30:45 server sudo: john : user NOT in sudoers"
        alert = analyzer._detect_sudo_abuse(log)
        
        assert alert is not None
        assert alert['alert_type'] == 'sudo_abuse'
        assert alert['severity'] == 'critical'
        assert alert['username'] == 'john'
    
    def test_detect_sudo_auth_failure(self, analyzer):
        """Testa falha de autenticação no sudo"""
        log = "Jan 15 10:30:45 server sudo: pam_unix authentication failure user=alice"
        alert = analyzer._detect_sudo_abuse(log)
        
        assert alert is not None
        assert alert['severity'] == 'critical'
    
    def test_detect_incorrect_password(self, analyzer):
        """Testa 3 tentativas incorretas"""
        log = "Jan 15 10:30:45 server sudo: bob : 3 incorrect password attempts"
        alert = analyzer._detect_sudo_abuse(log)
        
        assert alert is not None
        assert alert['username'] == 'bob'


class TestLogAnalysis:
    """Testes do fluxo completo de análise"""
    
    def test_analyze_multiple_logs(self, analyzer, db_session):
        """Testa análise de múltiplos logs"""
        content = """
Failed password for root from 192.168.1.100 port 22
Invalid user hacker from 10.0.0.5 port 22
sudo: john : user NOT in sudoers
Failed password for admin from 192.168.1.100 port 22
        """
        
        result = analyzer.analyze_log_content(content)
        
        assert result['total_lines'] == 5  # 4 logs + 1 linha vazia
        assert result['alerts_found'] == 4
        assert result['brute_force_count'] == 2
        assert result['invalid_user_count'] == 1
        assert result['sudo_abuse_count'] == 1
        
        # Verifica se salvou no banco
        alerts = db_session.query(Alert).all()
        assert len(alerts) == 4
    
    def test_analyze_empty_content(self, analyzer):
        """Testa análise de conteúdo vazio"""
        result = analyzer.analyze_log_content("")
        
        assert result['total_lines'] == 1
        assert result['alerts_found'] == 0
    
    def test_extract_ip_from_line(self, analyzer):
        """Testa extração de IP"""
        log = "Failed password from 192.168.1.100 port 22"
        ip = analyzer._extract_ip_from_line(log)
        
        assert ip == "192.168.1.100"
    
    def test_extract_username_from_line(self, analyzer):
        """Testa extração de username"""
        log = "Failed password for admin from 192.168.1.100"
        username = analyzer._extract_username_from_line(log)
        
        assert username == "admin"
    
    def test_no_ip_in_log(self, analyzer):
        """Testa log sem IP"""
        log = "System started successfully"
        ip = analyzer._extract_ip_from_line(log)
        
        assert ip is None
