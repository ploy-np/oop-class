# Version A after the change request "use the 8-level scale A, B+, B, C+, C, D+, D, F".
# The if/elif chain was updated... but the copy of the A cutoff further down was forgotten.
f = open("scores.csv")
lines = f.readlines()
data = []
for l in lines[1:]:
    x = l.strip().split(",")
    data.append([x[0], float(x[1])*0.3 + float(x[2])*0.3 + float(x[3])*0.4])
total = 0
for d in data:
    total = total + d[1]
    if d[1] >= 85:
        print(d[0], d[1], "A")
    elif d[1] >= 80:
        print(d[0], d[1], "B+")
    elif d[1] >= 75:
        print(d[0], d[1], "B")
    elif d[1] >= 70:
        print(d[0], d[1], "C+")
    elif d[1] >= 65:
        print(d[0], d[1], "C")
    elif d[1] >= 60:
        print(d[0], d[1], "D+")
    elif d[1] >= 55:
        print(d[0], d[1], "D")
    else:
        print(d[0], d[1], "F")
print("average", total/len(data))
count = 0
for d in data:
    if d[1] >= 80:          # <- forgotten: still the old cutoff for A
        count = count + 1
print("number of A", count)
