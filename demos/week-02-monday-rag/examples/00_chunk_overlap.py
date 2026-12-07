text = "ABCDEFGHIJKL"
chunk_size = 5
chunk_overlap = 2

for start in range(0, len(text), chunk_size - chunk_overlap):
    print(text[start : start + chunk_size])
