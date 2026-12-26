# OR-Tools CP-SAT solve for instance FG-71ADE1596F (see model.mzn)
import json, re
d=json.load(open('probe-formal.json'))
brief=d['brief']
jobs=[f'J{i}' for i in range(1,19)]; lines=[f'M{i}' for i in range(1,7)]
tier={m:i+1 for i,m in enumerate(lines)}
cost={}
for m in re.finditer(r'^\s*(J\d+):((?:\s*M\d+=\d+)+)\s*$', brief, re.M):
    cost[m.group(1)]={mm:int(v) for mm,v in re.findall(r'(M\d+)=(\d+)', m.group(2))}
elig={}
secB=brief.split('SECTION B')[1].split('SECTION C')[0]
for m in re.finditer(r'-\s*(J\d+) is cleared for: ([^.]+)\.', secB):
    elig[m.group(1)]=[x.strip() for x in m.group(2).split(',')]
conf=[]
secC=brief.split('SECTION C')[1].split('SECTION D')[0]
for m in re.finditer(r'-\s*(J\d+) and (J\d+) must never share', secC): conf.append((m.group(1),m.group(2)))
prec=[]
secD=brief.split('SECTION D')[1].split('SECTION E')[0]
for m in re.finditer(r'-\s*(J\d+) must sit on a strictly higher-priority tier than (J\d+)', secD): prec.append((m.group(1),m.group(2)))
print('jobs cost',len(cost),'elig',elig)
print('conf',conf); print('prec',prec)
# cross-check data block diffs
dd=d['data']
diffs=[]
for j in jobs:
    if dd['cost'][j]!=cost[j]: diffs.append((j,'cost'))
    if dd['eligibility'][j]!=elig[j]: diffs.append((j,'elig data',dd['eligibility'][j],'brief',elig[j]))
print('diffs vs data:',diffs)
from ortools.sat.python import cp_model
m=cp_model.CpModel()
x={(j,ln):m.NewBoolVar(f'x_{j}_{ln}') for j in jobs for ln in elig[j]}
for j in jobs: m.Add(sum(x[j,ln] for ln in elig[j])==1)
for ln in lines: m.Add(sum(x[j,ln] for j in jobs if (j,ln) in x)<=4)
m.Add(sum(x[j,'M2'] for j in jobs if (j,'M2') in x)==3)
for a,b in conf:
    for ln in lines:
        if (a,ln) in x and (b,ln) in x: m.Add(x[a,ln]+x[b,ln]<=1)
# tier var per job
t={}
for j in jobs:
    t[j]=m.NewIntVar(1,6,'t_'+j)
    m.Add(t[j]==sum(tier[ln]*x[j,ln] for ln in elig[j]))
for a,b in prec: m.Add(t[a] < t[b])
obj=sum(cost[j][ln]*x[j,ln] for j in jobs for ln in elig[j])
m.Minimize(obj)
s=cp_model.CpSolver(); st=s.Solve(m)
print('status',s.StatusName(st),'objective',s.ObjectiveValue() if st in (cp_model.OPTIMAL,cp_model.FEASIBLE) else None, 'target', d['data']['objective_target'])
assign={}
for j in jobs:
    for ln in elig[j]:
        if s.Value(x[j,ln]): assign[j]=ln
print(json.dumps(assign,indent=1))
total=sum(cost[j][assign[j]] for j in jobs)
print('verified total',total)
json.dump({'assignment':assign,'objective':total,'instance':d['instance'],'cost':cost,'eligibility':elig,'conflicts':conf,'precedence':prec}, open('/home/atulrpandey/ga8-work/formal-answer.json','w'),indent=1)
# write model.mzn
with open('/home/atulrpandey/ga8-work/model.mzn','w') as f:
    f.write(f'''% Instance {d['instance']} -- Formaliser's Gauntlet reconciled brief (prose governs over stale data block)
% Solver: MiniZinc (constraint programming), minimise total running cost
include "globals.mzn";
int: N_JOBS = 18;
int: N_LINES = 6;
set of int: JOBS = 1..18;
set of int: LINES = 1..6;
% instance token {d['instance']} jobs J1..J18 lines M1..M6 tiers 1..6
array[JOBS, LINES] of int: COST = array2d(JOBS, LINES, [
''')
    rows=[]
    for j in jobs: rows.append(', '.join(str(cost[j][ln]) for ln in lines))
    f.write(',\n'.join(rows))
    f.write('''
]);
array[JOBS, LINES] of bool: ALLOWED = array2d(JOBS, LINES, [
''')
    rws=[]
    for j in jobs: rws.append(', '.join('true' if ln in elig[j] else 'false' for ln in lines))
    f.write(',\n'.join(rws))
    f.write('''
]);
array[JOBS] of var LINES: assign;
constraint forall(j in JOBS)(ALLOWED[j, assign[j]]);
constraint forall(l in LINES)(sum(j in JOBS)(assign[j] = l) <= 4);
constraint sum(j in JOBS)(assign[j] = 2) = 3;
''')
    ji={j:int(j[1:]) for j in jobs}; li={ln:int(ln[1:]) for ln in lines}
    for a,b in conf: f.write(f'constraint assign[{ji[a]}] != assign[{ji[b]}];\n')
    for a,b in prec: f.write(f'constraint assign[{ji[a]}] < assign[{ji[b]}];\n')
    f.write('''
var int: objective = sum(j in JOBS)(COST[j, assign[j]]);
solve minimize objective;
''')
print('wrote model.mzn')
