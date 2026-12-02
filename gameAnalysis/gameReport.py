import os, sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import functions
from pieceActivity import pieceActivity as pa
from pieceHeatmaps import pieceHeatmaps as heatmap
from chess import engine, pgn, Board
import chess
import matplotlib.pyplot as plt
import numpy as np
import argparse


def genFigure(figsize: tuple = (10,6), title: str = "", xLabel: str = "", yLabel: str = "") -> tuple:
    """
    Wrapper to generate subplots
    """
    fig, ax = plt.subplots(figsize=figsize)

    ax.set_facecolor('#e6f7f2')
    ax.set_xlabel(xLabel)
    ax.set_ylabel(yLabel)
    plt.title(title)
    plt.subplots_adjust(bottom=0.1, top=0.95, left=0.07, right=0.95)

    return (fig, ax)


def getComments(pgnPath: str) -> list:
    """
    This function reads the comments from a PGN file and returns them as a list containing a tuple with the WDL and CP score.
    Each list entry is one game
    """
    scores = list()
    with open(pgnPath, 'r') as pgn:
        while game := chess.pgn.read_game(pgn):
            curScores = list()
            node = game
            while not node.is_end():
                node = node.variations[0]
                if c := functions.readComment(node, True, True):
                    curScores.append(c)

            scores.append(curScores)

    return scores


def getPlayers(pgnPath: str) -> list:
    """
    This function reads the player names from a PGN file
    """
    players = list()
    with open(pgnPath, 'r') as pgn:
        while game := chess.pgn.read_game(pgn):
            w = game.headers['White']
            b = game.headers['Black']
            if ',' in w:
                w = w.split(',')[0]
            elif ' ' in w:
                w = w.split(' ')[0]
            if ',' in b:
                b = b.split(',')[0]
            elif ' ' in b:
                b = b.split(' ')[0]
            players.append((w, b))
    return players


def plotWDL(scores: list, title: str = 'WDL Plot', players: tuple = ('White', 'Black'), filename: str = None):
    """
    Plots a WDL graph given the scores from a game
    """
    colors = ['#FDFDFD', '#e6f7f2', '#040404']
    wdls = [ s[0] for s in scores ]
    w = [ wdl[0]/1000 for wdl in wdls ]
    d = [ wdl[1]/1000 for wdl in wdls ]
    l = [ wdl[2]/1000 for wdl in wdls ]

    fig, ax = genFigure(title=title, xLabel="Move number", yLabel="Outcome probability")
    plt.xlim(0, len(wdls)-1)
    ax.set_xticks([i for i in range(0, len(wdls), 20)])
    ax.set_xticklabels([i//2 for i in range(0, len(wdls), 20)])
    plt.ylim(0,1)
    labels = [f"{players[0]} win probability", "Draw probability", f"{players[1]} win probability"]
    ax.stackplot(range(len(wdls)), np.vstack([w, d, l]), colors=colors, edgecolor='grey', labels=labels)

    plt.subplots_adjust(bottom=0.07, top=0.95, left=0.07, right=0.95)
    box = ax.get_position()
    ax.set_position([box.x0, box.y0 + box.height * 0.1, box.width, box.height * 0.9])

    ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.1), ncol=3)

    if filename:
        plt.savefig(filename, dpi=400)
    else:
        plt.show()


def sharpChangeByColor(scores: list) -> dict:
    """
    This function calculates the sharpness change per move for each color in a list of PGN files.
    scores: list
        The scores from the game
    return -> dict
        A dictionary indexed by color and containing a list of tuples containing the sharpness change and the move number
    """
    startWDL = [220, 614, 166]
    startSharp = functions.lc0Rescale(startWDL)
    lastSharp = startSharp

    sharp = {'white': list(), 'black': list()}
    for ply, (wdl, cp) in enumerate(scores):
        # curSharp = functions.sharpnessLC0(wdl) * ((1000-max(wdl))/1000) # Rescaled sharpness to prevent high values for winning positions
        # diff = max(-3, min(3, float(curSharp-lastSharp))) # max, min to prevent huge swings
        curSharp = functions.lc0Rescale(wdl)
        diff = curSharp-lastSharp
        lastSharp = curSharp
        
        if ply % 2 == 0:
            sharp['white'].append(diff)
        else:
            sharp['black'].append(diff)

    return sharp


def getSharpness(scores: list) -> list:
    """
    This function calculates the absolute sharpness of the position after each ply
    """
    sharp = list()
    for (wdl, cp) in scores:
        # sharp.append(functions.sharpnessLC0(wdl) * ((1000-max(wdl))/1000))
        sharp.append(functions.lc0Rescale(wdl))
    return sharp


