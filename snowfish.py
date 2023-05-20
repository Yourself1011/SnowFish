from __future__ import annotations
from typing import TypedDict
from datetime import datetime


class GameState(TypedDict):
    selfScore: int
    selfSnowballs: int
    selfDucks: int
    oppScore: int
    oppSnowballs: int
    oppDucks: int
    moves: int


class Move(TypedDict):
    bestMove: str
    score: int
    moveScore: int


moves = {"T": "T", "R": "R", "D": "D"}


def legalMoves(snowballs, ducks):
    movesOutput = []
    if snowballs < 10:
        movesOutput.append(moves["R"])
    if snowballs > 0:
        movesOutput.append(moves["T"])
    if ducks < 5:
        movesOutput.append(moves["D"])
    return movesOutput


moveLimit = 6

movesSearched = 0
# totalMoves = (2 * 10 * 5) ** 2 * moveLimit
totalMoves = 1_023_000
start = datetime.now()

oppAccuracy = 0.5  # a multiplier given to the worst moves for the opponent

interval = (
    10**0
)  # how many decimal places you want in the percentage every time we update training info

# ORDER:
# [moveCount][selfScore][selfSnowballs][selfDucks][oppScore][oppSnowballs][oppDucks]
strategy = {}
outputStrategy = {}


def queryStrategy(
    moveCount,
    selfScore,
    selfSnowballs,
    selfDucks,
    oppScore,
    oppSnowballs,
    oppDucks,
    object={},
):
    if object:
        if not moveCount in strategy:
            strategy[moveCount] = {}
            outputStrategy[moveCount] = {}
        if not selfScore in strategy[moveCount]:
            strategy[moveCount][selfScore] = {}
            outputStrategy[moveCount][selfScore] = {}
        if not selfSnowballs in strategy[moveCount][selfScore]:
            strategy[moveCount][selfScore][selfSnowballs] = {}
            outputStrategy[moveCount][selfScore][selfSnowballs] = {}
        if not selfDucks in strategy[moveCount][selfScore][selfSnowballs]:
            strategy[moveCount][selfScore][selfSnowballs][selfDucks] = {}
            outputStrategy[moveCount][selfScore][selfSnowballs][selfDucks] = {}
        if not oppScore in strategy[moveCount][selfScore][selfSnowballs][selfDucks]:
            strategy[moveCount][selfScore][selfSnowballs][selfDucks][oppScore] = {}
            outputStrategy[moveCount][selfScore][selfSnowballs][selfDucks][
                oppScore
            ] = {}
        if (
            not oppSnowballs
            in strategy[moveCount][selfScore][selfSnowballs][selfDucks][oppScore]
        ):
            strategy[moveCount][selfScore][selfSnowballs][selfDucks][oppScore][
                oppSnowballs
            ] = {}
            outputStrategy[moveCount][selfScore][selfSnowballs][selfDucks][oppScore][
                oppSnowballs
            ] = {}

        if (
            not oppDucks
            in strategy[moveCount][selfScore][selfSnowballs][selfDucks][oppScore][
                oppSnowballs
            ]
        ):
            strategy[moveCount][selfScore][selfSnowballs][selfDucks][oppScore][
                oppSnowballs
            ][oppDucks] = object
            outputStrategy[moveCount][selfScore][selfSnowballs][selfDucks][oppScore][
                oppSnowballs
            ][oppDucks] = object["bestMove"]

    try:
        return strategy[moveCount][selfScore][selfSnowballs][selfDucks][oppScore][
            oppSnowballs
        ][oppDucks]
    except:
        return {}


def move(
    selfScore, selfSnowballs, selfDucks, oppScore, oppSnowballs, oppDucks, moveCount
):
    global movesSearched
    if not movesSearched % (totalMoves // 100 * interval):
        avg = max(1, movesSearched // (datetime.now() - start).total_seconds())
        print(
            f"searching\t{movesSearched}/{totalMoves}\t{round((movesSearched*100)/(totalMoves), 2)}%\t{avg}/s\t{(totalMoves - movesSearched)//avg}s left",
            flush=True,
        )
    movesSearched += 1

    if oppScore == 3:
        return -1

    if selfScore == 3:
        return 1

    if moveCount > moveLimit:
        if oppScore == selfScore:
            return 0
        elif oppScore > selfScore:
            return -1
        elif oppScore < selfScore:
            return 1

    if cachedMove := queryStrategy(
        moveCount, selfScore, selfSnowballs, selfDucks, oppScore, oppSnowballs, oppDucks
    ):
        return cachedMove["score"]

    selfLegalMoves = legalMoves(selfSnowballs, selfDucks)
    oppLegalMoves = legalMoves(oppSnowballs, oppDucks)

    turnMoves = {}

    for i in selfLegalMoves:
        turnMoves[i] = {}
        lowScore = 999
        moveScore = 0
        for j in oppLegalMoves:
            selfScoreDiff = 1 if i == moves["T"] and j == moves["R"] else 0
            selfSnowballsDiff = -1 if i == moves["T"] else 1 if i == moves["R"] else 0
            selfDucksDiff = 1 if i == moves["D"] else 0
            oppScoreDiff = 1 if j == moves["T"] and i == moves["R"] else 0
            oppSnowballsDiff = -1 if j == moves["T"] else 1 if j == moves["R"] else 0
            oppDucksDiff = 1 if j == moves["D"] else 0

            result = move(
                selfScore + selfScoreDiff,
                selfSnowballs + selfSnowballsDiff,
                selfDucks + selfDucksDiff,
                oppScore + oppScoreDiff,
                oppSnowballs + oppSnowballsDiff,
                oppDucks + oppDucksDiff,
                moveCount + 1,
            )

            lowScore = min(result, lowScore)
            moveScore += result

        turnMoves[i]["score"] = lowScore
        turnMoves[i]["moveScore"] = moveScore / len(oppLegalMoves)

    # bestMove = max(
    #     sorted(turnMoves.keys(), key=lambda x: turnMoves[x]["moveScore"]),
    #     key=lambda x: turnMoves[x]["score"],
    # )

    highestScore = -99999
    highestMoveScore = -99999
    bestMove = []
    for k, v in turnMoves.items():
        if v["score"] > highestScore:
            bestMove = [k]
            highestScore = v["score"]
            highestMoveScore = v["moveScore"]
        elif v["score"] == highestScore:
            if v["moveScore"] > highestMoveScore:
                bestMove = [k]
                highestMoveScore = v["moveScore"]
            elif v["moveScore"] == highestMoveScore:
                bestMove.append(k)

    queryStrategy(
        moveCount,
        selfScore,
        selfSnowballs,
        selfDucks,
        oppScore,
        oppSnowballs,
        oppDucks,
        object={
            "bestMove": bestMove,
            "score": highestScore,
            "moveScore": highestMoveScore,
            # "gameState": {
            #     "moves": moveCount,
            #     "selfScore": selfScore,
            #     "selfSnowballs": selfSnowballs,
            #     "selfDucks": selfDucks,
            #     "oppScore": oppScore,
            #     "oppSnowballs": oppSnowballs,
            #     "oppDucks": oppDucks,
            # },
        },
    )

    return highestScore


# print(move(3, 1, 5, 3, 1, 5, 13))
move(0, 1, 0, 0, 1, 0, 0)
with open("./data", "w") as file:
    file.write(str(strategy))

print(f"finished searching {movesSearched} moves in {datetime.now() - start}")
