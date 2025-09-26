from flask import Blueprint, render_template, redirect, url_for, flash, request, session
from app.models import Donor, Donation
from app.forms import DonorLoginForm
from app import db

bp = Blueprint('donor_area', __name__)

@bp.route('/meu-acesso', methods=['GET', 'POST'])
def donor_login():
    # Se já estiver logado como doador, redireciona
    if 'donor_id' in session:
        return redirect(url_for('donor_area.my_donations'))
    
    form = DonorLoginForm()
    
    if form.validate_on_submit():
        # Limpar CPF/CNPJ (remover pontos, traços, etc.)
        document_clean = ''.join(filter(str.isdigit, form.document.data))
        
        # Buscar doador (comparando documentos limpos)
        donors = Donor.query.all()
        donor = None
        
        for d in donors:
            if d.document:
                donor_doc_clean = ''.join(filter(str.isdigit, d.document))
                if donor_doc_clean == document_clean and d.email.lower() == form.email.data.lower():
                    donor = d
                    break
        
        if donor:
            session['donor_id'] = donor.id
            session['donor_name'] = donor.name
            session['donor_document'] = donor.document
            flash(f'Bem-vindo(a), {donor.name}!', 'success')
            return redirect(url_for('donor_area.my_donations'))
        else:
            flash('CPF/CNPJ ou e-mail não encontrados. Verifique os dados ou entre em contato.', 'danger')
    
    return render_template('donor_area/login.html', form=form)

@bp.route('/minhas-doacoes')
def my_donations():
    if 'donor_id' not in session:
        flash('Por favor, faça login para acessar suas doações.', 'info')
        return redirect(url_for('donor_area.donor_login'))
    
    donor = Donor.query.get(session['donor_id'])
    if not donor:
        session.clear()
        flash('Doador não encontrado.', 'danger')
        return redirect(url_for('donor_area.donor_login'))
    
    donations = donor.donations.order_by(Donation.donation_date.desc()).all()
    
    return render_template('donor_area/my_donations.html', 
                         donor=donor, 
                         donations=donations)

@bp.route('/recibo/<int:donation_id>')
def donor_receipt(donation_id):
    if 'donor_id' not in session:
        flash('Por favor, faça login para acessar seus recibos.', 'info')
        return redirect(url_for('donor_area.donor_login'))
    
    donation = Donation.query.get(donation_id)
    
    # Verificar se a doação pertence ao doador
    if not donation or donation.donor_id != session['donor_id']:
        flash('Acesso não autorizado.', 'danger')
        return redirect(url_for('donor_area.my_donations'))
    
    # Redirecionar para a rota de recibo principal
    return redirect(url_for('donations.generate_receipt', id=donation_id))

@bp.route('/sair')
def donor_logout():
    session.pop('donor_id', None)
    session.pop('donor_name', None)
    session.pop('donor_document', None)
    flash('Você saiu da sua área de doador.', 'info')
    return redirect(url_for('index'))