def plotSharpnessChange(scores: list, title: str = 'Sharpness Change', players: tuple = ('White', 'Black'), filename: str = None):
    """
    This function plots the sharpness change for a game with the scores given
    """
    sharpChange = sharpChangeByColor(scores)
    sharpness = getSharpness(scores)
    white = sharpChange['white']
    black = sharpChange['black']

    fig, ax = genFigure(title=title, xLabel='Move number', yLabel='Sharpness')
    ax.plot(range(1, len(white)+1), white, color='#f8a978', label=f"{players[0]}'s sharpness change", linewidth=2)
    ax.plot([i+0.5 for i in range(1, len(black)+1)], black, color='#111111', label=f"{players[1]}'s sharpness change", linewidth=2)
    ax.plot([(i/2)+1 for i in range(len(sharpness))], sharpness, color='#fa5a5a', label='Sharpness of the position', linewidth=2)
    plt.axhline(0, color='black', linewidth=0.5)
    ax.set_xlim(1, len(white)+0.5)
    ax.legend()

    if filename:
        plt.savefig(filename, dpi=400)
    else:
        plt.show()


def getInaccMistakesBlunders(scores: list) -> dict:
    """
    This function calculates the number of inaccuracies, mistakes and blunders given the CP scores
    scores: list
        The CP scores of a game
    return -> dict
        Dictionary indexed by color, containing a list [inaccuracies, mistakes, blunders]
    """
    imb = {'white': [0, 0, 0], 'black': [0, 0, 0]}
    cutOffs = (10, 15, 20)
    lastWP = None

    for ply, (wdl, cp) in enumerate(scores):
        winP = functions.winP(cp)
        if not lastWP:
            lastWP = winP
            continue

        if ply % 2 == 0:
            diff = lastWP - winP
            for i in range(len(cutOffs)):
                j = len(cutOffs) - i - 1
                if diff >= cutOffs[j]:
                    imb['white'][j] += 1
                    break
        else:
            diff = (100-lastWP) - (100-winP)
            for i in range(len(cutOffs)):
                j = len(cutOffs) - i - 1
                if diff >= cutOffs[j]:
                    imb['black'][j] += 1
                    break

        lastWP = winP
    return imb


def getMoveAccuracies(scores: list) -> dict:
    """
    This function calculates the move accuracies given the scores of a game
    scores: list
        The CP scores from a game
    return -> dict
        Dictionary index by color with the move accuracies
    """
    accuracies = {'white': list(), 'black': list()}
    lastWP = None

    for ply, (wdl, cp) in enumerate(scores):
        winP = functions.winP(cp)
        if not lastWP:
            lastWP = winP
            continue

        if ply % 2 == 0:
            accuracies['white'].append(functions.accuracy(lastWP, winP))
        else:
            accuracies['black'].append(functions.accuracy(100-lastWP, 100-winP))
        lastWP = winP

    return accuracies


def getClockTimes(pgnPath: str) -> list:
    """
    This function gets the clocktimes for each move for Black and White
    pgnPath: str
        Path to the PGN file which contains the clock times
    return -> dict
        A dictionary indexed by color and containing a list with the clocktimes
    """
    times = list()
    with open(pgnPath, 'r') as pgn:
        while (game := chess.pgn.read_game(pgn)):
            clock = {'white': list(), 'black': list()}
            node = game
            while not node.is_end():
                node = node.variations[0]
                time = int(node.clock())
                if not time:
                    break

                if not node.turn():
                    clock['white'].append(time)
                else:
                    clock['black'].append(time)
            times.append(clock)
    return times


def plotTimes(clock: dict(), title: str = 'Clock Times', startTime: int = 7200, players: tuple = ('White', 'Black'), filename: str = None):
    """
    This plots a line graph for both colors where the number of moves are on the x-axis
    """
    fig, ax = plt.subplots(figsize=(10, 6))

    ax.set_facecolor('#e6f7f2')
    ax.set_xlabel('Move number')
    ax.set_ylabel('Time left in minutes')
    plt.title(title)
    plt.subplots_adjust(bottom=0.1, top=0.95, left=0.1, right=0.95)
    
    white = clock['white']
    black = clock['black']

    ax.plot(range(1, len(white)+1), white, color='#f8a978', label=f"{players[0]}'s time left", linewidth=2)
    ax.plot(range(1, len(black)+1), black, color='#111111', label=f"{players[1]}'s time left", linewidth=2)

    ax.set_xlim(1, len(white))
    ax.set_ylim(0, startTime*1.05)
    ax.set_yticks([int(i) for i in range(0, startTime+1, int(startTime/6))], [int(i/60) for i in range(0, startTime+1, int(startTime/6))])
    ax.legend()

    if filename:
        plt.savefig(filename, dpi=400)
    else:
        plt.show()
    plt.close()


