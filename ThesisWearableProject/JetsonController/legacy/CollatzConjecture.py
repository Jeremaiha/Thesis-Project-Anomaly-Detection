#%%
import math
#%%
def isPrime(n):
    if n==2 or n==3: return True
    if n%2==0 or n<2: return False
    for i in range(3, int(n**0.5)+1, 2):   # only odd numbers
        if n%i==0:
            return False

    return True

def coPrime(n): # return the list of numbers that are co-prime to n, such that its dividors are not shared.
    pass

#%%
def collatz(input):
    num = input
    count = 0
    while num != 1:
        count += 1
        # print(num)
        if num % 2 == 0:
            num = int(num / 2)
        else:
            num = int(3 * num + 1)
    else:
        print('Check: ', str(input), ' ; Count: ', str(count))

#%% Main
# num = int(input('Input an integer: '))
# collatz(num)
index = 0
for index in range(100):
    if isPrime(index):
        collatz(index)
    # collatz(math.pow(3, index))

# %%
