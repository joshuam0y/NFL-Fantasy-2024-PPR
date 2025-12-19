"""
nflapi.py

The API for interacting with the NFL dataset
"""

import pandas as pd
import sankey as sk
from collections import Counter


class NFLAPI:

    def __init__(self):
        self.nfl = None

    def load_nfl(self, filename):
        """ Load and store the nfl data """
        self.nfl = pd.read_csv(filename, skiprows=1)
        self.nfl.columns = self.nfl.columns.str.strip()
        self.nfl = self.nfl.dropna(how='all')
        self.nfl = self.nfl[self.nfl['Rk'].notna()]

    def get_positions(self):
        """ Fetch the list of unique positions """
        pos = self.nfl['FantPos'].dropna().unique()
        pos = [str(p).strip() for p in pos if str(p).strip() and str(p).strip() != 'nan']
        pos = sorted(pos)
        pos.insert(0, "All")
        return pos

    def extract_local_network(self, position, ppr, singular):
        cols_to_use = ['Player', 'FantPos', 'Tm', 'PPR']
        nfl = self.nfl[cols_to_use].copy()

        nfl = nfl[nfl['Player'].notna()]
        nfl = nfl[nfl['PPR'].notna()]
        nfl['PPR'] = pd.to_numeric(nfl['PPR'], errors='coerce')
        nfl = nfl[nfl['PPR'].notna()]

        nfl['FantPos'] = nfl['FantPos'].str.strip()
        nfl['Tm'] = nfl['Tm'].str.strip()
        nfl = nfl[nfl['PPR'] >= ppr]

        if position != "All":
            nfl = nfl[nfl['FantPos'] == position]

        nfl = nfl.sort_values('PPR', ascending=False)

        if not singular:
            counter = Counter(nfl['Tm'])
            exclude = [k for k, v in counter.items() if v == 1]
            nfl = nfl[~nfl['Tm'].isin(exclude)]

        nfl['Player_Info'] = nfl['Player'] + ' (' + nfl['Tm'] + ')'
        return nfl


def main():
    nflapi = NFLAPI()
    nflapi.load_nfl("nfl.csv")

    print("All column names in CSV:")
    print(nflapi.nfl.columns.tolist())
    print("\nFirst few rows:")
    print(nflapi.nfl.head())

    print("\nPositions available:", nflapi.get_positions())

    local = nflapi.extract_local_network("RB", 3, singular=False)
    print(local)

    sk.show_sankey(local, "FantPos", "Tm", vals="PPR")

if __name__ == '__main__':
    main()