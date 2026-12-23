def merge(left, right):
    result = []
    i = j = 0

    while i < len(left) or j < len(right):
        # Lấy từ left nếu: right đã hết, HOẶC cả hai còn và left[i] <= right[j]
        if j >= len(right) or (i < len(left) and left[i] <= right[j]):
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1

    return result

a= [3, 1, 8, 19, 7]
result = merge(a)
print(result)