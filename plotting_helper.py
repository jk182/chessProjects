import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import statistics
import math
import numpy as np


def getAllColors() -> dict:
    """
    This returns a dictionary with the colors mostly used for the posts
    """
    colors = dict()
    colors['background'] = '#e6f7f2'
    colors['orange'] = '#f8a978'
    colors['blue'] = '#689bf2'
    colors['red'] = '#fa5a5a'
    # colors['green'] = '#5afa8d'
    colors['green'] = '#5CEA5C'
    colors['lightteal'] = '#C1FFD7'
    colors['teal'] = '#7ed3b2'
    colors['darkteal'] = '#79B4B7'
    colors['pink'] = '#ff87ca'
    colors['purple'] = '#beadfa'
    colors['lightred'] = '#FD8A8A'
    colors['violet'] = '#744577'
    colors['yellow'] = '#f7cf77'
    colors['lightyellow'] ='#FCFFA6'
    colors['grey'] = '#758A93'
    colors['darkgreen'] = '#5D866C'
    colors['darkblue'] = '#434E78'
    # colors['darkgreen'] = '#B0D9B1'
    colors['darkorange'] = '#F39E60'
    # colors['darkred'] = '#E16A54'
    colors['darkred'] = '#ad351e'
    colors['rosa'] = '#F0A8D0'
    colors['black'] = '#111111'
    colors['darkpurple'] = '#8e70f9'
    colors['lightbrown'] = '#9E7676'
    colors['darkbrown'] = '#594545'

    colors['much better'] = '#4ba35a'
    colors['slightly better'] = '#9cf196'
    colors['equal'] = '#f0ebe3'
    colors['slightly worse'] = '#f69e7b'
    colors['much worse'] = '#ef4b4b'
    
    return colors


def getColor(name: str) -> str:
    """
    This returns the color of the given name
    """
    colors = getAllColors()
    if name not in colors.keys():
        return None

    return colors[name]


def getColors(names: list) -> list:
    """
    This returns the colors for a given list of names
    """
    colorsDict = getAllColors()
    colors = list()

    for name in names:
        if name in colorsDict.keys():
            colors.append(colorsDict[name])
        else:
            colors.append(colorsDict['blue'])
    return colors


def getDefaultColors() -> list:
    """
    This returns a list of default colors
    """
    return getColors(['blue', 'orange', 'green', 'purple', 'violet', 'rosa', 'red', 'grey', 'yellow', 'darkblue'])


def plotPlayerBarChart(data: list, xTickLabels: list, ylabel: str, title: str, legend: list, colors: list = None, xlabel: str = None, legendUnderPlot: bool = False, yTicks: list = None, yMin: float = None, yMaxFactor: float = 1.05, filename: str = None, **legendKwargs):
    """
    A general function to create bar charts, where each player (or group of players) gets multiple bars.
    data: list
        A list of lists. The n-th list is the data for the n-th player
    xTickLabels: list
        The labels for the x-ticks. Usually the player names
    ylabel: str
        Label of the y-axis
    title: str
        The title for the plot
    legend: list
        The name for each bar to show in the legend
    colors: list
        The colors used for the bars.
        If no value is given, a default value will be chosen
    filename: str
        The name to save the plot to.
        If no name is given, the plot will be shown instead of saved.
    **legendKwargs:
        Kwargs to adjust the legend
    """
    if not colors:
        colors = getDefaultColors()

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_facecolor(getColor('background'))
    plt.xticks(ticks=range(1, len(data)+1), labels=xTickLabels)

    # plt.axhline(1, color='black', linewidth=0.5, zorder=-1)

    if xlabel:
        ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)

    nBars = len(data[0])
    totalWidth = 0.8
    barWidth = totalWidth/nBars
    offset = barWidth * (1/2 - nBars/2)

    if yMin is None:
        yMin = 0
    yMax = 0

    for j in range(nBars):
        ax.bar([i+1+offset+(barWidth*j) for i in range(len(data))], [d[j] for d in data], color=colors[j%len(colors)], edgecolor='black', linewidth=0.5, width=barWidth, label=legend[j], zorder=1)
        yMax = max(yMax, max([d[j] for d in data]))
        yMin = min(yMin, min([d[j] for d in data]))

    fig.subplots_adjust(bottom=0.1, top=0.95, left=0.1, right=0.95)
    if legendUnderPlot:
        ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.05), ncol=5)
        fig.subplots_adjust(bottom=0.1, top=0.95, left=0.1, right=0.95)
    elif legendKwargs:
        ax.legend(**legendKwargs)
    else:
        ax.legend()

    if yTicks:
        ax.set_yticks(yTicks)

    ax.set_xlim(1-totalWidth*3/4, len(data)+totalWidth*3/4)
    ax.set_ylim(yMin, yMax * yMaxFactor)
    plt.title(title)
    plt.axhline(0, color='black', linewidth=0.5)

    if filename:
        plt.savefig(filename, dpi=300)
    else:
        plt.show()


