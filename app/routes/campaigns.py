from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.models import Campaign
from app.forms import CampaignForm
from app import db
from datetime import datetime

bp = Blueprint('campaigns', __name__, url_prefix='/admin')

@bp.route('/campanhas')
@login_required
def list_campaigns():
    campaigns = Campaign.query.order_by(Campaign.created_at.desc()).all()
    return render_template('campaigns/list.html', campaigns=campaigns)

@bp.route('/campanhas/nova', methods=['GET', 'POST'])
@login_required
def create_campaign():
    form = CampaignForm()
    
    if form.validate_on_submit():
        campaign = Campaign(
            name=form.name.data,
            description=form.description.data,
            goal_amount=form.goal_amount.data,
            start_date=form.start_date.data,
            end_date=form.end_date.data
        )
        
        db.session.add(campaign)
        db.session.commit()
        
        flash('Campanha criada com sucesso!', 'success')
        return redirect(url_for('campaigns.list_campaigns'))
    
    return render_template('campaigns/form.html', form=form, title='Nova Campanha')

@bp.route('/campanhas/<int:id>/editar', methods=['GET', 'POST'])
@login_required
def edit_campaign(id):
    campaign = Campaign.query.get_or_404(id)
    form = CampaignForm(obj=campaign)
    
    if form.validate_on_submit():
        campaign.name = form.name.data
        campaign.description = form.description.data
        campaign.goal_amount = form.goal_amount.data
        campaign.start_date = form.start_date.data
        campaign.end_date = form.end_date.data
        campaign.updated_at = datetime.utcnow()
        
        db.session.commit()
        flash('Campanha atualizada com sucesso!', 'success')
        return redirect(url_for('campaigns.list_campaigns'))
    
    return render_template('campaigns/form.html', form=form, title='Editar Campanha', campaign=campaign)

@bp.route('/campanhas/<int:id>/excluir', methods=['POST'])
@login_required
def delete_campaign(id):
    campaign = Campaign.query.get_or_404(id)
    db.session.delete(campaign)
    db.session.commit()
    flash('Campanha excluída com sucesso!', 'success')
    return redirect(url_for('campaigns.list_campaigns'))

@bp.route('/campanhas/<int:id>')
@login_required
def view_campaign(id):
    campaign = Campaign.query.get_or_404(id)
    return render_template('campaigns/view.html', campaign=campaign)
