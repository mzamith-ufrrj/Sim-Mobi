import numpy as np
import pprint as pp
import matplotlib.pyplot as plt
import math
import argparse

parser = argparse.ArgumentParser()
parser.add_argument("--population", default=10, help="Number of commuters", type=int)
parser.add_argument("--poptype", default="random", help="Type of population (random, normal)", type=str)
parser.add_argument("--popparams", default="0.7_0.1_0.2", help="Mean preferences of population", type=str)
parser.add_argument("--social_thres", default=0.1, help="Max. neighbor distance", type=float)
parser.add_argument("--policy", action="store_true", help="Activate policy mode")
parser.add_argument("--poltype", default="market", help="Policy type (market, pref, others)", type=str)
parser.add_argument("--polintensity", default=0.1, help="Policy intensity", type=float)
parser.add_argument("--nmin", default=0.1, help="Minimum need satisfaction", type=float)
parser.add_argument("--umax", default=0.9, help="Max. uncertainty level", type=float)
parser.add_argument("--max_ticks", default=50, help="Max. number of simulation ticks", type=int)
parser.add_argument("--run", default=1, help="Simulation seed", type=int)
parser.add_argument("--logfile", default="./output.log", help="Log file name", type=str)
parser.add_argument("--outfile", default="./output.dat", help="Results output file name", type=str)
args = parser.parse_args()

# Define rng seed
np.random.seed(seed=args.run)

# Max simulation ticks
max_ticks = args.max_ticks

# population size
population = args.population

# social threshold
social_thres = args.social_thres

# Nmin
Nmin = args.nmin
# Umax
Umax = args.umax

# open log file
logfile = open(args.logfile, 'w')

# environment index
env = np.array([0.0, 1.0, 0.44])

# modal cost [car, bicicle, bus]
rk = np.array([1.0, 0.13, 0.26])

# generate random betas (personal vs. social)
beta = np.random.rand(population, 1)

# convert population params from command line to float array
means = np.array(args.popparams.split("_"))
means = means.astype(float) # convert to float
means = means / means.sum() # ensure normalized values

# personal preferences (p[i]) of user i [car, bicicle, bus]
# using Dirichlet distribution
means = means * 1 # dispersion factor (at least 10 to create a beautiful beta distr.)
p = np.random.dirichlet(means, size=population)
# personal best modal (pbest[i]) of user i
pbest = np.max(p, axis=1)
# mean prefs for each modal
pmean = np.mean(p, axis=0)
print('pop_prefs= ', pmean)

# policy section
if (args.policy):
    # read nmin and umax from file
    with open("./output/best-nmin-umax-params" + args.popparams, "r") as f:
        nmin, umax = f.readline().strip().split()
        nmin = float(nmin)
        umax = float(umax)
        print("nmin=", nmin, " umax=", umax)
    # market policy
    if (args.poltype == "market"):
        print("rk1=", rk)
        rk = rk + (1 - env)*args.polintensity
        print("rk2=", rk)
    # preferences policy
    if (args.poltype == "pref"):
        for i in range(population):
            p[i][0] = p[i][0] - args.polintensity
            p[i][1] = p[i][1] + args.polintensity
            p[i][2] = p[i][2] + args.polintensity
            p[i] = np.clip(p[i], 0.0, 1.0) # round <0 >1 values
            p[i] = p[i]/np.sum(p[i]) # normalize
        
# neighbors init
neigh = {}
for i in range(population):
  neigh[i] = np.zeros(population, dtype=int)

# generate social network (fig 3)
lneigh = {} # list of neighbors of user i
for i in range(population):
  lneigh[i] = []
  for n in range(population):
    if i != n and np.linalg.norm(p[i] - p[n]) < social_thres:
      neigh[i][n] = 1
      lneigh[i].append(n)

# excluded agents (fig 3)
for i in range(population):
  if np.sum(neigh[i]) == 0:
    shortest = 999
    nshort = None
    for n in range(population):
      dist = np.linalg.norm(p[i] - p[n])
      if dist < shortest and i != n:
        nshort = n
        shortest = dist
    neigh[i][nshort] = 1
    neigh[nshort][i] = 1
    lneigh[i].append(nshort)
    lneigh[nshort].append(i)

#pp.pp(lneigh)
#pp.pp(neigh)

# plot neighbor distribution
nneigh = []
for i in range(population):
  nneigh.append(int(np.sum(neigh[i])))

#plt.hist(nneigh)
#plt.show()

# last transportation mode
last_tm = {}
last_N = {}

# first step (chose TM based on personal need only)
for i in range(population):
  last_tm[i] = int(np.argmax(p[i]))
  last_N[i] = 0.0

# ticks
for tick in range(max_ticks):

  total_tm = np.zeros(3)

  for i in range(population):

    logfile.write(f'now {tick} id {i} {last_tm[i]} {last_N[i]}\n')

    # count tm
    total_tm[last_tm[i]] += 1

    Np = np.zeros(3)
    Ns = np.zeros(3)

    # update personal need satisfaction
    Np = 1 - (pbest[i] - p[i])

    # update social need satisfaction
    for n in lneigh[i]:
        Ns[last_tm[n]] += 1
    Ns = Ns/len(lneigh[i])

    # update satisfaction (N)
    N = (beta[i]*Ns + (1.0-beta[i])*Np)/rk

    # update uncertanty (U)
    U = math.sqrt(abs(N[last_tm[i]] - last_N[i]))

    # TM used by most neigh
    neigh_tm = int(np.argmax(Ns))

    # deliberative process
    if (N[last_tm[i]] >= Nmin) and (U > Umax): # imitation
      # most selected TM from neigh.
      last_tm[i] = neigh_tm

    elif (N[last_tm[i]] < Nmin) and (U <= Umax): # rational deliberation
      # choose TM that maximizes N
      last_tm[i] = int(np.argmax(N))

    elif (N[last_tm[i]] >= Nmin) and (U <= Umax): # repetition
      # choose same TM
      last_tm[i] = last_tm[i]

    elif (N[last_tm[i]] < Nmin) and (U > Umax): # social comparison
      # choose TM with max N between my last TM and most used by neighbors
      if N[last_tm[i]] < N[neigh_tm]:
        last_tm[i] = neigh_tm
      else:
        last_tm[i] = last_tm[i]

    # update and last_N
    last_N[i] = N[last_tm[i]]

final_dist = total_tm/population

print('final_result= ', total_tm/population)

# open out file
outfile = open(args.outfile, 'w')

if (args.policy):
    outfile.write(' '.join(map(str, final_dist)) + '\n')
else: # training
    mse = np.mean((pmean - total_tm/population) ** 2)
    print('mse=', np.mean((pmean - total_tm/population) ** 2))
    outfile.write(f'{mse}' + '\n')

# close files
logfile.close()
outfile.close()
