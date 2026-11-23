import requests
from bs4 import BeautifulSoup
import polars as pl
import chess
import chess.pgn

import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.append('../..')
import functions
import plotting_helper

import csv


def plotFideRatingData(playerData: dict, ratingHistoryDir: str = '../../out/fideRatingHistories/', filename: str = 'chessfide_history_', startYear: int = 2016):
    startMonth = 11
    months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    plotData = dict()
    for playerIndex, (fideID, birthYear) in enumerate(playerData.values()):
        with open(f'{ratingHistoryDir}{filename}{fideID}.csv', newline='') as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                date = row['period']
                if int(date[:4]) < startYear-1 or (int(date[:4]) == startYear - 1 and int(date.split('-')[1]) < startMonth):
                    continue

                rating = int(row['standard_rating'])
                if date not in plotData:
                    plotData[date] = [0 for _ in range(len(playerData))]

                plotData[date][playerIndex] = rating

    plotData = dict(sorted(plotData.items(), key=lambda x: x[0]))

    plotting_helper.plotLineChartSingleX([[v[i] for v in plotData.values()] for i in range(len(playerData))], '', 'Rating', 'Rating history of Gukesh and Sindarov', list(playerData.keys()), xTicks=[f'{date[:4]}\n{months[int(date.split("-")[1])-1]}' for date in list(plotData.keys())], xTickFactor=6, filename='../../out/wcc26/preview/ratings.png')


def getGameData(pgnPath: str) -> pl.DataFrame:
    gameData = dict()
    keys = ["White", "Black", "WhiteElo", "BlackElo", "Date", "Event", "Result", "HighestCP", "LowestCP"]
    for key in keys:
        gameData[key] = list()

    with open(pgnPath, 'r') as pgn:
        while game := chess.pgn.read_game(pgn):
            if game.headers["Event"] in ['GM Stars Ramadan 2022']:
                continue

            highestCp = 20
            lowestCp = 20
            node = game
            while not node.is_end():
                node = node.variations[0]
                if node.comment:
                    cp = functions.readComment(node, True, True)[1]
                    highestCp = max(cp, highestCp)
                    lowestCp = min(cp, lowestCp)

            data = [game.headers["White"],
                    game.headers["Black"],
                    int(game.headers["WhiteElo"]),
                    int(game.headers["BlackElo"]),
                    game.headers["Date"],
                    game.headers["Event"],
                    game.headers["Result"],
                    highestCp,
                    lowestCp]

            for i, key in enumerate(keys):
                gameData[key].append(data[i])

    return pl.DataFrame(gameData)


def getMoveData(pgnPath: str) -> pl.DataFrame:
    moveData = dict()
    keys = ["White", "Black", "WhiteElo", "BlackElo", "Date", "Result", "Ply", "Turn", "EvalBefore", "EvalAfter", "WDLbefore", "WDLafter"]
    for key in keys:
        moveData[key] = list()

    with open(pgnPath, 'r') as pgn:
        while game := chess.pgn.read_game(pgn):
            if game.headers["Event"] in ['GM Stars Ramadan 2022']:
                continue

            white = game.headers["White"]
            black = game.headers["Black"]
            whiteElo = int(game.headers["WhiteElo"])
            blackElo = int(game.headers["BlackElo"])
            date = game.headers["Date"]
            result = game.headers["Result"]

            node = game
            cpBefore = 20
            wdlBefore = [220, 614, 166]
            ply = 0
            while not node.is_end():
                ply += 1
                node = node.variations[0]

                if node.comment:
                    wdl, cp = functions.readComment(node, True, True)
                elif not node.is_end():
                    print('No comment')
                    continue
                else:
                    continue

                data = [white, 
                        black,
                        whiteElo,
                        blackElo,
                        date,
                        result,
                        ply,
                        not node.board().turn,
                        cpBefore,
                        cp,
                        wdlBefore,
                        wdl]

                for i, key in enumerate(keys):
                    moveData[key].append(data[i])

                cpBefore = cp
                wdlBefore = wdl

    return pl.DataFrame(moveData, strict=False)


