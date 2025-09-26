from app import create_app, db
from app.models import User, Campaign, Donor, Donation

app = create_app()

with app.app_context():
    try:
        # Testar consultas basicas
        users_count = User.query.count()
        campaigns_count = Campaign.query.count()
        
        print("SISTEMA CONFIGURADO COM SUCESSO!")
        print(f"Usuarios no sistema: {users_count}")
        print(f"Campanhas cadastradas: {campaigns_count}")
        print("PRONTO PARA USAR!")
        
    except Exception as e:
        print("ERRO NO TESTE FINAL:", str(e))
