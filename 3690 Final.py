
import math


# SETTINGS

ROWS = 6
COLUMNS = 7

EMPTY = 0
PLAYER = 1
NPC = 2

SEARCH_DEPTH = 4 # determines difficulty Easy — Depth 1,Normal — Depth 2,Hard — Depth 4,Expert — Depth 6,Good Luck — Depth 8


# BOARD FUNCTIONS
def createBoard():
    return [[EMPTY for col in range(COLUMNS)]
            for row in range(ROWS)]


def printBoard(board):
    symbols = {
        EMPTY: ".",
        PLAYER: "X",
        NPC: "O"
    }

    print("\n  1 2 3 4 5 6 7")
    print(" ---------------")

    for row in board:
        print("| " + " ".join(symbols[piece] for piece in row) + " |")

    print(" ---------------\n")
def validMove(board, col):
    return 0 <= col < COLUMNS and board[0][col] == EMPTY


def getValidMoves(board):
    moves = [col for col in range(COLUMNS)
             if validMove(board, col)]

    # Search center columns first
    return sorted(moves, key=lambda col: abs(col - COLUMNS // 2))


def dropPiece(board, col, piece):
    for row in range(ROWS - 1, -1, -1):
        if board[row][col] == EMPTY:
            board[row][col] = piece
            return row


def boardFull(board):
    return len(getValidMoves(board)) == 0


# WIN DETECTION

def checkWin(board, piece):

    # Horizontal
    for row in range(ROWS):
        for col in range(COLUMNS - 3):
            if all(board[row][col + i] == piece
                   for i in range(4)):
                return True
    # Vertical
    for row in range(ROWS - 3):
        for col in range(COLUMNS):
            if all(board[row + i][col] == piece
                   for i in range(4)):
                return True
    # Downward diagonal
    for row in range(ROWS - 3):
        for col in range(COLUMNS - 3):
            if all(board[row + i][col + i] == piece
                   for i in range(4)):
                return True
    # Upward diagonal
    for row in range(3, ROWS):
        for col in range(COLUMNS - 3):
            if all(board[row - i][col + i] == piece
                   for i in range(4)):
                return True

    return False



# NPC EVALUATION FUNCTION
def evaluateWindow(window):
    score = 0
    # Reward NPC opportunities
    if window.count(NPC) == 4:
        score += 100
    elif window.count(NPC) == 3 and window.count(EMPTY) == 1:
        score += 10
    elif window.count(NPC) == 2 and window.count(EMPTY) == 2:
        score += 5

    # Penalize player opportunities
    if window.count(PLAYER) == 3 and window.count(EMPTY) == 1:
        score -= 12
    elif window.count(PLAYER) == 2 and window.count(EMPTY) == 2:
        score -= 5
    return score


def evaluateBoard(board):
    score = 0
    # Reward control of the center column, this is an attempt to make it better at deciding an otherwise even state as the center column is generally most advantagus
    centerColumn = [board[row][COLUMNS // 2]
                    for row in range(ROWS)]
    score += centerColumn.count(NPC) * 3
    # Evaluate horizontal windows
    for row in range(ROWS):
        for col in range(COLUMNS - 3):
            window = board[row][col:col + 4]
            score += evaluateWindow(window)
    # Evaluate vertical windows
    for row in range(ROWS - 3):
        for col in range(COLUMNS):
            window = [board[row + i][col]
                      for i in range(4)]
            score += evaluateWindow(window)
    # Evaluate downward diagonals
    for row in range(ROWS - 3):
        for col in range(COLUMNS - 3):
            window = [board[row + i][col + i]
                      for i in range(4)]
            score += evaluateWindow(window)
    # Evaluate upward diagonals
    for row in range(3, ROWS):
        for col in range(COLUMNS - 3):
            window = [board[row - i][col + i]
                      for i in range(4)]
            score += evaluateWindow(window)

    return score



# MINIMAX WITH ALPHA-BETA PRUNING
def minimax(board, depth, alpha, beta, maximizingPlayer):

    validMoves = getValidMoves(board)

    # Terminal conditions
    if checkWin(board, NPC):
        return None, 1000000 + depth #arbitrary high so it wont skip a game wining move

    if checkWin(board, PLAYER):
        return None, -1000000 - depth #arbitrary low so it wont make a game losing move

    if not validMoves:
        return None, 0

    if depth == 0:
        return None, evaluateBoard(board)

    bestColumn = validMoves[0]

    # NPC turn: maximize score
    if maximizingPlayer:

        bestScore = -math.inf

        for col in validMoves:

            row = dropPiece(board, col, NPC)

            _, score = minimax(
                board, depth - 1,
                alpha, beta, False
            )

            # Undo simulated move
            board[row][col] = EMPTY

            if score > bestScore:
                bestScore = score
                bestColumn = col

            alpha = max(alpha, bestScore)

            if alpha >= beta:
                break

        return bestColumn, bestScore

    # Player turn: minimize score
    else:

        bestScore = math.inf

        for col in validMoves:

            row = dropPiece(board, col, PLAYER)

            _, score = minimax(
                board, depth - 1,
                alpha, beta, True
            )

            # Undo simulated move
            board[row][col] = EMPTY

            if score < bestScore:
                bestScore = score
                bestColumn = col

            beta = min(beta, bestScore)

            if alpha >= beta:
                break

        return bestColumn, bestScore

def playGame():

    board = createBoard()
    currentPlayer = PLAYER

    print("Welcome to Connect 4!")
    print("You are X.")
    print("The computer is O.")

    printBoard(board)

    while True:

        # Human turn
        if currentPlayer == PLAYER:

            try:
                col = int(input("Choose a column (1-7): ")) - 1

            except ValueError:
                print("Please enter a valid number.")
                continue

            if not validMove(board, col):
                print("Invalid move. Try again.")
                continue

            dropPiece(board, col, PLAYER)

        # NPC turn
        else:

            print("Computer is thinking...")

            col, score = minimax(
                board,
                SEARCH_DEPTH,
                -math.inf,
                math.inf,
                True
            )

            dropPiece(board, col, NPC)

            print(f"Computer selected column {col + 1}")

        printBoard(board)

        # Check for a winner
        if checkWin(board, currentPlayer):
            if currentPlayer == PLAYER:
                print("You win!")
            else:
                print("Computer wins!")
            break
        # Check for a draw
        if boardFull(board):
            print("It's a draw!")
            break
        # Switch turns
        if currentPlayer == PLAYER:
            currentPlayer = NPC
        else:
            currentPlayer = PLAYER


if __name__ == "__main__":
    playGame()