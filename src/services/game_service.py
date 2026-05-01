from uuid import UUID
from core.database import db
from models.game import Game, GameStatus
from core.errors import GameException
from utils.game_logic import check_winner

class GameService:
    @staticmethod
    def create_game(current_user_id: UUID) -> Game:
        new_game = Game(
            player_x_id=current_user_id,
            status=GameStatus.WAITING_FOR_PLAYERS,
            current_turn_id=current_user_id
        )
        db.session.add(new_game)
        db.session.commit()
        return new_game

    @staticmethod
    def get_waiting_games():
        return Game.query.filter_by(status=GameStatus.WAITING_FOR_PLAYERS).all()

    @staticmethod
    def get_game_by_id(game_id: UUID) -> Game:
        game = Game.query.filter_by(id=game_id).first()
        if not game:
            raise GameException("O'yin topilmadi", 404)
        return game

    @staticmethod
    def join_game(game_id: UUID, current_user_id: UUID) -> Game:
        game = GameService.get_game_by_id(game_id)
        
        if game.status != GameStatus.WAITING_FOR_PLAYERS:
            raise GameException("O'yin band", 400)
            
        if game.player_x_id == current_user_id:
            raise GameException("O'z o'yiningizga qo'shila olmaysiz", 400)

        # 2chi o'yinchi - O belgisi egasi  
        game.player_o_id = current_user_id
        game.status = GameStatus.PLAYER_TURN
        db.session.commit()
        
        return game

    @staticmethod
    def make_move(game_id: UUID, current_user_id: UUID, position: int) -> Game:
        game = GameService.get_game_by_id(game_id)
        
        if game.status != GameStatus.PLAYER_TURN:
            raise GameException("O'yin tugagan yoki boshlanmagan", 400)
            
        if game.current_turn_id != current_user_id:
            raise GameException("Navbat sizniki emas!", 400)

        # Belgini aniqlash: X yoki O
        symbol = 'X' if game.player_x_id == current_user_id else 'O'
        idx = position - 1
        board_list = list(game.board)
        
        if board_list[idx] != '-':
            raise GameException("Katak band!", 400)
            
        board_list[idx] = symbol
        game.board = "".join(board_list)
        
        # G'olibni tekshirish
        winner = check_winner(game.board)
        
        if winner:
            if winner == 'DRAW':
                game.status = GameStatus.DRAW
            else:
                game.status = GameStatus.PLAYER_WIN
                game.winner_id = game.player_x_id if winner == 'X' else game.player_o_id
            game.current_turn_id = None # Turn property should be cleared if game ended
        else:
            # Navbatni boshqasiga o'tkazish
            game.current_turn_id = game.player_o_id if symbol == 'X' else game.player_x_id
            
        db.session.commit()
        return game
