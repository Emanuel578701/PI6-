from app import create_app
from app.models import db

app = create_app()

with app.app_context():
    try:
        db.engine.connect()
        print("CONEXAO COM MYSQL BEM SUCEDIDA!")
    except Exception as e:
        print("ERRO NA CONEXAO COM MYSQL:")
        print("Mensagem:", str(e))
        print("Solucoes:")
        print("1. Verificar se MySQL esta instalado")
        print("2. Verificar usuario/senha no .env")
        print("3. Criar banco de dados manualmente")
