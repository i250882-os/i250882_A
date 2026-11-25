# CS1005 Discrete Structures — Fall 2026

## Group and parameters

**Members / roll numbers:** Usman Hanif (25L-0939), Taheem Latif (24i-0680), Rumail Nauman (25i-0794), Hashim Yaseen (25i-0882).  
**Section:** A.  
**R:** `939 + 680 + 794 + 882 = 3295`.

The top-20 departments by internal edge count are `[14, 4, 7, 21, 1, 10, 17, 0, 15, 11, 19, 13, 16, 36, 5, 9, 8, 22, 37, 20]`. Pair index `3295 mod 190 = 65` corresponds to positions `(3, 15)`, so department A is 21 and department B is 9. The random graph count is 29, swap multiplier is 6, and seed is 3295. The program recalculates the values from source data, prints them, and writes them to `results.json`.

## Run

Requires Python 3.10+. On first run the program downloads the two SNAP data files into `data/`. The chart is written as a self-contained SVG using Python's standard library.

```powershell
python main.py --r 3295
```

The outputs are `results.json` and `motif_zscores.svg`. The chart contains two bars per class and dashed thresholds at +2 and -2; its title includes R. The code removes self-loops and duplicate edges when loading the graph.

## Method notes

Class numbers use the required canonical bit encoding and connected class codes `3, 6, 7, 10, 11, 15, 21, 23, 25, 27, 30, 31, 63`. `triad_census` generates candidate triples from pairs of undirected neighbors and deduplicates them in a set. `randomize` attempts the stated double-edge swaps and asserts that in- and out-degree sequences are preserved. Random graphs are independently initialized from the original departmental graph, with deterministic distinct seeds derived from R. Z-scores use population standard deviation; zero deviation gives Z=0.

Hand example for `triad_class`: with nodes `(0, 1, 2)` and edges `{(0,1), (0,2)}`, the encoding is `bit 0 + bit 1 = 3`; its canonical code is 3, so it is Class 1.

## Results and comparison

Department 21 has 61 nodes and 601 internal edges; department 9 has 32 nodes and 146 internal edges. Each department is compared against 29 degree-preserving random networks, using six swap attempts per original edge per network.

| Class | A count | B count | A Z | B Z |
|---:|---:|---:|---:|---:|
| 1 | 126 | 7 | -11.713 | -6.394 |
| 2 | 113 | 21 | -13.858 | -7.198 |
| 3 | 908 | 102 | -2.641 | -1.648 |
| 4 | 44 | 4 | -8.767 | -6.993 |
| 5 | 19 | 1 | -7.348 | -3.308 |
| 6 | 174 | 10 | -6.726 | -3.100 |
| 7 | 420 | 56 | -4.708 | -4.005 |
| 8 | 919 | 162 | 15.752 | 11.033 |
| 9 | 0 | 0 | -4.599 | -3.269 |
| 10 | 30 | 3 | -11.513 | -5.541 |
| 11 | 41 | 6 | -9.199 | -3.560 |
| 12 | 423 | 42 | -10.482 | -0.786 |
| 13 | 985 | 49 | 13.370 | 9.011 |

Both departments share strong motifs in Classes 8 and 13, with higher Z-scores in department 21, so these triad patterns stand out more strongly there relative to its degree-preserving null model. Department 21 also has more negative deviations across Classes 1–7 and 9–12, while department 9's Class 12 is not significant. The result suggests both departments favor the same two triad structures, with department 21 showing a sharper contrast against its randomized baseline. A swap preserves each sender's out-degree and each receiver's in-degree because each accepted swap removes and adds one outgoing edge for each source and one incoming edge for each destination. This controls for degree structure in the null model, so unusually high or low counts can be interpreted relative to degree-preserving random graphs.

## Contributions

| Member | Contribution |
|---|---|
| Usman Hanif | To be completed with their actual work before submission. |
| Taheem Latif | To be completed with their actual work before submission. |
| Rumail Nauman | To be completed with their actual work before submission. |
| Hashim Yaseen | To be completed with their actual work before submission. |

Each group member should make their own commits from their own account as required by the assignment. Replace this table with an accurate record of individual work.
