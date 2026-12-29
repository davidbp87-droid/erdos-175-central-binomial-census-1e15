# Adversarial verification — Erdős 175 f(n) census to 10^15

All runs under `nice -n 10` on 2026-12-29.

1. **Pilot reproduction (known answer).** `census175aq1.c` at N=10^9:
   candidates 767855; counts f=1..6: 0, 31, 212, 1995, 16254, 139389;
   largest 1056, 540928, 537927682, 939786752, 973096960;
   min ratio 4/ln(537927682) ≈ 0.198972954446. Identical to the earlier
   census VERIFIED by EPAD (submission 8e3wx5, 25 Dec 2026).
   (`census-1e9-pilot.log`)

2. **Independent second implementation.** `verify2.cpp` differs in
   candidate generation (Gosper's hack vs recursion on highest bit),
   v_p formula (Legendre floor sums vs Kummer carries) and ratio-minimum
   tracking (exact integer comparison bestn^f vs n^bestf vs floating
   point). At N=10^15 it agrees on: candidates 18257521; counts
   0/31/212/1996/16732/175302; largest values; dyadic-block minima
   (witnesses may differ); min ratio 6/ln(633868654739520) ≈
   0.176041549713; and its f≤5 list is byte-identical to
   `f_le_5_1e15.txt` (`cmp` clean). (`verify2.log`)

3. **Third-formula row check + direct definition + negative controls.**
   `verify.py` recomputes every one of the 18971 listed rows exactly
   using the Legendre digit-sum formula (2·s_p(n) − s_p(2n))/(p−1),
   with a witness prime when f > popcount(n) and a proof of no
   v_p ≥ f+1 via p^(f+1) ≤ 2n; checks counts, largest values, block
   minima 2..49 (f=6 witnesses for blocks 40..49), and the ratio
   minimum against the f≥7 bound 7/ln(10^15) ≈ 0.202671. It also
   factors the exact integer C(2n,n) for 5 ≤ n ≤ 300 and agrees with
   the digit-sum v_p. Negative controls — one f altered, duplicate row,
   largest f=5 row dropped, spurious row n=10^15 f=5, unsorted rows —
   are all rejected. (`verify.log`: ALL CHECKS PASS)

4. **Small-range brute force.** Census at N=10000 (counts f=2..6:
   31/165/703/1578/2332; largest 1056/8352/9792/10000/9996; min ratio
   2/ln(1056)) agrees with a brute-force exact-f computation over
   *all* 5 ≤ n ≤ 10000 (no popcount candidate restriction).

5. **Checkpoint/resume.** Rerunning the 10^9 pilot with its completed
   checkpoint and output file resumes at h=31, appends nothing
   (18492 rows before and after), and reports identical counts.

6. **Clean-copy reproduction.** `./run.sh` from a fresh copy of this
   package: pilot 10^9, census 10^15, verify2 recount, verify.py —
   PASS (see `clean_copy.log`).

Edge cases considered: n=5 (f=2, block 2^2 witness); powers of two
(popcount 1, f from odd primes only); the unique f=4 value beyond 10^9
(n=1090519552); ratio-minimum uniqueness is not claimed — the minimum
value and an attaining n are exact, ties would not change the bound.
