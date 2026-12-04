"""Statistical primitives shared by inference and its recovery audit."""
import math


def logloss(y,p):
    p = min(1-1e-9,max(1e-9,p))
    return -y*math.log(p)-(1-y)*math.log(1-p)

def quantile(values,p):
    if not values:
        return None
    v = sorted(values)
    idx = (len(v)-1)*p
    low = int(idx)
    return v[low]+(v[min(low+1,len(v)-1)]-v[low])*(idx-low)

def holm_adjust(pvalues):
    result={};previous=0.;m=len(pvalues)
    for rank,(key,p) in enumerate(sorted(pvalues.items(),key=lambda kv:kv[1])):
        previous=max(previous,min(1.,(m-rank)*p));result[key]=previous
    return result

def binomial_tail(n,k,p=.5):
    return sum(math.comb(n,j)*p**j*(1-p)**(n-j) for j in range(k,n+1))

def wilson(successes, total, z=1.959963984540054):
    if not total:
        return None
    p = successes / total
    denominator = 1 + z * z / total
    center = (p + z * z / (2 * total)) / denominator
    radius = z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total)) / denominator
    return [max(0, center - radius), min(1, center + radius)]

