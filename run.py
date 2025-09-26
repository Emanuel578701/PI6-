from app import create_app, db
from app.models import User, Campaign, Donor, Donation

app = create_app()

@app.shell_context_processor
def make_shell_context():
    return {
        'db': db, 
        'User': User, 
        'Campaign': Campaign, 
        'Donor': Donor, 
        'Donation': Donation
    }

if __name__ == '__main__':
    print("INICIANDO SISTEMA DE DOACOES...")
    print("URL: http://localhost:5000")
    print("Admin: admin / admin123")
    print("Pare o servidor com Ctrl+C")
    app.run(debug=True, host='0.0.0.0', port=5000)
