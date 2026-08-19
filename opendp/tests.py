import opendp.prelude as dp
import time
dp.enable_features("contrib")

space = dp.atom_domain(
    T=float, nan=False
), dp.absolute_distance(T=float)
laplace_mechanism = space >> dp.m.then_laplace(scale=1.0)
start=time.time()
dp_value = laplace_mechanism(123.0)
end=time.time()
print("Laplace Mechanism Output:", dp_value)
print("Execution Time:", end - start, "seconds")

# python3 tests.py
# Laplace Mechanism Output: 123.20752297843333
# Execution Time: 0.0 seconds
# python3 tests.py
# Laplace Mechanism Output: 124.31245383024904
# Execution Time: 0.0 seconds