def plotLineChartSingleX(data: list, xLabel: str, yLabel: str, title: str, legend: list, colors: list = None, hlineHeight: float = None, xTicks: list = None, linewidth: float = 2, xTickFactor: int = 5, multipleY: bool = False, secondYLabel: str = None, filename: str = None):
    """
    A general function to create line charts.
    data: list
        A list of lists, each list contains the data for one category
    xLabel, yLabel:
        Labels for the axes
    title: str
        Title of the plot
    legend: list
        Legend for each of the data lists
    colors: list
        Colors to be used of the lines.
        If no value is given, a default color palette will be chosen.
    hlineHeight: float
        If this is set, there will be a horizontal line at the specified height
    xTicks: list
        Labels for the x ticks
    linewidth: float
        Width of the lines in the graph
    xTickFactor: int
        How many labels get shown. A factor of 5 means that every 5th label gets shown
    multipleY: bool
        If this is set, there will be two differently scaled y-axes
        This currently only works for 2 data lists
    secondYLabel: str
        The label for the second y axis, when multipleY is set
    filename: str
        Then path to save the plot.
        If no name is given, the plot will be shown instead of saved.
    """
    if not colors:
        colors = getDefaultColors()

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_facecolor(getColor('background'))
    ax.set_xlabel(xLabel)

    xMin = 1
    xMax = 0
    yMin = 100000
    yMax = -100

    if multipleY:
        data2 = data[1]
        data = [data[0]]

    for i, d in enumerate(data):
        # ax.plot([(j+1)/2 for j in range(len(d))], d, color=colors[i%len(colors)], label=legend[i])
        ax.plot([j+1 for j in range(len(d))], d, color=colors[i%len(colors)], label=legend[i], linewidth=linewidth)
        xMax = max(xMax, len(d))
        yMin = min(yMin, min(d))
        yMax = max(yMax, max(d))

    ax.set_xlim(xMin, xMax)
    # ax.set_ylim(yMin-0.5, yMax+0.5)
    ax.set_ylim(yMin*0.95, yMax*1.05)
    ax.set_ylim(2300, 2810)
    # ax.set_ylim(0, yMax*1.05)
    if xTicks is not None:
        ax.set_xlim(1, len(xTicks))
        # ax.set_xticks([j+1 for j in range(len(data[-1]))])
        ax.set_xticklabels([x for i, x in enumerate(xTicks) if i % xTickFactor == 0])
        ax.xaxis.set_major_locator(ticker.LinearLocator((len(xTicks)-1)//xTickFactor + 1))
        # ax.xaxis.set_minor_locator(ticker.LinearLocator(21))
        # ax.set_xticklabels([f'+{t/100}' for t in xTicks if t%100 == 0])
    plt.title(title)
    ax.grid()
    if hlineHeight is not None:
        plt.axhline(hlineHeight, color='black', linewidth=0.5)

    if multipleY:
        ax2 = ax.twinx()
        ax2.set_ylabel(secondYLabel)
        ax2.plot([j+1 for j in range(len(data2))], data2, color=colors[1], label=legend[1], linewidth=linewidth)
        ax2.tick_params(axis='y', labelcolor=colors[1])

        ax.tick_params(axis='y', labelcolor=colors[0])
        ax.set_ylabel(yLabel)

        fig.subplots_adjust(bottom=0.1, top=0.95, left=0.07, right=0.93)

        # Get both legends in one box
        lines, labels = ax.get_legend_handles_labels()
        lines2, labels2 = ax2.get_legend_handles_labels()
        ax2.legend(lines + lines2, labels + labels2)# , loc='upper left')
    else:
        ax.set_ylabel(yLabel)
        ax.legend()
        fig.subplots_adjust(bottom=0.1, top=0.95, left=0.07, right=0.95)

    if filename:
        plt.savefig(filename, dpi=400)
    else:
        plt.show()


def plotAvgLinePlot(data: list, playerNames: list, ylabel: str, title: str, legend: list, colors: list = None, maxMoves: int = 39, useMedian: bool = False, filename: str = None):
    """
    This function plots the average values of move data
    """
    if not colors:
        colors = getDefaultColors()

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_facecolor('#e6f7f2')
    
    yMin = 0
    yMax = 0
    for k, d in enumerate(data):
        avg = list()
        minL = list()
        maxL = list()
        for i in range(maxMoves):
            l = [c[i] for c in d if len(c) > i]
            if useMedian:
                avg.append(statistics.median(l))
            else:
                avg.append(sum(l)/len(l))
        ax.plot(range(1, maxMoves+1), avg, color=colors[k%len(colors)], label=legend[k])
        yMin = min(yMin, min(avg))
        yMax = max(yMax, max(avg))
    
    plt.xlim(1, maxMoves)
    plt.ylim(yMin*1.05, yMax*1.05)
    ax.set_xlabel('Move Number')
    ax.set_ylabel(ylabel)
    ax.legend()
    plt.title(title)
    plt.axhline(0, color='black', linewidth=0.5)
    fig.subplots_adjust(bottom=0.1, top=0.95, left=0.08, right=0.95)

    if filename:
        plt.savefig(filename, dpi=400)
    else:
        plt.show()


def plotScatterPlot(xValues: list, yValues: list, xLabel: str, yLabel: str, title: str, scatterColors: list = None, legend: list = None, refFunction = None, alpha: float = 1, filename: str = None):
    """
    A general function to generate scatter plots
    """
    if not scatterColors:
        scatterColors = getDefaultColors()

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_facecolor(getColor('background'))
    
    xMin = min(xValues[0])
    xMax = max(xValues[0])
    for i in range(len(xValues)):
        if legend:
            ax.scatter(xValues[i], yValues[i], color=scatterColors[i%len(scatterColors)], alpha=alpha, label=legend[i])
        else:
            ax.scatter(xValues[i], yValues[i], color=scatterColors[i%len(scatterColors)], alpha=alpha)
        xMin = min(xMin, min(xValues[i]))
        xMax = max(xMax, max(xValues[i]))

    if refFunction:
        steps = 100
        xVals = [xMin + i/steps*(xMax-xMin) for i in range(steps+1)]
        if legend:
            ax.plot(xVals, [refFunction(x) for x in xVals], label=legend[-1])
        else:
            ax.plot(xVals, [refFunction(x) for x in xVals])

    if legend:
        ax.legend()

    offset = (xMax-xMin)*0.03
    ax.set_xlim(xMin-offset, xMax+offset)
    ax.set_xlabel(xLabel)
    ax.set_ylabel(yLabel)
    plt.title(title)
    fig.subplots_adjust(bottom=0.1, top=0.95, left=0.07, right=0.95)
    ax.set_xticks([i for i in range(1890, 2030, 10)])
    ax.set_axisbelow(True)
    ax.grid()

    if filename:
        plt.savefig(filename, dpi=400)
    else:
        plt.show()


def plotLineChart(xValues: list, yValues: list, xLabel: str, yLabel: str, title: str, legend: list, colors: list = None, refFunction = None, linewidth: float = 2, xMin: float = None, xMax: float = None, filename: str = None, grid: bool = False):
    if not colors:
        colors = getDefaultColors()

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_facecolor(getColor('background'))

    if xMin is None:
        xMin = min([min(x) for x in xValues])
    if xMax is None:
        xMax = max([max(x) for x in xValues])
    yMin = min([min(y) for y in yValues])
    yMax = max([max(y) for y in yValues])

    for i in range(len(xValues)):
        ax.plot(xValues[i], yValues[i], color=colors[i%len(colors)], label=legend[i], linewidth=linewidth)

    if refFunction:
        steps = 100
        xVals = [xMin + i/steps*(xMax-xMin) for i in range(steps+1)]
        ax.plot(xVals, [refFunction(x) for x in xVals], label=legend[-1], linewidth=linewidth, color=colors[1])

    ax.set_xlim(xMin, xMax)
    ax.set_ylim(yMin - 0.05*abs(yMin), yMax*1.05)
    # ax.set_ylim(0, yMax*1.05)
    ax.set_xlabel(xLabel)
    ax.set_ylabel(yLabel)
    # ax.set_yticks(range(10))

    ax.legend()
    plt.title(title)
    fig.subplots_adjust(bottom=0.1, top=0.95, left=0.1, right=0.95)

    if grid:
        ax.grid()

    if filename:
        plt.savefig(filename, dpi=400)
    else:
        plt.show()


def plotDistribution(xValues: list, yValues: list, barWidth: float, xLabel: str, yLabel: str, title: str, color = None, outline: bool = True, xMin: float = None, xMax: float = None, referenceFunction = None, logScale: bool = False, filename: str = None):
    if not color:
        color = getColor('blue')

    if outline:
        linewidth = 0.5
    else:
        linewidth = 0

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_facecolor(getColor('background'))

    if xMin is None:
        xMin = min(xValues) - barWidth/2
    if xMax is None:
        xMax = max(xValues) + barWidth/2

    if referenceFunction:
        xVals = [x*barWidth for x in range(math.floor(xMin), math.ceil(xMax/barWidth))]
        ax.plot(xVals, [referenceFunction(x) for x in xVals], color=getColor('orange'))

    ax.bar(xValues, yValues, width=barWidth, color=color, edgecolor='black', linewidth=linewidth)

    ax.set_xlim(xMin, xMax)

    ax.set_xlabel(xLabel)
    ax.set_ylabel(yLabel)
    if logScale:
        ax.set_yscale('log')
    plt.title(title)
    fig.subplots_adjust(bottom=0.1, top=0.95, left=0.1, right=0.95)

    if filename:
        plt.savefig(filename, dpi=400)
    else:
        plt.show()


def plotMultipleDistributions(xValues: list, yValues: list, barWidth: float, xLabel: str, yLabel: str, title: str, legend: list = None, multipleBars: bool = False, colors: list = None, outline: bool = True, xMin: float = None, xMax: float = None, referenceFunction = None, logScale: bool = False, filename: str = None, **kwargs):
    """
    This is used to plot multiple distibutins in one graph
    xValues: list
        A list of lists where each list is the x-data for one distribution
    yValues: list
        A lsit of lists where each list is the y-data for one distribution
    mutlipleBars: bool
        If this is true, the data will be shown as mutliple smaller bars next to each other
        Otherwise the distributions will be opaue and overlap each other
    """
    if not colors:
        colors = getDefaultColors()

    if outline:
        linewidth = 0.5
    else:
        linewidth = 0

    if multipleBars:
        barWidth /= len(xValues)
        offset = barWidth * (1/2 - len(xValues)/2)

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_facecolor(getColor('background'))

    if xMin is None:
        xMin = min([min(x) for x in xValues]) - barWidth/2
    if xMax is None:
        xMax = max([max(x) for x in xValues]) + barWidth/2

    if referenceFunction:
        xVals = [x*barWidth for x in range(math.floor(xMin), math.ceil(xMax/barWidth))]
        ax.plot(xVals, [referenceFunction(x) for x in xVals], color=colors[-1])

    for i in range(len(xValues)):
        label = legend[i] if legend else ''
        if multipleBars:
            ax.bar([x+1+offset+(barWidth*i) for x in xValues[i]], yValues[i], width=barWidth, color=colors[i], edgecolor='black', linewidth=linewidth, label=label)
        else:
            ax.bar(xValues[i], yValues[i], width=barWidth, color=colors[i], edgecolor='black', linewidth=linewidth, label=label, alpha=0.5)

    ax.set_xlim(xMin, xMax)

    ax.set_xlabel(xLabel)
    ax.set_ylabel(yLabel)

    if logScale:
        ax.set_yscale('log')

    if legend:
        ax.legend(*kwargs)
        
    plt.title(title)
    fig.subplots_adjust(bottom=0.1, top=0.95, left=0.1, right=0.95)

    if filename:
        plt.savefig(filename, dpi=400)
    else:
        plt.show()
        

def plotFunctions(functions: list, xMin: float, xMax: float, xLabel: str, yLabel: str, title: str, colors: list = None, legend: list = None, grid: bool = False, xTicks: list = None, yTicks: list = None, yMin: float = None, yMax: float = None, filename: str = None):
    if not colors:
        colors = getDefaultColors()

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_facecolor(getColor('background'))

    xVals = np.linspace(xMin, xMax, 1000)

    for i, function in enumerate(functions):
        if legend:
            label = legend[i]
        else:
            label = ''

        ax.plot(xVals, [function(x) for x in xVals], label=label, color=colors[i%len(functions)], linewidth=2)

    ax.set_xlim(xMin, xMax)
    if yMin is not None and yMax is not None:
        ax.set_ylim(yMin, yMax)

    ax.set_xlabel(xLabel)
    ax.set_ylabel(yLabel)

    if xTicks:
        ax.set_xticks(xTicks)
    if yTicks:
        ax.set_yticks(yTicks)

    plt.title(title)

    fig.subplots_adjust(bottom=0.1, top=0.95, left=0.1, right=0.95)

    if grid:
        ax.grid()

    if legend:
        ax.legend()

    if filename:
        plt.savefig(filename, dpi=400)
    else:
        plt.show()


def plotBoxplot(plotData: list, xLabel: str, yLabel: str, title: str, colors: list = None, xTickLabels: list = None, filename: str = None):
    if not colors:
        colors = getDefaultColors()

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_facecolor(getColor('background'))

    ax.boxplot(plotData, whis=100)# , showfliers=False)

    ax.set_xlabel(xLabel)
    ax.set_ylabel(yLabel)
    
    if xTickLabels:
        ax.set_xticks(ticks=range(1, len(xTickLabels)+1), labels=xTickLabels, rotation=45, ha='right', rotation_mode='anchor')
        ax.tick_params('x', length=4, labelsize=9, pad=0)

    plt.title(title)
    fig.subplots_adjust(bottom=0.2, top=0.95, left=0.1, right=0.95)

    if filename:
        plt.savefig(filename, dpi=400)
    else:
        plt.show()


def plotStackedBarChart(plotData: list, xLabel: str, yLabel: str, title: str, legend: list, colors: list = None, xTickLabels: list = None, legendOnRight: bool = False, filename: str = None):
    if not colors:
        colors = getDefaultColors()

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_facecolor(getColor('background'))
    if legend is None:
        noLegend = True
    else:
        noLegend = False
    
    for i, data in enumerate(plotData):
        bottom = 0
        factor = 100/sum(data)

        for j, d in enumerate(data):
            if noLegend:
                label = '_nolegend_'
            else:
                label = legend[j]

            ax.bar(i, d*factor, bottom=bottom, color=colors[j], edgecolor='black', linewidth=0.2, label=label)
            bottom += d*factor
        noLegend = True

    if xTickLabels:
        ax.set_xticks(ticks=range(len(xTickLabels)), labels=xTickLabels)

    if len(plotData) > 10:
        plt.xticks(rotation=45, ha='right', rotation_mode='anchor')
        ax.tick_params('x', length=4, labelsize=9, pad=0)
        bottom = 0.2
    elif xTickLabels:
        bottom = 0.15
        legendY = -0.09
    else:
        bottom = 0.1
        legendY = -0.04

    ax.yaxis.set_major_formatter(ticker.PercentFormatter())
    plt.title(title)
    ax.set_xlim(-0.5, len(plotData)-0.5)
    ax.set_ylim(0, 100)
    ax.set_xlabel(xLabel)
    ax.set_ylabel(yLabel)
    if legendOnRight:
        middle = 0.5 + 0.06*len(legend)/2
        ax.legend(loc='upper center', bbox_to_anchor=(1.06, 0.64), ncol=1)
        fig.subplots_adjust(bottom=bottom, top=0.95, left=0.09, right=0.9)
    elif legend:
        ax.legend(loc='upper center', bbox_to_anchor=(0.5, legendY), ncol=7)
        fig.subplots_adjust(bottom=bottom, top=0.95, left=0.09, right=0.95)
    else:
        fig.subplots_adjust(bottom=bottom, top=0.95, left=0.09, right=0.95)


    if filename:
        plt.savefig(filename, dpi=300)
    else:
        plt.show()

