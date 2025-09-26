from app import create_app, db
from app.models import User

app = create_app()

with app.app_context():
    try:
        # Verificar se ja existe admin
        admin = User.query.filter_by(username='admin').first()
        
        if not admin:
            # Criar usuario admin
            admin = User(
                username='admin',
                email='admin@asilo.org',
                role='admin'
            )
            admin.set_password('admin123')
            
            db.session.add(admin)
            db.session.commit()
            print("USUARIO ADMIN CRIADO COM SUCESSO!")
            print("Usuario: admin")
            print("Senha: admin123")
            print("Email: admin@asilo.org")
        else:
            print("Usuario admin ja existe")
            
    except Exception as e:
        print("ERRO AO CRIAR ADMIN:", str(e))
