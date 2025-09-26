from app import create_app, db
from app.models import User, Campaign, Donor, Donation

app = create_app()

with app.app_context():
    try:
        # Criar todas as tabelas
        db.create_all()
        print("TABELAS CRIADAS COM SUCESSO!")
        
        # Listar tabelas criadas
        print("TABELAS NO BANCO:")
        for table in db.metadata.tables:
            print(f"  - {table}")

        print("\nPROXIMOS PASSOS:")
        print("1. Criar usuario administrador")
        print("2. Iniciar o servidor Flask")
        print("3. Acessar http://localhost:5000")

    except Exception as e:
        print("ERRO AO CRIAR TABELAS:", str(e))