def plotTPRperQuarter(gameData: pl.DataFrame, player: str):
    tpr = dict()
    wins = dict()
    for row in gameData.iter_rows(named=True):
        dateIndex = int(row["Date"].split('.')[0]) + ((int(row["Date"].split('.')[1])-1)//3)/4

        if dateIndex not in tpr:
            tpr[dateIndex] = list()
            wins[dateIndex] = [0, 0, 0]

        result = row["Result"]
        if result == "1/2-1/2":
            points = 0.5
        if player in row["White"]:
            bestCP = row["HighestCP"]
            oppRating = row["BlackElo"]
            if result == "1-0":
                points = 1
            elif result == "0-1":
                points = 0
        elif player in row["Black"]:
            bestCP = -row["LowestCP"]
            oppRating = row["WhiteElo"]
            if result == "1-0":
                points = 0
            elif result == "0-1":
                points = 1
        else:
            print(f'Plyer {player} not found in game {row["White"]}-{row["Black"]}')

        tpr[dateIndex].append(oppRating + (points-0.5)*800)
        if points == 1:
            wins[dateIndex][0] += 1
        if bestCP >= 100:
            wins[dateIndex][1] += 1
        wins[dateIndex][2] += 1

    tpr = dict(sorted(tpr.items(), key=lambda x: x[0]))
    wins = dict(sorted(wins.items(), key=lambda x: x[0]))

    for quarter, r in tpr.items():
        print(quarter, sum(r)/len(r), len(r))

    for q, w in wins.items():
        print(q, w)


def plotPlayerComparison(gameData: list, players: list):
    winData = dict()
    lossData = dict()
    prData = dict()

    yearSplits = 4

    for playerIndex, (data, player) in enumerate(zip(gameData, players)):
        for row in data.iter_rows(named=True):
            dateIndex = int(row["Date"].split('.')[0]) + ((int(row["Date"].split('.')[1])-1)//(12/yearSplits))/yearSplits

            if dateIndex not in winData:
                winData[dateIndex] = [[0, 0, 0] for _ in range(len(players))]
                lossData[dateIndex] = [[0, 0, 0] for _ in range(len(players))]
                prData[dateIndex] = [[] for _ in range(len(players))]

            result = row["Result"]
            if result == "1/2-1/2":
                points = 0.5
            if player in row["White"]:
                highestCP = row["HighestCP"]
                lowestCP = row["LowestCP"]
                oppRating = row["BlackElo"]
                if result == "1-0":
                    points = 1
                elif result == "0-1":
                    points = 0
            elif player in row["Black"]:
                highestCP = -row["LowestCP"]
                lowestCP = -row["HighestCP"]
                oppRating = row["WhiteElo"]
                if result == "1-0":
                    points = 0
                elif result == "0-1":
                    points = 1
            else:
                print(f'Plyer {player} not found in game {row["White"]}-{row["Black"]}')
                continue

            if points == 1:
                winData[dateIndex][playerIndex][0] += 1
            if highestCP >= 100:
                winData[dateIndex][playerIndex][1] += 1
            winData[dateIndex][playerIndex][2] += 1

            if points == 0:
                lossData[dateIndex][playerIndex][0] += 1
            if lowestCP <= -100:
                lossData[dateIndex][playerIndex][1] += 1
            lossData[dateIndex][playerIndex][2] += 1

            prData[dateIndex][playerIndex].append([oppRating, points])

    winData = dict(sorted(winData.items(), key=lambda x: x[0]))
    lossData = dict(sorted(lossData.items(), key=lambda x: x[0]))
    prData = dict(sorted(prData.items(), key=lambda x: x[0]))

    winPlotData = dict()
    lossPlotData = dict()
    prPlotData = dict()
    startYear = 2024
    for date in winData.keys():
        if date < startYear:
            continue
        winPlotData[date] = list()
        for v in winData[date]:
            if v[2] != 0:
                winPlotData[date].append(v[1]/v[2])
                winPlotData[date].append(v[0]/v[2])
            else:
                winPlotData[date].extend([0, 0])

        lossPlotData[date] = list()
        for v in lossData[date]:
            if v[2] != 0:
                lossPlotData[date].append(v[1]/v[2])
                lossPlotData[date].append(v[0]/v[2])
            else:
                lossPlotData[date].extend([0, 0])

        prPlotData[date] = list()
        for v in prData[date]:
            if len(v) == 0:
                prPlotData[date].extend([0, 0])
            else:
                prPlotData[date].append(sum([x[0] for x in v])/len(v))
                prPlotData[date].append(sum([x[0] + (x[1]-0.5)*800 for x in v])/len(v))

    betterColors = plotting_helper.getColors(['slightly better', 'much better', 'blue', 'darkblue'])
    worseColors = plotting_helper.getColors(['orange', 'red', 'purple', 'darkpurple'])
    ratingColors = plotting_helper.getColors(['lightyellow', 'yellow', 'lightteal', 'darkteal'])
    months = ['Jan-Jun', 'Jul-Dec']
    months = ['Jan-Mar', 'Apr-Jun', 'Jul-Sep', 'Oct-Dec']
    outPath = '../../out/wcc26/preview/'
    plotting_helper.plotPlayerBarChart(list(winPlotData.values()), [f'{months[int((date-int(date))*yearSplits)]}\n{int(date)}' for date in winPlotData.keys()], 'Relative number of games', 'Relative number of better and won games every quarter since 2024', [f'{player} {result} games' for player in players for result in ['better', 'won']], colors=betterColors, filename=f'{outPath}better.png')
    plotting_helper.plotPlayerBarChart(list(lossPlotData.values()), [f'{months[int((date-int(date))*yearSplits)]}\n{int(date)}' for date in lossPlotData.keys()], 'Relative number of games', 'Relative number of worse and lost games every quarter since 2024', [f'{player} {result} games' for player in players for result in ['worse', 'lost']], colors=worseColors, filename=f'{outPath}worse.png')
    plotting_helper.plotPlayerBarChart(list(prPlotData.values()), [f'{months[int((date-int(date))*yearSplits)]}\n{int(date)}' for date in prPlotData.keys()], 'Rating', 'Opponent rating and performance rating every quarter since 2024', [f'{player} {context} rating' for player in players for context in ['opp', 'perf']], yMin=2400, yMaxFactor=1.02, colors=ratingColors, filename=f'{outPath}perfRating.png', ncol=4, loc='upper center')


def getFideRatedGames(playerData: dict, ratingHistoryDir: str = '../../out/fideRatingHistories/', filename: str = 'chessfide_history_'):
    games = dict()
    startYear = 2021
    for playerIndex, (fideID, birthYear) in enumerate(playerData.values()):
        with open(f'{ratingHistoryDir}{filename}{fideID}.csv', newline='') as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                date = row['period']
                if int(date[:4]) < startYear:
                    continue

                if date not in games:
                    games[date] = [[0, 0, 0] for _ in range(len(playerData))]

                for i, header in enumerate(['standard_games', 'rapid_games', 'blitz_games']):
                    games[date][playerIndex][i] += int(row[header])

    games = dict(sorted(games.items()))
    print(games)
    plotData = dict()
    for date, g in games.items():
        dateIndex = int(date.split('-')[0])
        if dateIndex not in plotData:
            plotData[dateIndex] = [0 for _ in range(len(playerData)*3)]
        for i in range(len(g)):
            for j in range(len(g[i])):
                plotData[dateIndex][i*3+j] += g[i][j]

    print(plotData)
    plotting_helper.plotPlayerBarChart(list(plotData.values()), [date for date in plotData.keys()], 'Number of games', 'Number of games per quarter', [f'{player} {timecontrol} games' for player in playerData.keys() for timecontrol in ['classical', 'rapid', 'blitz']])


def plotGamesAgainstMinRatings(gameData: list, players: list, minRatings: list):
    rData = dict()
    startYear = 2022
    split = 2
    for playerIndex, (data, player) in enumerate(zip(gameData, players)):
        for row in data.iter_rows(named=True):
            dateIndex = int(row["Date"].split('.')[0]) + ((int(row["Date"].split('.')[1])-1)//(12/split))/split
            if int(dateIndex) < startYear:
                continue

            if dateIndex not in rData:
                rData[dateIndex] = [[0 for _ in range(len(minRatings)+1)] for _ in range(len(players))]

            if player in row["White"]:
                oppRating = row["BlackElo"]
            elif player in row["Black"]:
                oppRating = row["WhiteElo"]
            else:
                print(f'Plyer {player} not found in game {row["White"]}-{row["Black"]}')
                continue

            if oppRating < minRatings[0]:
                rData[dateIndex][playerIndex][0] += 1
            else:
                for i, rating in enumerate(minRatings):
                    if i == len(minRatings)-1 or rating <= oppRating < minRatings[i+1]:
                        rData[dateIndex][playerIndex][i+1] += 1
                        break

    months = ['Jan-Jun', 'Jul-Dec']
    filename = '../../out/wcc26/preview/oppRatings'
    rData = dict(sorted(rData.items(), key=lambda x: x[0]))
    plotData = dict()
    for playerIndex in range(len(players)):
        playerData = [v[playerIndex] for v in rData.values()]
        plotting_helper.plotStackedBarChart(playerData, '', 'Percentage of games', f'Percentage of games by {players[playerIndex]} against opponents with different ratings', [f'<{minRatings[i]}' if i == 0 else f'{minRatings[i-1]}-{minRatings[i]}' if i < len(minRatings)-1 else f'{minRatings[i-1]}+' for i in range(len(minRatings)+1)], xTickLabels=[f'{months[int((date-int(date))*split)]}\n{int(date)}' for date in rData.keys()], colors=plotting_helper.getColors(['red', 'orange', 'yellow', 'teal', 'blue', 'purple', 'violet']), filename=f'{filename}_{players[playerIndex]}.png')

    # plotting_helper.plotPlayerBarChart(list(plotData.values()), [f'{int(date)%100}Q{int((date-int(date))*2)+1}' for date in plotData.keys()], 'Number of games', 'Number of games against players of some minimum rating', [f"{player}'s games against {rating} opponents" for player in players for rating in minRatings])


def plotMoveData(moveData: list, players: str, playerColors: list = plotting_helper.getDefaultColors(), minPly: int = 0):
    xsData = dict()
    sharpChange = dict()
    imbData = dict()
    startYear = 2022
    split = 2
    for playerIndex, (data, player) in enumerate(zip(moveData, players)):
        for row in data.iter_rows(named=True):
            dateIndex = int(row["Date"].split('.')[0]) + ((int(row["Date"].split('.')[1])-1)//(12/split))/split
            if dateIndex < startYear:
                continue

            if row["Ply"] < minPly:
                continue

            if dateIndex not in xsData:
                xsData[dateIndex] = [list() for _ in range(len(players))]
                sharpChange[dateIndex] = [list() for _ in range(len(players))]
                imbData[dateIndex] = [[0, 0, 0, 0] for _ in range(len(players))]

            if (player in row["White"] and row["Turn"]):
                xsl = max(functions.expectedScore(row["EvalBefore"])-functions.expectedScore(row["EvalAfter"]), 0)
                xsData[dateIndex][playerIndex].append(xsl)

                imbData[dateIndex][playerIndex][3] += 1
                if 5 <= xsl < 10:
                    imbData[dateIndex][playerIndex][0] += 1
                elif 10 <= xsl < 15:
                    imbData[dateIndex][playerIndex][1] += 1
                elif 15 <= xsl:
                    imbData[dateIndex][playerIndex][1] += 2

                if xsl < 5:
                    sharpChange[dateIndex][playerIndex].append(functions.lc0Rescale(row["WDLafter"])-functions.lc0Rescale(row["WDLbefore"]))
                    # sharpChange[dateIndex][playerIndex].append(functions.sharpnessLC0(row["WDLafter"])-functions.sharpnessLC0(row["WDLbefore"]))
            elif (player in row["Black"] and not row["Turn"]):
                xsl = max(functions.expectedScore(-row["EvalBefore"])-functions.expectedScore(-row["EvalAfter"]), 0)

                imbData[dateIndex][playerIndex][3] += 1
                if 5 <= xsl < 10:
                    imbData[dateIndex][playerIndex][0] += 1
                elif 10 <= xsl < 15:
                    imbData[dateIndex][playerIndex][1] += 1
                elif 15 <= xsl:
                    imbData[dateIndex][playerIndex][2] += 1

                xsData[dateIndex][playerIndex].append(xsl)
                if xsl < 5:
                    sharpChange[dateIndex][playerIndex].append(functions.lc0Rescale(row["WDLafter"])-functions.lc0Rescale(row["WDLbefore"]))
                    # sharpChange[dateIndex][playerIndex].append(functions.sharpnessLC0(row["WDLafter"])-functions.sharpnessLC0(row["WDLbefore"]))

    xsData = dict(sorted(xsData.items()))
    sharpChange = dict(sorted(sharpChange.items()))
    imbData = dict(sorted(imbData.items()))

    xsPlotData = dict()
    scPlotData = dict()
    imbPlotData = dict()
    for k, values in xsData.items():
        xsPlotData[k] = list()
        for v in values:
            if len(v) > 0:
                xsPlotData[k].append(sum(v)/len(v))
            else:
                xsPlotData[k].append(0)

    for k, values in sharpChange.items():
        scPlotData[k] = list()
        for v in values:
            if len(v) > 0:
                scPlotData[k].append(sum(v)/len(v))
            else:
                scPlotData[k].append(0)

    for k, values in imbData.items():
        imbPlotData[k] = list()
        for v in values:
            imbPlotData[k].extend([x/v[-1] for x in v[:-1]])

    months = ['Jan-Jun', 'Jul-Dec']
    plotting_helper.plotPlayerBarChart(list(xsPlotData.values()), [f'{months[int((date-int(date))*split)]}\n{int(date)}' for date in xsPlotData.keys()], 'Average expected score loss per move', f'Average expected score loss per move of {players[0]} and {players[1]} since 2024', [f'{player} XS loss' for player in players], colors=playerColors, filename='../../out/wcc26/preview/xsLoss.png')
    plotting_helper.plotPlayerBarChart(list(imbPlotData.values()), [f'{months[int((date-int(date))*split)]}\n{int(date)}' for date in imbPlotData.keys()], 'Number of moves', f'Inaccuracies, mistakes, blunders', [f'{player} {imb}' for player in players for imb in ['inaccuracies', 'mistakes', 'blunders']])#, colors=playerColors)
    plotting_helper.plotPlayerBarChart(list(scPlotData.values()), [f'{months[int((date-int(date))*split)]}\n{int(date)}' for date in scPlotData.keys()], 'Complexity change per move', f'Average complexity change per move of {players[0]} and {players[1]} since 2024', [f'{player} complexity change' for player in players], colors=playerColors)


if __name__ == '__main__':
    players = {'Sindarov': (14205483, 2005+12/12), 'Gukesh': (46616543, 2006+4/12), 'Firouzja': (12573981, 2003+5/12), 'Abdusattorov': (14204118, 2004+8/12), 'Pragg': (25059530, 2005+7/12), 'Arjun': (35009192, 2003+8/12), 'Keymer': (12940690, 2004+10/12)}
    # plotFideRatingData(players)
    # plotFideRatingData(dict(list(players.items())[:2]), startYear=2018)
    
    sindarovPGN = '../../out/sindarov_2021-2026_analysed.pgn'
    gukeshPGN = '../../out/gukesh_2021-2026_analysed.pgn'
    gameDataS = getGameData(sindarovPGN)
    gameDataG = getGameData(gukeshPGN)
    # plotGamesAgainstMinRatings([gameDataG, gameDataS], ['Gukesh', 'Sindarov'], [2500, 2600, 2650, 2700, 2725, 2750])
    # getFideRatedGames(dict(list(players.items())[:2]))
    # plotTPRperQuarter(gameDataG, 'Gukesh')
    # plotTPRperQuarter(gameDataS, 'Sindarov')
    # plotPlayerComparison([gameDataG, gameDataS], ['Gukesh', 'Sindarov'])
    moveDataS = getMoveData(sindarovPGN)
    moveDataG = getMoveData(gukeshPGN)
    plotMoveData([moveDataG, moveDataS], ['Gukesh', 'Sindarov'], playerColors=plotting_helper.getColors(['orange', 'blue']), minPly=20)
    # print(moveData)
