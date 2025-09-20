from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, create_refresh_token, jwt_required, get_jwt_identity
from app.models import db, CustomUser

auth_bp = Blueprint('auth', __name__)
user_bp = Blueprint('users', __name__)

@auth_bp.route('/token/', methods=['POST'])
def token():
    data = request.get_json()
    user = CustomUser.query.filter_by(username=data['username']).first()
    if user and user.check_password(data['password']):
        access_token = create_access_token(identity=str(user.id))   # ✅ cast to string
        refresh_token = create_refresh_token(identity=str(user.id)) # ✅ cast to string
        return jsonify({
            'access': access_token,
            'refresh': refresh_token
        }), 200
    return jsonify({'detail': 'Invalid username or password'}), 401


@auth_bp.route('/list/', methods=['GET'])
@jwt_required()
def list_users():
    users = CustomUser.query.all()
    return jsonify([{'id': u.id, 'username': u.username, 'email': u.email} for u in users]), 200

@user_bp.route('/users', methods=['POST'])
def create_user():
    data = request.get_json()
    user = CustomUser(username=data['username'], email=data['email'])
    user.set_password(data['password'])
    db.session.add(user)
    db.session.commit()
    return jsonify({'id': user.id, 'username': user.username}), 201

@user_bp.route('/users', methods=['GET'])
@jwt_required()
def get_users():
    users = CustomUser.query.all()
    return jsonify([{'id': u.id, 'username': u.username, 'email': u.email} for u in users])