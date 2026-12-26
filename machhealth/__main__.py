from .sim import make_run
from .detect import analyse, explain
print("healthy machine :", explain(analyse(make_run(600, None, 1))))
print("faulty machine  :", explain(analyse(make_run(600, 350, 2))), "(fault started at hour 350)")
