from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from app.models import User

bp = Blueprint('auth', __name__)

@bp.route('/login', methods=['GET', 'POST'])
def login():
    # Se já estiver logado, redireciona para dashboard
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))  # ← CORRIGIDO: sem 'main.'
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        remember_me = bool(request.form.get('remember_me'))
        
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            login_user(user, remember=remember_me)
            flash(f'Bem-vindo(a), {user.username}!', 'success')
            return redirect(url_for('dashboard'))  # ← CORRIGIDO: sem 'main.'
        else:
            flash('Usuário ou senha incorretos. Tente novamente.', 'danger')
    
    return render_template('auth/login.html')

@bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Você foi desconectado com sucesso.', 'info')
    return redirect(url_for('index'))
