# STEP 1 - Check the interpreter version.
import sys
print("Python version:", sys.version.split()[0])

# STEP 2 - Check packages needed for the ML training labs.
import pandas
import sklearn
print("pandas:", pandas.__version__)
print("scikit-learn:", sklearn.__version__)
