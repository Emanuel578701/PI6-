from flask import Flask, render_template, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, current_user
from flask_migrate import Migrate
from flask_bootstrap import Bootstrap
from config import config

db = SQLAlchemy()
login_manager = LoginManager()
migrate = Migrate()
bootstrap = Bootstrap()

def create_app(config_name='default'):
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    
    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)
    bootstrap.init_app(app)
    
    # Login manager configuration
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Por favor, faça login para acessar esta página.'
    login_manager.login_message_category = 'info'
    
    # User loader
    from app.models import User
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))
    
    # Register blueprints
    from app.routes import main, auth, campaigns, donors, donations, donor_area
    app.register_blueprint(main.bp)
    app.register_blueprint(auth.bp)
    app.register_blueprint(campaigns.bp)
    app.register_blueprint(donors.bp)
    app.register_blueprint(donations.bp)
    app.register_blueprint(donor_area.bp)
    
    # Rotas básicas
    @app.route('/')
    def index():
        return render_template('index.html')
    
    @app.route('/transparencia')
    def transparencia():
        from app.models import Campaign
        campaigns = Campaign.query.filter_by(status='active').all()
        return render_template('transparencia.html', campaigns=campaigns)
    
    @app.route('/como-ajudar')
    def como_ajudar():
        return render_template('como_ajudar.html')
    
    # Rota de dashboard COM DADOS REAIS
    @app.route('/dashboard')
    @login_required
    def dashboard():
        from app.models import Campaign, Donor, Donation
        from datetime import datetime
        
        # Dados reais do banco
        active_campaigns_count = Campaign.query.filter_by(status='active').count()
        donors_count = Donor.query.count()
        
        # Total arrecadado (apenas doacoes concluidas)
        total_raised = db.session.query(db.func.sum(Donation.amount)).filter_by(status='completed').scalar() or 0
        
        # Doacoes de hoje
        today = datetime.today().date()
        today_donations_count = Donation.query.filter(
            Donation.donation_date == today,
            Donation.status == 'completed'
        ).count()
        
        # Ultimas 5 doacoes
        recent_donations = Donation.query.order_by(Donation.donation_date.desc()).limit(5).all()
        
        return render_template('dashboard.html',
                             active_campaigns_count=active_campaigns_count,
                             donors_count=donors_count,
                             total_raised=total_raised,
                             today_donations_count=today_donations_count,
                             recent_donations=recent_donations)
    
    return app

# Import para evitar circular imports
from flask_login import login_required
