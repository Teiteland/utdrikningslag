import os
import uuid
from io import BytesIO
import zipfile
from flask import (
    Blueprint, render_template, redirect, url_for, flash,
    request, send_file, current_app,
)
from flask_login import login_required, current_user
from PIL import Image as PILImage
from app.models import Image, User
from app import db
from app.forms import UploadForm

main = Blueprint('main', __name__)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}


def allowed_file(filename):
    return (
        '.' in filename
        and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS
    )


def make_thumbnail(filepath):
    thumb_path = filepath + '_thumb.jpg'
    if os.path.exists(thumb_path):
        return thumb_path
    img = PILImage.open(filepath)
    img.thumbnail((300, 300), PILImage.LANCZOS)
    if img.mode in ('RGBA', 'P'):
        img = img.convert('RGB')
    img.save(thumb_path, 'JPEG', quality=85)
    return thumb_path


def build_images_data(images):
    return [{
        'id': img.id,
        'src': url_for('main.raw_image', image_id=img.id),
        'thumb': url_for('main.thumbnail', image_id=img.id),
        'filename': img.original_filename,
        'username': img.user.username,
        'userUrl': url_for('main.user_gallery', user_id=img.user.id),
        'downloadUrl': url_for('main.download_image', image_id=img.id),
    } for img in images]


@main.route('/')
def index():
    if current_user.is_authenticated:
        images = Image.query.order_by(Image.uploaded_at.desc()).limit(15).all()
        return render_template('dashboard.html', images=images)
    return redirect(url_for('auth.login'))


@main.route('/gallery')
@login_required
def gallery():
    images = Image.query.order_by(Image.uploaded_at.desc()).all()
    images_data = build_images_data(images)
    return render_template('gallery.html', images=images, images_data=images_data)


@main.route('/user/<int:user_id>')
@login_required
def user_gallery(user_id):
    user = User.query.get_or_404(user_id)
    images = Image.query.filter_by(user_id=user_id).order_by(Image.uploaded_at.desc()).all()
    images_data = build_images_data(images)
    return render_template(
        'gallery.html', images=images, images_data=images_data, profile_user=user,
    )


@main.route('/upload', methods=['GET', 'POST'])
@login_required
def upload():
    form = UploadForm()
    if form.validate_on_submit():
        files = request.files.getlist('photos')
        uploaded = 0
        for file in files:
            if file and file.filename and allowed_file(file.filename):
                ext = file.filename.rsplit('.', 1)[1].lower()
                uuid_name = f'{uuid.uuid4()}.{ext}'
                filepath = os.path.join(
                    current_app.config['UPLOAD_FOLDER'], uuid_name,
                )
                file.save(filepath)
                make_thumbnail(filepath)
                image = Image(
                    uuid_filename=uuid_name,
                    original_filename=file.filename,
                    user_id=current_user.id,
                )
                db.session.add(image)
                uploaded += 1
        db.session.commit()
        flash(f'{uploaded} bilde(r) lastet opp.', 'success')
        return redirect(url_for('main.gallery'))
    return render_template('upload.html', form=form)


@main.route('/thumbnail/<int:image_id>')
@login_required
def thumbnail(image_id):
    image = Image.query.get_or_404(image_id)
    filepath = os.path.join(
        current_app.config['UPLOAD_FOLDER'], image.uuid_filename,
    )
    thumb = make_thumbnail(filepath)
    return send_file(thumb)


@main.route('/image/<int:image_id>')
@login_required
def raw_image(image_id):
    image = Image.query.get_or_404(image_id)
    filepath = os.path.join(
        current_app.config['UPLOAD_FOLDER'], image.uuid_filename,
    )
    return send_file(filepath)


@main.route('/download/<int:image_id>')
@login_required
def download_image(image_id):
    image = Image.query.get_or_404(image_id)
    filepath = os.path.join(
        current_app.config['UPLOAD_FOLDER'], image.uuid_filename,
    )
    return send_file(
        filepath, as_attachment=True, download_name=image.original_filename,
    )


@main.route('/download/all')
@login_required
def download_all_zip():
    images = Image.query.all()
    return _zip_response(images, 'alle_bilder.zip')


@main.route('/download/mine')
@login_required
def download_my_zip():
    images = Image.query.filter_by(user_id=current_user.id).all()
    return _zip_response(images, 'mine_bilder.zip')


def _zip_response(images, zip_name):
    buffer = BytesIO()
    with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED) as zf:
        for image in images:
            filepath = os.path.join(
                current_app.config['UPLOAD_FOLDER'], image.uuid_filename,
            )
            if os.path.exists(filepath):
                zf.write(filepath, image.original_filename)
    buffer.seek(0)
    return send_file(
        buffer,
        mimetype='application/zip',
        as_attachment=True,
        download_name=zip_name,
    )
