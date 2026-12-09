# by marcus eagle
# this section of the code was written with no assistance from AI

# functions

def mergeSort(submissions, recordStep=None, start=0):
    if len(submissions) <= 1: # one or zero submissions are already sorted,
        return submissions[:] # so return a copy of the list

    middle = len(submissions) // 2 # divide the length of the list by two and round down

    if recordStep is not None:
        recordStep(start, submissions, f"Split this group into {middle} and {len(submissions) - middle} submissions.", ())

    left = mergeSort(submissions[:middle], recordStep, start) # sort the left half
    right = mergeSort(submissions[middle:], recordStep, start + middle) # sort the right half

    return merge(left, right, recordStep, start) # combine the two sorted halves

def merge(left, right, recordStep=None, start=0):
    mergedList = [] # sorted list of submissions
    leftIndex = 0 # integer pointing to the next unused submission in the index's half
    rightIndex = 0

    while leftIndex < len(left) and rightIndex < len(right): # as long as both halves have a submission left
        leftSub = left[leftIndex] # get the next unused submission from the left
        rightSub = right[rightIndex] # get the next unused submission from the right

        if recordStep is not None:
            recordStep(start, mergedList + left[leftIndex:] + right[rightIndex:],
                       "Compare the next submission from each half.", (leftSub, rightSub))

        if leftSub["submittedAt"] <= rightSub["submittedAt"]: # take the left item if it is earlier or tied
            mergedList.append(leftSub) # append the left submission to the merged list
            leftIndex += 1 # move to the next left item

        else: # if the right item is earlier
            mergedList.append(rightSub) # append the right submission to the merged list
            rightIndex += 1 # move to the next right item

        if recordStep is not None:
            message = "The times match. Place the left submission next."
            if leftSub["submittedAt"] != rightSub["submittedAt"]:
                message = "Place the earlier submission next."
            recordStep(start, mergedList + left[leftIndex:] + right[rightIndex:],
                       message, (mergedList[-1],))

    remaining = left[leftIndex:] + right[rightIndex:]
    mergedList.extend(remaining) # the unconsumed half is already in order
    if recordStep is not None and remaining:
        recordStep(start, mergedList, "One half is empty. Add the remaining submissions in order.", remaining)

    return mergedList # return the final sorted list