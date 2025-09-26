from app import create_app, db
from app.models import Donation
from datetime import datetime

app = create_app()

with app.app_context():
    # Encontrar doações sem recibo mas com status completed
    donations_to_fix = Donation.query.filter(
        Donation.receipt_number == None,
        Donation.status == 'completed'
    ).all()
    
    print(f"Doações para corrigir: {len(donations_to_fix)}")
    
    for donation in donations_to_fix:
        print(f"Corrigindo doação {donation.id} - {donation.donor.name}")
        
        # Gerar número do recibo usando a nova lógica
        date_str = datetime.now().strftime('%Y%m%d')
        donation.receipt_number = f'RC-{date_str}-{donation.id:04d}'
        donation.receipt_issued_at = datetime.utcnow()
        
        print(f"  → Novo recibo: {donation.receipt_number}")
    
    # Salvar alterações
    if donations_to_fix:
        db.session.commit()
        print("✅ Recibos gerados com sucesso!")
    else:
        print("ℹ️  Nenhuma doação precisa de correção")
    
    # Verificar resultado final
    print("\n" + "="*50)
    print("Status final das doações:")
    all_donations = Donation.query.all()
    for donation in all_donations:
        status = "✅" if donation.receipt_number else "❌"
        print(f"{status} Doação {donation.id}: {donation.receipt_number}")
