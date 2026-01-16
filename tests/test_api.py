"""
Testes para os endpoints da API
Testa rotas e validação de dados
"""
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine

# Cria as tabelas para teste
Base.metadata.create_all(bind=engine)

client = TestClient(app)


class TestHealthEndpoints:
    """Testes de endpoints básicos"""
    
    def test_root_endpoint(self):
        """Testa endpoint raiz"""
        response = client.get("/")
        
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "endpoints" in data
    
    def test_stats_endpoint(self):
        """Testa endpoint de estatísticas"""
        response = client.get("/stats")
        
        assert response.status_code == 200
        data = response.json()
        assert "total_alerts" in data
        assert "brute_force" in data
        assert "invalid_user" in data
        assert "sudo_abuse" in data


class TestAnalyzeEndpoint:
    """Testes do endpoint de análise"""
    
    def test_analyze_valid_log(self):
        """Testa análise com log válido"""
        payload = {
            "content": "Failed password for root from 192.168.1.100 port 22"
        }
        response = client.post("/analyze", json=payload)
        
        assert response.status_code == 200
        data = response.json()
        assert data['total_lines'] >= 1
        assert data['alerts_found'] >= 1
        assert 'alerts' in data
    
    def test_analyze_multiple_threats(self):
        """Testa análise com múltiplas ameaças"""
        payload = {
            "content": """
Failed password for admin from 192.168.1.100 port 22
Invalid user hacker from 10.0.0.5 port 22
sudo: john : user NOT in sudoers
            """
        }
        response = client.post("/analyze", json=payload)
        
        assert response.status_code == 200
        data = response.json()
        assert data['alerts_found'] >= 3
        assert data['brute_force_count'] >= 1
        assert data['invalid_user_count'] >= 1
        assert data['sudo_abuse_count'] >= 1
    
    def test_analyze_empty_content(self):
        """Testa análise com conteúdo vazio - deve falhar"""
        payload = {"content": ""}
        response = client.post("/analyze", json=payload)
        
        # Pode retornar 422 (validação) ou 200 com 0 alertas
        assert response.status_code in [200, 422]
    
    def test_analyze_invalid_payload(self):
        """Testa com payload inválido"""
        payload = {"wrong_field": "value"}
        response = client.post("/analyze", json=payload)
        
        assert response.status_code == 422  # Validation error


class TestAlertsEndpoints:
    """Testes dos endpoints de alertas"""
    
    def test_get_all_alerts(self):
        """Testa buscar todos os alertas"""
        response = client.get("/alerts")
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    
    def test_get_alerts_with_limit(self):
        """Testa buscar com limite"""
        response = client.get("/alerts?limit=5")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) <= 5
    
    def test_get_alerts_by_type_brute_force(self):
        """Testa filtrar por tipo: brute_force"""
        # Primeiro cria um alerta
        payload = {"content": "Failed password for root from 192.168.1.100"}
        client.post("/analyze", json=payload)
        
        # Busca alertas de brute force
        response = client.get("/alerts/brute_force")
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    
    def test_get_alerts_by_type_invalid_user(self):
        """Testa filtrar por tipo: invalid_user"""
        response = client.get("/alerts/invalid_user")
        
        assert response.status_code == 200
        assert isinstance(response.json(), list)
    
    def test_get_alerts_by_type_sudo_abuse(self):
        """Testa filtrar por tipo: sudo_abuse"""
        response = client.get("/alerts/sudo_abuse")
        
        assert response.status_code == 200
        assert isinstance(response.json(), list)
    
    def test_get_alerts_invalid_type(self):
        """Testa filtrar com tipo inválido"""
        response = client.get("/alerts/invalid_type")
        
        assert response.status_code == 400  # Bad request


class TestResponseValidation:
    """Testes de validação de resposta"""
    
    def test_analyze_response_structure(self):
        """Testa estrutura da resposta de análise"""
        payload = {"content": "Failed password for admin from 192.168.1.100"}
        response = client.post("/analyze", json=payload)
        
        assert response.status_code == 200
        data = response.json()
        
        # Campos obrigatórios
        assert 'total_lines' in data
        assert 'alerts_found' in data
        assert 'brute_force_count' in data
        assert 'invalid_user_count' in data
        assert 'sudo_abuse_count' in data
        assert 'alerts' in data
        
        # Tipos corretos
        assert isinstance(data['total_lines'], int)
        assert isinstance(data['alerts_found'], int)
        assert isinstance(data['alerts'], list)
    
    def test_alert_response_structure(self):
        """Testa estrutura de um alerta"""
        # Cria alerta
        payload = {"content": "Failed password for root from 192.168.1.100"}
        response = client.post("/analyze", json=payload)
        data = response.json()
        
        if len(data['alerts']) > 0:
            alert = data['alerts'][0]
            
            # Campos obrigatórios
            assert 'id' in alert
            assert 'alert_type' in alert
            assert 'severity' in alert
            assert 'description' in alert
            assert 'raw_log' in alert
            assert 'detected_at' in alert


class TestErrorHandling:
    """Testes de tratamento de erros"""
    
    def test_missing_content_field(self):
        """Testa requisição sem campo content"""
        response = client.post("/analyze", json={})
        
        assert response.status_code == 422
    
    def test_wrong_content_type(self):
        """Testa content com tipo errado"""
        payload = {"content": 12345}  # Deve ser string
        response = client.post("/analyze", json=payload)
        
        assert response.status_code == 422
    
    def test_nonexistent_endpoint(self):
        """Testa endpoint inexistente"""
        response = client.get("/nonexistent")
        
        assert response.status_code == 404
