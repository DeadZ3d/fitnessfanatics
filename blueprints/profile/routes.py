from flask import Blueprint, flash, redirect, render_template, url_for
from flask_login import current_user, login_required

from blueprints.profile.edit_profile_form import EditProfileForm
from blueprints.profile.profile_page_setup import get_profile_page_data
from functions.update_profile import update_profile

profile_bp = Blueprint('profile', __name__)


@profile_bp.route('/profile')
@login_required
def profile():
    user_id = int(current_user.get_id())

    page_data = get_profile_page_data(user_id)

    return render_template('profile/profile.html',**page_data)



@profile_bp.route('/profile/edit', methods=['GET', 'POST'])
@login_required
def edit_profile():

    user_id = int(current_user.get_id())

    form = EditProfileForm(user_id)

    # Load the user's current information when opening the page.
    if not form.is_submitted():

        page_data = get_profile_page_data(user_id)

        if page_data['user'] is None:
            return redirect(url_for('error.404'))

        form.first_name.data = page_data['user'].first_name
        form.last_name.data = page_data['user'].last_name
        form.gender.data = page_data['user'].gender
        form.age.data = page_data['user'].age
        form.weight.data = page_data['user'].weight
        form.height.data = page_data['user'].height
        form.email.data = page_data['email']

    # Validate and process the submitted form.
    if form.validate_on_submit():

        success, message = update_profile(user_id, form)

        if success:
            flash(message, 'success')
            return redirect(url_for('profile.profile'))

        flash(message, 'danger')

    return render_template(
        'profile/edit_profile.html', form=form)
