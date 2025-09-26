from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, BooleanField, TextAreaField, DecimalField, DateField, TelField, EmailField, SelectField
from wtforms.validators import DataRequired, Length, NumberRange, Email, Optional
from datetime import datetime

class LoginForm(FlaskForm):
    username = StringField('Usuário', validators=[DataRequired()])
    password = PasswordField('Senha', validators=[DataRequired()])
    remember_me = BooleanField('Lembrar-me')
    submit = SubmitField('Entrar')

class DonorLoginForm(FlaskForm):
    document = StringField('CPF/CNPJ', validators=[DataRequired()])
    email = EmailField('E-mail', validators=[DataRequired(), Email()])
    submit = SubmitField('Acessar Minhas Doações')

class CampaignForm(FlaskForm):
    name = StringField('Nome da Campanha', validators=[DataRequired(), Length(max=255)])
    description = TextAreaField('Descrição', validators=[DataRequired()])
    goal_amount = DecimalField('Meta de Arrecadação (R$)', validators=[DataRequired(), NumberRange(min=0.01)])
    start_date = DateField('Data de Início', validators=[DataRequired()], default=datetime.today)
    end_date = DateField('Data de Término', validators=[DataRequired()])
    submit = SubmitField('Salvar Campanha')

class DonorForm(FlaskForm):
    name = StringField('Nome Completo', validators=[DataRequired(), Length(max=255)])
    email = EmailField('E-mail', validators=[Optional(), Email()])
    phone = StringField('Telefone', validators=[Optional(), Length(max=20)])
    document = StringField('CPF/CNPJ', validators=[Optional(), Length(max=20)])
    address = TextAreaField('Endereço', validators=[Optional()])
    submit = SubmitField('Salvar Doador')

class DonationForm(FlaskForm):
    donor_id = SelectField('Doador', coerce=int, validators=[DataRequired()])
    campaign_id = SelectField('Campanha', coerce=int, validators=[DataRequired()])
    amount = DecimalField('Valor da Doação (R$)', validators=[DataRequired(), NumberRange(min=0.01)])
    payment_method = SelectField('Método de Pagamento', 
        choices=[
            ('pix', 'PIX'),
            ('credit_card', 'Cartão de Crédito'),
            ('debit_card', 'Cartão de Débito'),
            ('cash', 'Dinheiro'),
            ('transfer', 'Transferência Bancária')
        ], 
        validators=[DataRequired()])
    donation_date = DateField('Data da Doação', validators=[DataRequired()], default=datetime.today)
    status = SelectField('Status', 
        choices=[
            ('pending', 'Pendente'),
            ('completed', 'Concluída'),
            ('cancelled', 'Cancelada')
        ], 
        default='completed')
    notes = TextAreaField('Observações', validators=[Optional()])
    submit = SubmitField('Registrar Doação')
