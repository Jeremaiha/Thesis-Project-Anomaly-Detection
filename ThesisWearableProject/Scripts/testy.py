#%%
import math

def decompose(n):
    print('decomposed..')
    result = []

    # MUST
    limit_N = math.sqrt(n) if n > 100 else n/2
    # limit_N = math.sqrt(n)
    limit_N += 1
    limit_N = int(limit_N)
    # limit_N = sqrt(n) + 1
    for i in range(2, limit_N):
        while n%i == 0:
            n = n // i
            result.append(i)
    return result

print(decompose(10))
# %%
def print_decompose(n):
    dictOfPrimes = {}

    primes_N = decompose(n) # [2, 5, ...]

    primesLen = len(primes_N) # every prime, is only once.


    for index in range(primesLen): # primes to dict.
        countPrime = 0
        currentPrime = primes_N[index]
        key = str(currentPrime)
       
        N = n # N changes till 1.
        while (N % currentPrime) == 0:
            N //= currentPrime
            countPrime += 1

        dictOfPrimes.update({key:countPrime}) #dictOfPrimes[key] = countPrime

    return dictOfPrimes

print(print_decompose(765325))
# %%

def printDictinary(dictionary):
    result = ''
    for key in dictionary:
        current = key + '^' + str(dictionary[key]) + '*'
        result += current

    return result[:-1]

primesDict = print_decompose(765325)
print(*printDictinary(primesDict))

# %%
def main():
    n = -1
    while True:
        input_N = input('Please enter an integer greather than 1: ')

        if input_N.isnumeric():
            n = int(input_N)

        if n == 1:
            print('illegal input, please try again. ')
        else:
            try:
                if input_N == 'quit':
                    print('program ends, have a good day')
                    break
                else:
                    print_decompose(n)
            except:
                print('illegal input, please try again.')

main()
# %%
