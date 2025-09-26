from app import create_app
from app.models import Donation

app = create_app()

with app.app_context():
    donations = Donation.query.all()
    print(f"Total de doações no sistema: {len(donations)}")
    print("=" * 50)
    
    for i, donation in enumerate(donations, 1):
        print(f"Doação {i}:")
        print(f"  ID: {donation.id}")
        print(f"  Doador: {donation.donor.name} (ID: {donation.donor_id})")
        print(f"  Valor: R$ {donation.amount}")
        print(f"  Status: {donation.status}")
        print(f"  Recibo: {donation.receipt_number}")
        print(f"  Data: {donation.donation_date}")
        print("-" * 30)
