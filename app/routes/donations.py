from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify, send_file, session
from flask_login import login_required, current_user
from app.models import Donation, Donor, Campaign
from app.forms import DonationForm
from app import db
from datetime import datetime
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
import io

bp = Blueprint('donations', __name__, url_prefix='/admin')

@bp.route('/doacoes')
@login_required
def list_donations():
    page = request.args.get('page', 1, type=int)
    campaign_id = request.args.get('campaign_id', type=int)
    donor_id = request.args.get('donor_id', type=int)
    status = request.args.get('status', '')
    
    query = Donation.query
    
    # Filtros
    if campaign_id:
        query = query.filter_by(campaign_id=campaign_id)
    if donor_id:
        query = query.filter_by(donor_id=donor_id)
    if status:
        query = query.filter_by(status=status)
    
    donations = query.order_by(Donation.donation_date.desc()).paginate(
        page=page, per_page=15, error_out=False
    )
    
    campaigns = Campaign.query.all()
    donors = Donor.query.all()
    
    return render_template('donations/list.html', 
                         donations=donations,
                         campaigns=campaigns,
                         donors=donors,
                         campaign_id=campaign_id,
                         donor_id=donor_id,
                         status=status)

@bp.route('/doacoes/nova', methods=['GET', 'POST'])
@login_required
def create_donation():
    form = DonationForm()
    
    # Preencher choices dos selects
    form.donor_id.choices = [(d.id, d.name) for d in Donor.query.order_by(Donor.name).all()]
    form.campaign_id.choices = [(c.id, c.name) for c in Campaign.query.filter_by(status='active').all()]
    
    if form.validate_on_submit():
        donation = Donation(
            donor_id=form.donor_id.data,
            campaign_id=form.campaign_id.data,
            amount=form.amount.data,
            payment_method=form.payment_method.data,
            donation_date=form.donation_date.data,
            status=form.status.data,
            notes=form.notes.data
        )
        
        db.session.add(donation)
        db.session.commit()
        
        # Se a doação foi concluída, atualizar o valor arrecadado da campanha
        if donation.status == 'completed':
            update_campaign_amount(donation.campaign_id)
            donation.generate_receipt_number()
            db.session.commit()
        
        flash('Doação registrada com sucesso!', 'success')
        return redirect(url_for('donations.list_donations'))
    
    return render_template('donations/form.html', form=form, title='Nova Doação')

@bp.route('/doacoes/<int:id>/editar', methods=['GET', 'POST'])
@login_required
def edit_donation(id):
    donation = Donation.query.get_or_404(id)
    form = DonationForm(obj=donation)
    
    # Preencher choices dos selects
    form.donor_id.choices = [(d.id, d.name) for d in Donor.query.order_by(Donor.name).all()]
    form.campaign_id.choices = [(c.id, c.name) for c in Campaign.query.all()]
    
    old_status = donation.status
    old_campaign_id = donation.campaign_id
    old_amount = donation.amount
    
    if form.validate_on_submit():
        donation.donor_id = form.donor_id.data
        donation.campaign_id = form.campaign_id.data
        donation.amount = form.amount.data
        donation.payment_method = form.payment_method.data
        donation.donation_date = form.donation_date.data
        donation.status = form.status.data
        donation.notes = form.notes.data
        
        db.session.commit()
        
        # Atualizar valores das campanhas se necessário
        if (old_status != donation.status or 
            old_campaign_id != donation.campaign_id or
            old_amount != donation.amount):
            update_campaign_amount(old_campaign_id)
            update_campaign_amount(donation.campaign_id)
        
        flash('Doação atualizada com sucesso!', 'success')
        return redirect(url_for('donations.list_donations'))
    
    return render_template('donations/form.html', form=form, title='Editar Doação', donation=donation)

@bp.route('/doacoes/<int:id>/excluir', methods=['POST'])
@login_required
def delete_donation(id):
    donation = Donation.query.get_or_404(id)
    campaign_id = donation.campaign_id
    
    db.session.delete(donation)
    db.session.commit()
    
    # Atualizar valor da campanha
    update_campaign_amount(campaign_id)
    
    flash('Doação excluída com sucesso!', 'success')
    return redirect(url_for('donations.list_donations'))

