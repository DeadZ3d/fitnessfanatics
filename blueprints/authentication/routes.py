from flask import Blueprint, flash, redirect, render_template, url_for
from flask_login import login_required, login_user, logout_user

from blueprints.authentication.login_form import LoginForm
from blueprints.authentication.register_form import RegisterForm
from functions.login_form_validation import login_form_validation
from functions.register_form_validation import register_form_validation

authentication_bp = Blueprint('authentication', __name__)


@authentication_bp.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()

    if form.validate_on_submit():
        user = login_form_validation(
            form.email.data,
            form.password.data )

        if user is not None:
            login_user(user)

            flash('You are now logged in!', 'success')
            return redirect(url_for('home.home'))

        flash('Invalid username or password.', 'error')

    return render_template('account_setup/login.html', form=form)



@authentication_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('authentication.login'))


@authentication_bp.route('/register', methods=['GET', 'POST'])
def register():

    form = RegisterForm()

    if form.validate_on_submit():
        success, message = register_form_validation(form)

        if success:
            flash(message, 'success')
            return redirect(url_for('authentication.login'))
        flash(message, 'danger')

    return render_template('account_setup/register.html', form=form)

