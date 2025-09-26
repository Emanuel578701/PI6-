from app import create_app
from app.models import Donation

app = create_app()

with app.app_context():
    donations = Donation.query.all()
    print(f"Total de doações: {len(donations)}")
    
    for donation in donations:
        print(f"Doação {donation.id}:")
        print(f"  Valor: R$ {donation.amount}")
        print(f"  Recibo: {donation.receipt_number}")
        print(f"  Status: {donation.status}")
        print("---")
