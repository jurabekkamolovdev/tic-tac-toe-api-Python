from flask import Blueprint, request, jsonify
from core.security import auth_required
from services.game_service import GameService
from schemas.game_req import MoveRequest
from marshmallow import ValidationError

games_bp = Blueprint('games', __name__, url_prefix='/games')

@games_bp.route('/create', methods=['POST'])
@auth_required
def create_game(current_user):
    game = GameService.create_game(current_user.id)
    return jsonify({
        'message': "Yangi o'yin yaratildi", 
        'game_id': str(game.id)
    }), 201

@games_bp.route('', methods=['GET'])
def get_games():
    games = GameService.get_waiting_games()
    output = [{'id': str(g.id), 'player_x': str(g.player_x_id)} for g in games]
    return jsonify({'games': output}), 200

@games_bp.route('/<uuid:game_id>/join', methods=['POST'])
@auth_required
def join_game(current_user, game_id):
    game = GameService.join_game(game_id, current_user.id)
    return jsonify({
        'message': "Qo'shildingiz!", 
        'status': game.status.value
    }), 200

@games_bp.route('/<uuid:game_id>/move', methods=['POST'])
@auth_required
def make_move(current_user, game_id):
    try:
        data = request.get_json()
        if not data:
            return jsonify({"message": "JSON data kutilmoqda"}), 400
        validated_data = MoveRequest().load(data)
    except ValidationError as err:
        return jsonify({"message": err.messages}), 400

    game = GameService.make_move(game_id, current_user.id, validated_data['position'])
    
    return jsonify({
        'board': game.board, 
        'status': game.status.value, 
        'winner': str(game.winner_id) if game.winner_id else None
    }), 200

@games_bp.route('/<uuid:game_id>', methods=['GET'])
@auth_required
def get_game_details(current_user, game_id):
    # Dastlab tekshirib olish shartmas o'rtadagi service yopadi, lekin Exception orqali ushlaymiz Error Handlerda
    game = GameService.get_game_by_id(game_id)
    return jsonify({
        'id': str(game.id), 
        'board': game.board, 
        'status': game.status.value,
        'player_x': str(game.player_x_id) if game.player_x_id else None, 
        'player_o': str(game.player_o_id) if game.player_o_id else None,
        'winner': str(game.winner_id) if game.winner_id else None, 
        'current_turn': str(game.current_turn_id) if game.current_turn_id else None
    }), 200
