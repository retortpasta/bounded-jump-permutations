# Minimal recurrences for permutations with bounded adjacent jumps

**Yusuke Saito** · 4 December 2026 · Research preprint

[Paper (PDF)](paper/main.pdf) · [日本語解説](README.ja.md) · [All coefficients for jump bound five](data/width-5.json)

In how many orders can we visit the numbers from 1 to $n$, if consecutive numbers can differ by at most five? Either endpoint is free. For $n=7$ the only forbidden neighboring pair is 1 and 7, so the answer is $7!-2\cdot6!=3{,}600$. We determine an exact recurrence for all $n$, prove that its order **238** is minimal, and find the limiting ratio between consecutive counts.

## Results

Write $a_k(n)$ for the number of permutations with maximum jump at most $k$, with $a_k(0)=1$. Each undirected Hamiltonian path in the $k$th power of a path yields two permutations for $n\ge2$. Here are the degrees of the reduced generating function $P_k(z)/Q_k(z)$.

| Jump bound | Degree of numerator | Minimum recurrence order | First index valid for all subsequent terms |
|---:|---:|---:|---:|
| 3 | 20 | 19 | 21 |
| 4 | 68 | 67 | 69 |
| 5 | 239 | **238** | 240 |

If $Q_k(z)=1+q_1z+\cdots+q_dz^d$, then $a_k(n)=-\sum_{j=1}^{d} q_j a_k(n-j)$ from the indicated index. The JSON files contain the entire numerator and denominator in ascending order. Together they specify every initial value as well. [Width 3](data/width-3.json) · [Width 4](data/width-4.json) · [Width 5](data/width-5.json)

For width five, $a_5(n+1)/a_5(n)$ tends to **3.501246308759075064019…**. The paper identifies this constant as the reciprocal of the unique zero of $Q_5$ in the closed disk of radius $7/24$, with a proof using integer arithmetic. [Growth certificate](verify_growth.py)

## How to count

Process the labels in order of **value**. When inserting label $t+1$, only the most recent $k$ labels are close enough to connect to it. Keeping their degrees and a record of which ones are already joined suffices to count paths without forming a cycle. At width five this gives 921 reachable states. A finite matrix identity propagates the verified recurrence to all larger indices.

![Inserting label 7 for a jump bound of 3 merges two path components. The labels still available for future edges are shaded.](assets/step-example.png)

General rationality for fixed $k$ was established by Avgustinovich and Kitaev. The explicit counting problem was raised on MathOverflow in 2010. For widths three and four the fractions above prove the empirical formulas posted by Andrew Howroyd and Alois P. Heinz in 2016. For width five the OEIS entry gives terms through $n=100$. [Avgustinovich–Kitaev](https://doi.org/10.1016/j.disc.2007.03.079) · [2010 question](https://mathoverflow.net/q/28649) · [A174700](https://oeis.org/A174700) · [A174701](https://oeis.org/A174701) · [A174702](https://oeis.org/A174702)

## Reproduce

All counts and certificates run in Python 3 using the standard library. The following examples return the exact term and a modular term, respectively.

```sh
python3 count.py 5 101
# 51422865674955388216226449942999828553932415441556497690
python3 count.py 5 1000000000 --mod 1000000007
# 495511436
```

Run `python3 verify.py` for exact transfer, coprimality and independent subset-enumeration checks. Run `python3 verify_sources.py` for the earlier formulas and reference tables, and `python3 verify_growth.py` for the dominant pole. To rebuild the PDF, run `pdflatex main.tex` twice inside `paper/`. [LaTeX source](paper/main.tex)

Code is available under the [MIT License](LICENSE), and the original manuscript and illustration under [CC BY 4.0](LICENSE-docs). Attribution for the separately sourced OEIS reference data is in [literature.json](data/literature.json).
