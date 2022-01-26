# -*- coding: utf-8 -*-
"""
Created on Sun Jan  2 19:36:26 2022

@author: Qilaz
"""

#%% 
# print_sums(n, parts, file?)

# Recursive function to print all combinations of positive integers
# in increasing order that sum to a given number
def print_sums(parts, i, n, sum_left):
 
    # to maintain the increasing order, start the loop from the
    # previous number stored in 'parts'
    prev_num = parts[i - 1] if (i > 0) else 1
    for index in range(prev_num, n + 1):
 
        # set the next element in the list to 'index'
        parts[i] = index
 
        # recur with the sum left and the next location in the list
        if sum_left > index:
            print_sums(parts, i + 1, n, sum_left - index)
 
        # if the sum is found
        if sum_left == index:
            print(f'{n} as sum of --> ', end='')
            print(*parts[:i+1], sep=' + ')

# -----------------
#   Display all decompositions
def findCombinations(n, parts=NaN):
 
    # create a temporary list for storing the combinations
    if math.isnan(parts):
        parts = [0] * n
 
    # recur for all combinations
    starting_index = 0
    print_sums(parts, starting_index, n, n)
 

# -----------------
# 
# n      - Positive integer to decompose
# i      - index of decomposition
# parts  - Positive decomposition parts
# writer - opened file to write into
# sum_left - sum left after each recursive state.
def print_sums_helper(n, parts, i, writer, sum_left):
 
    prev_num = parts[i - 1] if (i > 0) else 1
    for index in range(prev_num, n + 1):
 
        # set the next element in the list to 'index'
        parts[i] = index
 
        # recur with the sum left and the next location in the list
        if sum_left > index:
            print_sums_helper(n, parts, i + 1, writer, sum_left - index)
 
        # if the sum is found
        if sum_left == index:
            print(f'{n} as sum of --> ', end='', file=writer )
            print(*parts[:i+1], sep=' + ', file=writer)
 
    
# -----------------
# 
# n      - Positive integer to decompose
# parts  - Positive decomposition parts
# writer - opened file to write into
def print_sums_(n, parts, writer):
    if not isinstance(n, int):
        print('Error with N')
        return
    partsSet = set()
    for part in parts:
        if isinstance(part, int) and part > 0:
            partsSet.add(part)
        else:
            print('Error in parts')
            return
    if len(partsSet) < len(parts):
        print('Error, duplicates in parts')
        return
    
    # Begin decomposition
    print_sums_helper(n, parts, 0, writer, sum_left=n)
    #print('Success', file = writer)
    #print('success')
    #check(n, parts)
 
def check(n, parts):
    print('N: ' + str(n))
    print('SubList: ')
    print(parts)
 
#%%
if __name__ == '__main__':
 
    n = 6
    findCombinations(n)

def main():
    print('----------------------------------')
    
    file = open("input_ex2_1.txt", "r")
    lines = file.read().split('\n')
    file.close()
    
    file_out = open('output_test.txt', 'w')
    
    n = 0
    parts = []
    for line in lines:
        tempList = line.split(' ')
        n = int(tempList[0])
        del tempList[0]
     
        for part in tempList:
            if part.isnumeric():
                parts.append(int(part))
        print_sums_(n, parts, file_out)
        # findCombination(n, parts)
        n = 0
        parts = []
    
    file_out.close()
    
main()