@bp.route('/doacoes/<int:id>/recibo')
def generate_receipt(id):
    # Verificar permissões: admin logado OU doador na sessão
    is_admin = current_user.is_authenticated
    is_donor = 'donor_id' in session
    
    if not is_admin and not is_donor:
        flash('Acesso não autorizado.', 'danger')
        return redirect(url_for('index'))
    
    donation = Donation.query.get_or_404(id)
    
    # Se for doador, verificar se a doação é dele
    if is_donor and not is_admin:
        if donation.donor_id != session['donor_id']:
            flash('Acesso não autorizado.', 'danger')
            return redirect(url_for('donor_area.my_donations'))
    
    try:
        # Gerar número do recibo se não existir
        if not donation.receipt_number:
            date_str = datetime.now().strftime('%Y%m%d')
            donation.receipt_number = f'RC-{date_str}-{donation.id:04d}'
            donation.receipt_issued_at = datetime.utcnow()
            db.session.commit()
        
        # Criar PDF
        buffer = io.BytesIO()
        doc = canvas.Canvas(buffer, pagesize=A4)
        width, height = A4
        
        # Configurações
        doc.setTitle(f"Recibo {donation.receipt_number}")
        
        # Cabeçalho
        doc.setFont("Helvetica-Bold", 16)
        doc.drawString(2*cm, height-2*cm, "RECIBO DE DOAÇÃO")
        
        doc.setFont("Helvetica", 10)
        doc.drawString(2*cm, height-2.5*cm, f"Nº: {donation.receipt_number}")
        doc.drawString(2*cm, height-3*cm, f"Data de Emissão: {datetime.now().strftime('%d/%m/%Y às %H:%M')}")
        
        # Linha separadora
        doc.line(2*cm, height-3.5*cm, width-2*cm, height-3.5*cm)
        
        # Corpo do recibo
        y_pos = height - 5*cm
        
        doc.setFont("Helvetica-Bold", 12)
        doc.drawString(2*cm, y_pos, "Declaramos ter recebido de:")
        doc.setFont("Helvetica", 12)
        doc.drawString(2*cm, y_pos-0.7*cm, donation.donor.name)
        
        if donation.donor.document:
            doc.drawString(2*cm, y_pos-1.4*cm, f"Documento: {donation.donor.document}")
        
        doc.setFont("Helvetica-Bold", 12)
        doc.drawString(2*cm, y_pos-2.5*cm, "A importância de:")
        doc.setFont("Helvetica", 12)
        doc.drawString(2*cm, y_pos-3.2*cm, f"R$ {donation.amount:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'))
        
        doc.setFont("Helvetica-Bold", 12)
        doc.drawString(2*cm, y_pos-4.2*cm, "Referente à campanha:")
        doc.setFont("Helvetica", 12)
        doc.drawString(2*cm, y_pos-4.9*cm, donation.campaign.name)
        
        doc.setFont("Helvetica-Bold", 12)
        doc.drawString(2*cm, y_pos-5.9*cm, "Data da doação:")
        doc.setFont("Helvetica", 12)
        doc.drawString(2*cm, y_pos-6.6*cm, donation.donation_date.strftime('%d/%m/%Y'))
        
        # Método de pagamento
        doc.setFont("Helvetica-Bold", 12)
        doc.drawString(2*cm, y_pos-7.6*cm, "Forma de pagamento:")
        doc.setFont("Helvetica", 12)
        payment_methods = {
            'pix': 'PIX',
            'credit_card': 'Cartão de Crédito', 
            'debit_card': 'Cartão de Débito',
            'cash': 'Dinheiro',
            'transfer': 'Transferência Bancária'
        }
        doc.drawString(2*cm, y_pos-8.3*cm, payment_methods.get(donation.payment_method, donation.payment_method))
        
        # Rodapé
        doc.line(2*cm, 3*cm, width-2*cm, 3*cm)
        doc.setFont("Helvetica", 10)
        doc.drawString(2*cm, 2.5*cm, "Asilo de Mendigos de Pelotas")
        doc.drawString(2*cm, 2*cm, "Sistema de Gestão de Doações - Documento válido para declaração de IR")
        
        doc.showPage()
        doc.save()
        
        buffer.seek(0)
        
        return send_file(
            buffer,
            as_attachment=True,
            download_name=f"recibo_{donation.receipt_number}.pdf",
            mimetype='application/pdf'
        )
        
    except Exception as e:
        flash(f'Erro ao gerar recibo: {str(e)}', 'danger')
        if current_user.is_authenticated:
            return redirect(url_for('donations.list_donations'))
        else:
            return redirect(url_for('donor_area.my_donations'))

@bp.route('/api/doacoes/estatisticas')
@login_required
def get_statistics():
    total_donations = Donation.query.filter_by(status='completed').count()
    total_amount = db.session.query(db.func.sum(Donation.amount)).filter_by(status='completed').scalar() or 0
    today_donations = Donation.query.filter(
        Donation.donation_date == datetime.today(),
        Donation.status == 'completed'
    ).count()
    
    return jsonify({
        'total_donations': total_donations,
        'total_amount': float(total_amount),
        'today_donations': today_donations
    })

def update_campaign_amount(campaign_id):
    """Atualiza o valor arrecadado de uma campanha"""
    campaign = Campaign.query.get(campaign_id)
    if campaign:
        total_donations = db.session.query(db.func.sum(Donation.amount)).filter(
            Donation.campaign_id == campaign_id,
            Donation.status == 'completed'
        ).scalar() or 0
        campaign.current_amount = total_donations
        db.session.commit()