def plotTimeRemainingPerMove(clock: dict(), increment: int = 0, timeControlMove: int = 40, title: str = 'Avg time per move remaining', startTime: int = 7200, players: tuple = ('White', 'Black'), filename: str = None):
    """
    This plots the average remaining time per move
    """
    fig, ax = plt.subplots(figsize=(10, 6))

    ax.set_facecolor('#e6f7f2')
    ax.set_xlabel('Move number')
    ax.set_ylabel('Time left per move in minutes')
    plt.title(title)
    plt.subplots_adjust(bottom=0.1, top=0.95, left=0.1, right=0.95)
    
    white = [c/(timeControlMove-(i+1))+increment for i,c in enumerate(clock['white']) if i < timeControlMove-1]
    black = [c/(timeControlMove-(i+1))+increment for i,c in enumerate(clock['black']) if i < timeControlMove-1]
    white.insert(0, startTime/timeControlMove+increment)
    black.insert(0, startTime/timeControlMove+increment)

    ax.plot(range(1, min(timeControlMove+1, len(white)+1)), white, color='#f8a978', label=f"{players[0]}'s avg move time left", linewidth=2)
    ax.plot(range(1, min(timeControlMove+1, len(black)+1)), black, color='#111111', label=f"{players[1]}'s avg move time left", linewidth=2)
    ax.set_xlim(1, min(timeControlMove, len(white)))

    maximum = max(max(white), max(black))
    ax.set_yticks([int(i*60) for i in range(0, int(maximum/60)+1)], [int(i) for i in range(0, int(maximum/60)+1)])

    ax.legend()

    if filename:
        plt.savefig(filename, dpi=400)
    else:
        plt.show()
    plt.close()


def generateGameReport(analysedGames: str, timeGames: str = None, gameNr: int = 1, filename: str = None):
    """
    This function generates a game report for the given PGN file
    pgnPath: str
        The path to the PGN file
    filename: str
        Template for the filenames of the graphs. If no name is given, the graphs will be shown instead of saved.
    """
    # TODO: Where should this be defined?
    increment = 0
    timeControlMove = 40
    startTime = 7200

    """
    if filename:
        pa.plotPieceActivity(analysedGames, filename=f'{filename}Activity')
    else:
        pa.plotPieceActivity(analysedGames)
    """

    comments = getComments(analysedGames)
    players = getPlayers(analysedGames)
    if timeGames:
        clocks = getClockTimes(timeGames)
    for i, c in enumerate(comments):
        if filename:
            plotWDL(c, title=f'Game {i+gameNr} WDL Probabilities', players=players[i], filename=f'{filename}WDL_G{i+gameNr}.png')
            plotSharpnessChange(c, title=f'Game {i+gameNr} Sharpness', players=players[i], filename=f'{filename}Sharp_G{i+gameNr}.png')
            if timeGames:
                plotTimes(clocks[i], startTime=startTime, title=f'Game {i+gameNr} Clock Times', players=players[i], filename=f'{filename}Clocks_G{i+gameNr}.png')
                plotTimeRemainingPerMove(clocks[i], increment=increment, timeControlMove=timeControlMove, title=f'Game {i+gameNr} remaining Time per Move', startTime=startTime, players=players[i], filename=f'{filename}MoveTime_G{i+gameNr}.png')
        else:
            plotWDL(c, title=f'Game {i+gameNr} WDL Probabilities', players=players[i])
            plotSharpnessChange(c, title=f'Game {i+gameNr} Sharpness', players=players[i])
            if timeGames:
                plotTimes(clocks[i], title=f'Game {i+gameNr} Clock Times', players=players[i])
                plotTimeRemainingPerMove(clocks[i], increment=increment, timeControlMove=timeControlMove, title=f'Game {i+gameNr} remaining Time per Move', startTime=startTime, players=players[i])


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('filename', help='path to the PGN file with the analysed games')
    parser.add_argument('-t', '--time_file', help='path to PGN file with clock times')
    parser.add_argument('-o', '--out_file', help='output path for the graphs')
    parser.add_argument('-g', '--game_nr', type=int, default=1, help='game number')
    args = parser.parse_args()
    generateGameReport(args.filename, args.time_file, args.game_nr, args.out_file)
    # generateGameReport('../out/games/ding-gukesh-out.pgn', '../resources/ding-gukesh-clocks.pgn', filename='../out/dingGukesh/')
    """
    pgn = '../out/games/greatGames.pgn'
    gamePGN = '../out/games/carlsenNepo.pgn'
    comments = getComments(pgn)
    carlsenNepo = comments[1]

    print(getInaccMistakesBlunders(carlsenNepo))
    for side, acc in getMoveAccuracies(carlsenNepo).items():
        print(sum(acc)/len(acc))
    plotWDL(carlsenNepo, filename='../out/carlsenNepoWDL.png')
    plotSharpnessChange(carlsenNepo, filename='../out/carlsenNepoSharp.png')
    pa.plotPieceActivity(gamePGN, filename='../out/carlsenNepoAct.png')
    heatmapDataW = heatmap.getAllPieceData(gamePGN, chess.WHITE)
    heatmapDataB = heatmap.getAllPieceData(gamePGN, chess.BLACK)
    heatmap.plotPieceHeatmaps(heatmapDataW, chess.WHITE, filename='carlsenNepoHeatW')
    heatmap.plotPieceHeatmaps(heatmapDataB, chess.BLACK, filename='carlsenNepoHeatB')
    """
