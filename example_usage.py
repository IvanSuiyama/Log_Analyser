"""
Exemplo de como usar a API
"""
import requests

# URL da API
BASE_URL = "http://localhost:8000"

# Exemplo de log para análise
log_content = """
Jan 15 10:30:45 server sshd[1234]: Failed password for root from 192.168.1.100 port 22 ssh2
Jan 15 10:30:50 server sshd[1235]: Invalid user hacker from 10.0.0.50 port 22
Jan 15 10:31:00 server sudo: john : user NOT in sudoers ; TTY=pts/0 ; PWD=/home/john ; USER=root ; COMMAND=/bin/bash
Jan 15 10:31:15 server sshd[1236]: Failed password for admin from 192.168.1.100 port 22 ssh2
Jan 15 10:31:20 server sshd[1237]: Invalid user test from 192.168.1.200 port 22
"""

def analyze_logs():
    """Envia logs para análise"""
    print("🔍 Analisando logs...\n")
    
    response = requests.post(
        f"{BASE_URL}/analyze",
        json={"content": log_content}
    )
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ Análise completa!")
        print(f"📊 Total de linhas: {result['total_lines']}")
        print(f"⚠️  Alertas encontrados: {result['alerts_found']}")
        print(f"   - Força bruta: {result['brute_force_count']}")
        print(f"   - Usuário inválido: {result['invalid_user_count']}")
        print(f"   - Abuso de sudo: {result['sudo_abuse_count']}\n")
        
        print("🚨 Alertas detectados:")
        for alert in result['alerts']:
            print(f"  - [{alert['severity'].upper()}] {alert['alert_type']}: {alert['description']}")
            if alert['ip_address']:
                print(f"    IP: {alert['ip_address']}")
            if alert['username']:
                print(f"    Usuário: {alert['username']}")
            print()
    else:
        print(f"❌ Erro: {response.status_code}")

def get_statistics():
    """Busca estatísticas"""
    print("\n📈 Estatísticas:")
    response = requests.get(f"{BASE_URL}/stats")
    
    if response.status_code == 200:
        stats = response.json()
        print(f"  Total de alertas: {stats['total_alerts']}")
        print(f"  Força bruta: {stats['brute_force']}")
        print(f"  Usuário inválido: {stats['invalid_user']}")
        print(f"  Abuso de sudo: {stats['sudo_abuse']}")

def get_all_alerts():
    """Lista todos os alertas"""
    print("\n📋 Listando alertas:")
    response = requests.get(f"{BASE_URL}/alerts?limit=10")
    
    if response.status_code == 200:
        alerts = response.json()
        for alert in alerts[:5]:  # Mostra apenas os 5 primeiros
            print(f"  ID {alert['id']}: [{alert['severity']}] {alert['alert_type']} - {alert['username'] or 'N/A'}")

if __name__ == "__main__":
    print("=" * 60)
    print("🔒 Security Log Analyzer - Exemplo de Uso")
    print("=" * 60)
    
    # 1. Analisar logs
    analyze_logs()
    
    # 2. Ver estatísticas
    get_statistics()
    
    # 3. Listar alertas
    get_all_alerts()
    
    print("\n✅ Exemplo concluído!")
    print("💡 Acesse http://localhost:8000/docs para ver a documentação completa")
