% Instance FG-71ADE1596F -- Formaliser's Gauntlet reconciled brief (prose governs over stale data block)
% Solver: MiniZinc (constraint programming), minimise total running cost
include "globals.mzn";
% minizinc model -- solver: minizinc (constraint programming), also solved with ortools cp-sat and verified with z3
% jobs: J1 J2 J3 J4 J5 J6 J7 J8 J9 J10 J11 J12 J13 J14 J15 J16 J17 J18
% lines: M1 M2 M3 M4 M5 M6

int: N_JOBS = 18;
int: N_LINES = 6;
set of int: JOBS = 1..18;
set of int: LINES = 1..6;
% instance token FG-71ADE1596F jobs J1..J18 lines M1..M6 tiers 1..6
array[JOBS, LINES] of int: COST = array2d(JOBS, LINES, [
8, 11, 1, 13, 9, 13,
13, 7, 1, 10, 11, 10,
9, 9, 9, 1, 11, 7,
1, 13, 8, 9, 10, 12,
1, 13, 7, 9, 2, 12,
11, 13, 3, 9, 8, 8,
9, 8, 13, 2, 9, 7,
11, 2, 11, 9, 7, 8,
12, 1, 10, 8, 7, 11,
12, 3, 10, 12, 7, 7,
1, 7, 11, 11, 11, 9,
13, 10, 9, 8, 2, 8,
1, 7, 9, 8, 9, 9,
10, 8, 9, 11, 10, 3,
12, 9, 13, 9, 3, 9,
10, 12, 12, 3, 12, 9,
1, 8, 10, 11, 9, 12,
11, 11, 12, 12, 10, 3
]);
array[JOBS, LINES] of bool: ALLOWED = array2d(JOBS, LINES, [
false, false, true, true, true, false,
true, false, true, true, false, true,
false, true, false, true, false, false,
true, true, false, false, true, true,
true, false, false, false, true, false,
false, true, true, true, false, true,
false, true, false, true, false, false,
true, true, false, true, true, false,
false, true, false, false, true, false,
true, true, false, false, true, false,
true, false, false, true, false, true,
false, true, false, false, true, false,
true, false, true, false, true, false,
false, true, false, false, false, true,
true, false, false, false, true, true,
true, true, false, true, false, false,
true, true, true, false, false, false,
false, true, false, false, false, true
]);
array[JOBS] of var LINES: assign;
constraint forall(j in JOBS)(ALLOWED[j, assign[j]]);
constraint forall(l in LINES)(sum(j in JOBS)(assign[j] = l) <= 4);
constraint sum(j in JOBS)(assign[j] = 2) = 3;
constraint assign[12] != assign[2];
constraint assign[17] != assign[5];
constraint assign[3] != assign[9];
constraint assign[2] != assign[4];
constraint assign[1] != assign[7];
constraint assign[10] < assign[14];
constraint assign[8] < assign[6];
constraint assign[2] < assign[18];
constraint assign[4] < assign[7];

var int: objective = sum(j in JOBS)(COST[j, assign[j]]);
solve minimize objective;
