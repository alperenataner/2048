from flask import Flask, render_template, jsonify, request
import random

app = Flask(__name__)

class Game2048:
    def __init__(self):
        self.matrix = [[0]*4 for _ in range(4)]
        self.score = 0
        self.history = []
        self.status = 'playing' # playing, won, lost
        self.won_flag = False   # Kazanma ekranını sadece bir kez göstermek için
        self.add_random(); self.add_random()

    def add_random(self):
        empty = [(r, c) for r in range(4) for c in range(4) if self.matrix[r][c] == 0]
        if empty:
            r, c = random.choice(empty)
            self.matrix[r][c] = 2 if random.random() < 0.9 else 4

    def compress(self, row):
        new = [i for i in row if i != 0]
        for i in range(len(new)-1):
            if new[i] == new[i+1]:
                new[i] *= 2; self.score += new[i]; new[i+1] = 0
        new = [i for i in new if i != 0]
        return new + [0]*(4-len(new))

    def move(self, direction):
        if self.status == 'lost': return # Kaybettiyse hamle yapama

        old = [row[:] for row in self.matrix]
        self.history.append(([row[:] for row in self.matrix], self.score, self.status, self.won_flag))
        if len(self.history) > 10: self.history.pop(0)

        if direction == 'left': self.matrix = [self.compress(row) for row in self.matrix]
        elif direction == 'right': self.matrix = [self.compress(row[::-1])[::-1] for row in self.matrix]
        elif direction == 'up':
            for c in range(4):
                col = self.compress([self.matrix[r][c] for r in range(4)])
                for r in range(4): self.matrix[r][c] = col[r]
        elif direction == 'down':
            for c in range(4):
                col = self.compress([self.matrix[r][c] for r in range(4)][::-1])[::-1]
                for r in range(4): self.matrix[r][c] = col[r]

        if self.matrix != old:
            self.add_random()
            self.check_status()
        else:
            self.history.pop()

    def check_status(self):
        # 1. Kazanma Kontrolü (2048 var mı?)
        if not self.won_flag:
            for row in self.matrix:
                if 2048 in row:
                    self.status = 'won'
                    self.won_flag = True
                    return

        # 2. Kaybetme Kontrolü (Boş yer var mı?)
        for row in self.matrix:
            if 0 in row:
                self.status = 'playing'
                return

        # 3. Boş yer yok, peki birleşebilen taş var mı?
        for r in range(4):
            for c in range(4):
                if r < 3 and self.matrix[r][c] == self.matrix[r+1][c]: return # Altıyla birleşir
                if c < 3 and self.matrix[r][c] == self.matrix[r][c+1]: return # Yanıyla birleşir
        
        # Buraya geldiyse yapacak hamle kalmamıştır
        self.status = 'lost'

    def undo(self):
        if self.history:
            self.matrix, self.score, self.status, self.won_flag = self.history.pop()

    def reset(self):
        self.__init__()

    # Oyuna devam etmek isterse (Kazandıktan sonra)
    def continue_game(self):
        self.status = 'playing'

game = Game2048()

@app.route('/')
def index(): return render_template('index.html')

@app.route('/state')
def get_state(): return jsonify(matrix=game.matrix, score=game.score, status=game.status)

@app.route('/move', methods=['POST'])
def move():
    game.move(request.json['direction'])
    return jsonify(matrix=game.matrix, score=game.score, status=game.status)

@app.route('/undo', methods=['POST'])
def undo():
    game.undo()
    return jsonify(matrix=game.matrix, score=game.score, status=game.status)

@app.route('/reset', methods=['POST'])
def reset():
    game.reset()
    return jsonify(matrix=game.matrix, score=game.score, status=game.status)

@app.route('/continue', methods=['POST'])
def continue_game():
    game.continue_game()
    return jsonify(matrix=game.matrix, score=game.score, status=game.status)

if __name__ == '__main__':
    app.run(debug=True)