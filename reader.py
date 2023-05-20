from random import choices

with open("./data", "r") as f:
    data = eval(f.read())

moveEnum = {
    "T": "THROW",
    "R": "RELOAD",
    "D": "DUCK"
}

def getMove(myScore, mySnowballs, myDucksUsed, myMovesSoFar, oppScore,
            oppSnowballs, oppDucksUsed, oppMovesSoFar):
    moves = data[len(myMovesSoFar)][myScore][mySnowballs][myDucksUsed][oppScore][oppSnowballs][oppDucksUsed]
    print(moves)

    # weight = 2
    # return moveEnum[choices(moves, cum_weights=[2*weight + 1 - i * weight for i in range(len(moves))])[0]]
    return moveEnum[moves["bestMove"][0]]
