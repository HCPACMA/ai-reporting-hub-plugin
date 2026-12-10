from smart import walk2
import re
def transform(d, A):
    d = walk2(d, A, keep=('fl', 'years'))
    return d
