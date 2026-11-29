# Le successioni bersaglio

*Nome, termini e note copiati dall'OEIS il 29 novembre 2026 (testo dell'OEIS, in inglese, licenza CC BY-SA 4.0). E' tutto cio' che un'ape puo' sapere della definizione: se un nome ti sembra ambiguo, la prova e' riprodurre i termini noti.*

### `A292881` — Number of n-step closed paths on the E6 lattice.

Offset 0. Termini noti (10): `1, 0, 72, 1440, 54216, 2134080, 93993120, 4423628160, 219463602120, 11341793393280`

- (comment) Calculated by brute force computational enumeration.
- (comment) The moments of the imaginary part of the suitably normalized E6 lattice Green's function.
- (formula) Summed combinatorial expressions and recurrence relations for this sequence exist, but have not been determined. These would allow one to write a differential equation or hypergeometric expression for the E6 lattice Green's function.

### `A292882` — Number of n-step closed paths on the E7 lattice.

Offset 0. Termini noti (9): `1, 0, 126, 4032, 228690, 14394240, 1020623940, 78353170560, 6393827197170`

- (comment) Calculated by brute force computational enumeration.
- (comment) The moments of the imaginary part of the suitably normalized E7 lattice Green's function.
- (formula) Summed combinatorial expressions and recurrence relations for this sequence exist, but have not been determined. These would allow one to write a differential equation or hypergeometric expression for the E7 lattice Green's function.

### `A292883` — Number of n-step closed paths on the E8 lattice.

Offset 0. Termini noti (9): `1, 0, 240, 13440, 1260720, 137813760, 17141798400, 2336327078400, 341350907713200`

- (comment) Calculated by brute force computational enumeration.
- (comment) The moments of the imaginary part of the suitably normalized E8 lattice Green's function.
- (formula) Summed combinatorial expressions and recurrence relations for this sequence exist, but have not been determined. These would allow one to write a differential equation or hypergeometric expression for the E8 lattice Green's function.

### `A239370` — Words of length n over the alphabet {0,...,n-1} that avoid the pattern 1122.

Offset 0. Termini noti (8): `1, 1, 4, 27, 250, 2915, 40806, 664944`


### `A239372` — Words of length n over the alphabet {0,...,n-1} that avoid the pattern 1212.

Offset 0. Termini noti (8): `1, 1, 4, 27, 250, 2915, 40746, 661304`


### `A239380` — Words of length n over the alphabet {0,...,n-1} that avoid the pattern 2413.

Offset 0. Termini noti (8): `1, 1, 4, 27, 255, 3028, 41966, 646404`


### `A239298` — Words of length n over the alphabet {0,...,n-1} that are 1342-avoiding.

Offset 0. Termini noti (11): `1, 1, 4, 27, 255, 3028, 41972, 647034, 10760307, 189317370, 3478597980`

- (ext) a(8)-a(10) from _Giovanni Resta_, Mar 14 2014

### `A235456` — Number of non-equivalent (mod D_4) ways to arrange 5 points on an n X n square grid so that no three points are collinear.

Offset 3. Termini noti (12): `5, 217, 3192, 27041, 149217, 650566, 2317137, 7124316, 19459757, 48617666, 111797647, 241575473`

- (comment) Column 5 of A235453.
- (comment) Without the restriction "non-equivalent (mod D_4)" the numbers are given by A194190, n >= 3.
- (ext) a(13), a(14) from _Heinrich Ludwig_, Nov 16 2016

### `A235457` — Number of non-equivalent (mod D_4) ways to arrange 6 points on an n X n square grid so that no three points are collinear.

Offset 3. Termini noti (12): `1, 142, 4699, 77970, 672506, 4338248, 21167201, 85351595, 294664274, 911848844, 2528561187, 6501165477`

- (comment) Column 6 of A235453.
- (comment) Without the restriction "non-equivalent (mod D_4)" the numbers are given by A194191, n >= 3.
- (ext) a(13), a(14) from _Heinrich Ludwig_, Nov 16 2016

### `A234354` — Number of non-equivalent (mod D_3) ways to arrange 6 indistinguishable points on a triangular grid of side n so that no three points are collinear.

Offset 4. Termini noti (14): `1, 47, 1112, 11743, 82988, 433372, 1820163, 6459496, 20287372, 57129426, 147915285, 356109110, 804785159, 1722171831`

- (comment) Column 6 of triangle A234350.
- (comment) Without the restriction "non-equivalent (mod D_3)" the numbers are given by A194134.
- (ext) a(14)-a(17) from _Heinrich Ludwig_, Apr 19 2016

### `A243214` — Number of ways to place 5 points on a triangular grid of side n, so that no three of them are vertices of an equilateral triangle with sides parallel to the grid.

Offset 3. Termini noti (18): `0, 63, 1566, 13971, 77124, 319206, 1083723, 3181401, 8344854, 20006349, 44548227, 93248628, 185176866, 351410664, 640972980, 1129067352, 1928196432, 3203016813`

- (formula) a(n) = (n^10 + 5*n^9 - 10*n^8)/3840 + O(n^7)

### `A243720` — Number of inequivalent (mod D_8) ways to place 5 nonattacking knights on an n X n board.

Offset 3. Termini noti (15): `2, 49, 1244, 12329, 81900, 398907, 1562362, 5153001, 14907120, 38753358, 92417760, 204977323, 427812496, 847346181, 1604300270`

- (formula) a(n) = (n^10 - 90*n^8 + 240*n^7 + 3235*n^6)/960 + O(n^5) for n >= 8.

### `A359025` — Number of inequivalent tilings of a 9 X n rectangle using integer-sided square tiles.

Offset 0. Termini noti (9): `1, 1, 30, 163, 2403, 32097, 459957, 6542578, 93604244`


