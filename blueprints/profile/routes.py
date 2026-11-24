from flask import render_template, Blueprint
from flask_login import current_user, login_required
from blueprints.profile.profile_page_setup import get_profile_page_data

profile_bp = Blueprint('profile', __name__)

@profile_bp.route('/profile')
@login_required
def profile():
    user_id = int(current_user.get_id())

    page_data = get_profile_page_data(user_id)

    return render_template('profile/profile.html', **page_data)