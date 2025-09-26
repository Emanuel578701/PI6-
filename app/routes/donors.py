from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app.models import Donor, Donation
from app.forms import DonorForm
from app import db

bp = Blueprint('donors', __name__, url_prefix='/admin')

@bp.route('/doadores')
@login_required
def list_donors():
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    
    query = Donor.query
    
    if search:
        query = query.filter(
            Donor.name.ilike(f'%{search}%') | 
            Donor.email.ilike(f'%{search}%') |
            Donor.document.ilike(f'%{search}%')
        )
    
    donors = query.order_by(Donor.name).paginate(
        page=page, per_page=10, error_out=False
    )
    
    return render_template('donors/list.html', donors=donors, search=search)

@bp.route('/doadores/novo', methods=['GET', 'POST'])
@login_required
def create_donor():
    form = DonorForm()
    
    if form.validate_on_submit():
        # Verificar se email já existe
        if form.email.data and Donor.query.filter_by(email=form.email.data).first():
            flash('Já existe um doador com este e-mail.', 'danger')
            return render_template('donors/form.html', form=form, title='Novo Doador')
        
        # Verificar se documento já existe
        if form.document.data and Donor.query.filter_by(document=form.document.data).first():
            flash('Já existe um doador com este CPF/CNPJ.', 'danger')
            return render_template('donors/form.html', form=form, title='Novo Doador')
        
        donor = Donor(
            name=form.name.data,
            email=form.email.data or None,
            phone=form.phone.data or None,
            document=form.document.data or None,
            address=form.address.data or None,
            user_id=current_user.id
        )
        
        db.session.add(donor)
        db.session.commit()
        
        flash('Doador cadastrado com sucesso!', 'success')
        return redirect(url_for('donors.list_donors'))
    
    return render_template('donors/form.html', form=form, title='Novo Doador')

@bp.route('/doadores/<int:id>/editar', methods=['GET', 'POST'])
@login_required
def edit_donor(id):
    donor = Donor.query.get_or_404(id)
    form = DonorForm(obj=donor)
    
    if form.validate_on_submit():
        # Verificar se email já existe (excluindo o atual)
        if (form.email.data and 
            Donor.query.filter(Donor.email == form.email.data, Donor.id != id).first()):
            flash('Já existe um doador com este e-mail.', 'danger')
            return render_template('donors/form.html', form=form, title='Editar Doador', donor=donor)
        
        # Verificar se documento já existe (excluindo o atual)
        if (form.document.data and 
            Donor.query.filter(Donor.document == form.document.data, Donor.id != id).first()):
            flash('Já existe um doador com este CPF/CNPJ.', 'danger')
            return render_template('donors/form.html', form=form, title='Editar Doador', donor=donor)
        
        donor.name = form.name.data
        donor.email = form.email.data or None
        donor.phone = form.phone.data or None
        donor.document = form.document.data or None
        donor.address = form.address.data or None
        
        db.session.commit()
        flash('Doador atualizado com sucesso!', 'success')
        return redirect(url_for('donors.list_donors'))
    
    return render_template('donors/form.html', form=form, title='Editar Doador', donor=donor)

@bp.route('/doadores/<int:id>/excluir', methods=['POST'])
@login_required
def delete_donor(id):
    donor = Donor.query.get_or_404(id)
    
    # Verificar se há doações associadas
    if donor.donations.count() > 0:
        flash('Não é possível excluir este doador pois existem doações associadas.', 'danger')
        return redirect(url_for('donors.list_donors'))
    
    db.session.delete(donor)
    db.session.commit()
    flash('Doador excluído com sucesso!', 'success')
    return redirect(url_for('donors.list_donors'))

@bp.route('/doadores/<int:id>')
@login_required
def view_donor(id):
    donor = Donor.query.get_or_404(id)
    donations = donor.donations.order_by(Donation.donation_date.desc()).all()
    
    return render_template('donors/view.html', donor=donor, donations=donations)

@bp.route('/api/doadores/search')
@login_required
def search_donors():
    search = request.args.get('q', '')
    donors = Donor.query.filter(Donor.name.ilike(f'%{search}%')).limit(10).all()
    
    results = [{'id': d.id, 'text': f'{d.name} ({d.document or "Sem documento"})'} for d in donors]
    return jsonify(results)
