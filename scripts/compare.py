# /// script
# requires-python = ">=3.11"
# dependencies = [
#     "matplotlib>=3.11.2",
#     "numpy>=2.4.6",
# ]
# ///
"""Plot one CW2 metric at a time, using the same units for every stage."""

import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


def delay_ps(resistance_kohm, capacitance_ff):
    """50% crossing of a first-order step response."""
    return np.log(2) * resistance_kohm * capacitance_ff


def switching_uw(activity, load_ff, supply_v, frequency_mhz):
    """Activity counts charging transitions per cycle."""
    return activity * load_ff * supply_v**2 * frequency_mhz / 1000


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv', type=Path)
    parser.add_argument('metric', help='quantity and unit, e.g. Delay (ps)')
    args = parser.parse_args()
    stages = ['Theory', 'Schematic', 'Post-layout']
    with args.csv.open(newline='') as source:
        reader = csv.reader(source)
        if next(reader, None) != ['Case', *stages]:
            parser.error('expected Case,Theory,Schematic,Post-layout')
        rows = list(reader)
    if not rows or any(len(row) != 4 or not row[0].strip() for row in rows):
        parser.error('each case needs a label and three values')
    values = np.array([row[1:] for row in rows], dtype=float)
    if not np.isfinite(values).all():
        parser.error('all three stages need finite values')

    plt.rcParams['font.size'] = 12
    fig, ax = plt.subplots(figsize=(6.6, 4), layout='constrained')
    x = np.arange(len(rows))
    for offset, stage, series in zip((-0.26, 0, 0.26), stages, values.T):
        ax.bar(x + offset, series, width=0.25, label=stage)
    ax.set_xticks(x, [row[0] for row in rows])
    ax.set_ylabel(args.metric)
    ax.legend(ncols=3, loc='lower center', bbox_to_anchor=(0.5, 1))
    fig.savefig(args.csv.with_suffix('.comparison.pdf'))


if __name__ == '__main__':
    main()
