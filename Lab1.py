import matplotlib.pyplot as plt
import time
import math

class parameter:
    def __new__(cls, a = 0, b = 2, c = 0):
        if not(all(type(value) is int for value in (a, b, c))
            and b >= 2
            and a < b and a >= 0
            and c < b and c >= 0):
            return None
        return super().__new__(cls)
    
    def __init__(self, a = 0, b = 2, c = 0):    
        self.a = a
        self.b = b
        self.c = c

def count_naive(a, b, c):
    cnt = 0
    cnt_mod = 0
    for y in range(b):
        now = 1

        for i in range(y):
            now = (now * a) % b

        if now == c:
            cnt += 1
        cnt_mod += 1
    return (cnt)
    # return (cnt, cnt_mod)

def count_fastpow(a, b, c):
    cnt = 0
    for y in range(b):
        if pow(a, y, b) == c:
            cnt += 1

    return cnt

def count_iter(a, b, c):    
    cnt = 0
    now = 1
    for y in range(b):
        if now == c:
            cnt += 1
        now = (now * a) % b
    return cnt


def S(a, b, c, a1, b1, c1):
    izm_a = abs(a1) / max(abs(a), 1)
    izm_b = abs(b1) / max(abs(b), 1)
    izm_c = abs(c1) / max(abs(c), 1)
    izm = max(izm_a, izm_b, izm_c)

    if izm == 0:
        return None

    N_delta = count_iter(a + a1, b + b1, c + c1)
    n = count_iter(a, b, c)

    return (abs(N_delta - n) / max(n, 1)) / izm

def Klab(a, b, c):
    v1_plus = S(a, b, c, (a + 1) % b - a, 0, 0)
    v1_minus = S(a, b, c, (a - 1) % b - a, 0, 0)

    v2_plus = S(a, b, c, 0, 0, (c + 1) % b - c)
    v2_minus = S(a, b, c, 0, 0, (c - 1) % b - c)
    
    b_plus = b + 1
    v3_plus = S(
        a, b, c,
        a % b_plus - a,
        b_plus - b,
        c % b_plus - c
    )

    values = [v1_plus, v1_minus, v2_plus, v2_minus, v3_plus]

    if b - 1 >= 2:
        b_minus = b - 1
        v3_minus = S(
            a, b, c,
            a % b_minus - a,
            b_minus - b,
            c % b_minus - c
        )
        values.append(v3_minus)

    values = [value for value in values if value is not None]

    return max(values)

k = 500
def Y(b):
    y = sorted(set([(i * (b - 1)) // (k - 1) for i in range(k)]))
    return y

def count_sp_naive(a, b, c):
    do = Y(b)

    cnt = 0

    for y in do:
        now = 1

        for i in range(y):
            now = (now * a) % b

        if now == c:
            cnt += 1

    return cnt

def count_sp_fastpow(a, b, c):
    do = Y(b)
    cnt = 0
    for y in do:
        if pow(a, y, b) == c:
            cnt += 1

    return cnt

def count_sp_iter(a, b, c):
    do = set(Y(b))  

    cnt = 0
    now = 1
    for y in range(b):
        if y in do and now == c:
            cnt += 1
        now = (now * a) % b
    return cnt

def count_naive_operations(a, b, c):
    cnt = 0
    cnt_mod = 0
    for y in range(b):
        now = 1

        for i in range(y):
            now = (now * a) % b
            cnt_mod += 1

        if now == c:
            cnt += 1
    return (cnt, cnt_mod)

def count_fastpow_operations(a, b, c):
    cnt = 0
    cnt_mod = 0

    for y in range(b):
        now = 1
        base = a
        power = y

        while power > 0:
            if power % 2 == 1:
                now = (now * base) % b
                cnt_mod += 1

            power //= 2

            if power > 0:
                base = (base * base) % b
                cnt_mod += 1

        if now == c:
            cnt += 1

    return cnt, cnt_mod

def count_iter_operations(a, b, c):    
    cnt = 0
    cnt_mod = 0
    now = 1
    for y in range(b):
        if now == c:
            cnt += 1
        now = (now * a) % b
        cnt_mod += 1
    return (cnt, cnt_mod)

def count_sp_naive_operations(a, b, c):
    do = Y(b)
    cnt = 0
    cnt_mod = 0

    for y in do:
        now = 1

        for i in range(y):
            now = (now * a) % b
            cnt_mod += 1

        if now == c:
            cnt += 1

    return cnt, cnt_mod

def count_sp_fastpow_operations(a, b, c):
    do = Y(b)
    cnt = 0
    cnt_mod = 0

    for y in do:
        now = 1
        base = a
        power = y

        while power > 0:
            if power % 2 == 1:
                now = (now * base) % b
                cnt_mod += 1

            power //= 2

            if power > 0:
                base = (base * base) % b
                cnt_mod += 1

        if now == c:
            cnt += 1

    return cnt, cnt_mod

def count_sp_iter_operations(a, b, c):
    do = set(Y(b))
    cnt = 0
    cnt_mod = 0
    now = 1

    for y in range(b):
        if y in do and now == c:
            cnt += 1

        now = (now * a) % b
        cnt_mod += 1

    return cnt, cnt_mod

def S_sp(a, b, c, a1, b1, c1):
    izm_a = abs(a1) / max(abs(a), 1)
    izm_b = abs(b1) / max(abs(b), 1)
    izm_c = abs(c1) / max(abs(c), 1)
    izm = max(izm_a, izm_b, izm_c)

    if izm == 0:
        return None

    n = count_sp_fastpow(a, b, c)

    n_delta = count_sp_fastpow(
        a + a1,
        b + b1,
        c + c1
    )

    return (abs(n_delta - n) / max(n, 1)) / izm

def Klab_sp(a, b, c):
    v1_plus = S_sp(a, b, c, (a + 1) % b - a, 0, 0)
    v1_minus = S_sp(a, b, c, (a - 1) % b - a, 0, 0)

    v2_plus = S_sp(a, b, c, 0, 0, (c + 1) % b - c)
    v2_minus = S_sp(a, b, c, 0, 0, (c - 1) % b - c)

    b_plus = b + 1
    v3_plus = S_sp(
        a, b, c,
        a % b_plus - a,
        b_plus - b,
        c % b_plus - c
    )

    values = [v1_plus, v1_minus, v2_plus, v2_minus, v3_plus]

    if b - 1 >= 2:
        b_minus = b - 1
        v3_minus = S_sp(
            a, b, c,
            a % b_minus - a,
            b_minus - b,
            c % b_minus - c
        )
        values.append(v3_minus)

    values = [value for value in values if value is not None]

    return max(values)
#____________________________________________________________________________________________________________________________________________________#
#____________________________________________________________________________________________________________________________________________________

a, c = 2, 1
k = 500
b_values = [100, 500, 1000, 3000, 10000]
print("Задание 5. Анализ сложности")
print('АСИМПТОТИКА')
print("Реализация   | Полный диапазон | Разреженный Y(b), |Y| = k")
print("-" * 70)
print("count_naive  | O(b^2)          | O(k * b)")
print("count_fastpow| O(b * log b)    | O(k * log b)")
print("count_iter   | O(b)            | O(b), сканирование всего диапазона")
print("КОЛИЧЕСТВО МОДУЛЬНЫХ УМНОЖЕНИЙ")

print('ЧИСЛО МОДУЛЬНЫХ УМНОЖЕНИЙ')
print(f"a = {a}, c = {c}, k = {k}\n")
print(
    f"{'b':>7} | "
    f"{'Полный диапазон':^41} | "
    f"{'Разреженный набор':^41}"
)

print(
    f"{'':>7} | "
    f"{'naive':>13} | {'fastpow':>12} | {'iter':>10} | "
    f"{'naive':>13} | {'fastpow':>12} | {'iter':>10}"
)

print("-" * 95)

for b in b_values:
    n1, op1 = count_naive_operations(a, b, c)
    n2, op2 = count_fastpow_operations(a, b, c)
    n3, op3 = count_iter_operations(a, b, c)

    n4, op4 = count_sp_naive_operations(a, b, c)
    n5, op5 = count_sp_fastpow_operations(a, b, c)
    n6, op6 = count_sp_iter_operations(a, b, c)

    print(
        f"{b:>7} | "
        f"{op1:>13} | {op2:>12} | {op3:>10} | "
        f"{op4:>13} | {op5:>12} | {op6:>10}"
    )
print('Выводы')
print('1. На полном диапазоне итеративная реализация асимптотически лучше', '\n2. На разреженном диапазоне итеративная реализация «по всему диапазону» проигрывает при b ≫ klogb, даже несмотря на то что она выигрывала на полном.')
print('\n\n')

print("Задание 6.1. Проверочная таблица")
print(("Таблица соответствия функций подсчета").upper())
print("a | b  | c | count_naive | count_fastpow | count_iter")
print(f"2 | 7  | 3 |      {count_naive(2, 7, 3)}      |       {count_fastpow(2, 7, 3)}       |      {count_iter(2, 7, 3)}      ")
print(f"2 | 7  | 4 |      {count_naive(2, 7, 4)}      |       {count_fastpow(2, 7, 4)}       |      {count_iter(2, 7, 4)}      ")
print(f"3 | 11 | 1 |      {count_naive(3, 11, 1)}      |       {count_fastpow(3, 11, 1)}       |      {count_iter(3, 11, 1)}      ")
print(f"0 | 7  | 0 |      {count_naive(0, 7, 0)}      |       {count_fastpow(0, 7, 0)}       |      {count_iter(0, 7, 0)}      ")
print(f"0 | 7  | 1 |      {count_naive(0, 7, 1)}      |       {count_fastpow(0, 7, 1)}       |      {count_iter(0, 7, 1)}      ")


print('____________________________________________________\n')


print("Задание 6.2. Замеры времени")
count_naive_time = []
count_fastpow_time = []
count_iter_time = []
b_values = (100, 300, 1000, 3000, 10**4)
a, c = 2, 1

for b in b_values:
    start = time.perf_counter()
    operation = count_naive(a, b, c)
    end = time.perf_counter()
    count_naive_time.append(end-start)
    
    start = time.perf_counter()
    operation = count_fastpow(a, b, c)
    end = time.perf_counter()
    count_fastpow_time.append(end-start)

    start = time.perf_counter()
    operation = count_iter(a, b, c)
    end = time.perf_counter()
    count_iter_time.append(end-start)
    
plt.figure(figsize = (10, 5))

print("\nВремя работы алгоритмов, с")
print("b | count_naive | count_fastpow | count_iter")

for b, t_naive, t_fast, t_iter in zip(
    b_values,
    count_naive_time,
    count_fastpow_time,
    count_iter_time
):
    print(
        f"{b} | {t_naive:.8f} | "
        f"{t_fast:.8f} | {t_iter:.8f}"
    )

def estimate_slope(b_values, time_values):
    x = [math.log(b) for b in b_values]
    y = [math.log(t) for t in time_values]

    mean_x = sum(x) / len(x)
    mean_y = sum(y) / len(y)

    numerator = sum(
        (xi - mean_x) * (yi - mean_y)
        for xi, yi in zip(x, y)
    )
    denominator = sum((xi - mean_x) ** 2 for xi in x)

    return numerator / denominator


print("\nНаклоны графиков в логарифмических осях:")

for name, times in [
    ("count_naive", count_naive_time),
    ("count_fastpow", count_fastpow_time),
    ("count_iter", count_iter_time),
]:
    slope = estimate_slope(b_values, times)
    print(f"{name}: {slope:.2f}")
    
plt.plot(b_values, count_naive_time, marker='o', label="naive_counter")
plt.plot(b_values, count_fastpow_time, marker = 'o', label = 'count_fastpow')
plt.plot(b_values, count_iter_time, marker = 'o', label='count_iter')

plt.xscale('log')
plt.yscale('log')

plt.xlabel('значения b')
plt.ylabel('Время выполнения, с')
plt.title('Сравнение ыремени работы алгоритмов')

plt.legend()
plt.tight_layout()
plt.savefig('compare_time.png', dpi = 300)
plt.show()

print(f"При b = 10**4 count_naive медленнее count_iter в {int(count_naive_time[4]//count_iter_time[4])} раз\n")

print('____________________________________________________\n')

print("Задание 7.2.1. Возмущение параметра c")
print("a | b | c | N(a, b, c) | N(a, b, (c+1)%b)")
for b in [7, 11, 13, 17]:
    for a in [2, 3, 5]:
        for c in range(b):
            
            c_first = count_iter(a, b, c)
            c_new = (c + 1) % b 
            c_second = count_iter(a, b, c_new)

            print(f"{a} | {b} | {c} | {c_first}| {c_second}")


print("Задание 7.2.2. Возмущения параметров a и b")
print(f"\n{'a':<3}|{'b':>3}|{'c':>3}| N(a, b, c) | N(a+1, b, c) | N(a-1, b, c)")
for b in [7, 11, 13, 17]:
    for a in [2, 3, 5]:
        for c in range(b):
            
            c_first = count_iter(a, b, c) 
            c_plus = count_iter(a+1, b, c)
            c_minus = count_iter(a-1, b, c)

            print(f"{a:<3}|{b:>3}|{c:>3}|{c_first:>12}|{c_plus:>14}|{c_minus:>13}")

print("\na | b | c | N исходное | N при b+1 | N при b-1)")
for b in [7, 11, 13, 17]:
    for a in [2, 3, 5]:
        for c in range(b):

            b_minus = b - 1
            b_plus = b + 1

            c_first = count_iter(a, b, c)
            c_minus = count_iter(a % b_minus, b_minus, c % b_minus)
            c_plus = count_iter(a % b_plus, b_plus, c % b_plus)
            print(f"{a} | {b} | {c} | {c_first} | {c_plus} | {c_minus}")

print('____________________________________________________\n')

a1, b1, c1 = 1, 5, 3
a2, b2, c2 = 2, 7, 3
a3, b3, c3 = 5, 10, 1
a4, b4, c4 = 1, 4, 2
a5, b5, c5 = 3, 7, 2
a6, b6, c6 = 2, 7, 5
a7, b7, c7 = 1, 8, 4
a8, b8, c8 = 3, 9, 5
a9, b9, c9 = 1, 6, 3
a0, b0, c0 = 2, 7, 1

print('Задание 7.2.3')
print("p:", a1, b1, c1, "|", count_iter(a1, b1, c1), "|", Klab(a1, b1, c1))
print("p:", a2, b2, c2, "|", count_iter(a2, b2, c2), "|", Klab(a2, b2, c2))
print("p:", a3, b3, c3, "|", count_iter(a3, b3, c3), "|", Klab(a3, b3, c3))
print("p:", a4, b4, c4, "|", count_iter(a4, b4, c4), "|", Klab(a4, b4, c4))
print("p:", a5, b5, c5, "|", count_iter(a5, b5, c5), "|", Klab(a5, b5, c5))
print("p:", a6, b6, c6, "|", count_iter(a6, b6, c6), "|", Klab(a6, b6, c6))
print("p:", a7, b7, c7, "|", count_iter(a7, b7, c7), "|", Klab(a7, b7, c7))
print("p:", a8, b8, c8, "|", count_iter(a8, b8, c8), "|", Klab(a8, b8, c8))
print("p:", a9, b9, c9, "|", count_iter(a9, b9, c9), "|", Klab(a9, b9, c9))
print("p:", a0, b0, c0, "|", count_iter(a0, b0, c0), "|", Klab(a0, b0, c0))
print(f"Наибольная оценка у точки (5, 10, 1), Klab = {Klab(a3, b3, c3)} ")
print('____________________________________________________\n')

print('Задание 7.2.4')

print("p: 2, 7, 0 |", "p': 2, 7, 1 |", f"N(p):{count_iter(2, 7, 0)} |", f"N(p'):{count_iter(2, 7, 1)} |", f"S(p,p'- p): {S(2, 7, 0, 0, 0, 1)}")
print("p: 2, 7, 3 |", "p': 2, 7, 4 |", f"N(p):{count_iter(2, 7, 3)} |", f"N(p'):{count_iter(2, 7, 4)} |", f"S(p,p'- p): {S(2, 7, 3, 0, 0, 1)}")
print("p: 2, 7, 5 |", "p': 2, 7, 4 |", f"N(p):{count_iter(2, 7, 5)} |", f"N(p'):{count_iter(2, 7, 4)} |", f"S(p,p'- p): {S(2, 7, 5, 0, 0, -1)}")
print('____________________________________________________\n')

points = [
    (2, 7, 4),
    (2, 7, 3),
    (3, 11, 1),
    (0, 7, 0),
    (0, 7, 1),
]

print("a | b | c | naive | fastpow | iter | совпадают")

for a, b, c in points:
    n1 = count_naive(a, b, c)
    n2 = count_fastpow(a, b, c)
    n3 = count_iter(a, b, c)

    print(f"{a} | {b} | {c} | {n1} | {n2} | {n3} | {n1 == n2 == n3}")

print('Задание 7.2.5')

cnt0 = 0
cnt2 = 0
klab = -1
a0, b0, c0 = -1, -1, -1

cnt_values = []
b_values = []
change_values = [] 

hardPoint = None
for b in range(2, 51):
    change_cnt = 0
    for a in range(b):
        for c in range(b): 
            cnt = count_iter(a, b, c)
            cnt_values.append(cnt)
            if cnt == 0:
                cnt0 += 1
            elif cnt > 1:
                cnt2 += 1
            newKlab = Klab(a, b, c)
            if klab < newKlab:
                klab = newKlab
                a0, b0, c0 = a, b, c
            if newKlab == 0 and b>2 and hardPoint is None:
                hardPoint = [a, b, c, f'klab:{newKlab}']
            if newKlab > 0:
                change_cnt += 1
    b_values.append(b)
    change_values.append(change_cnt / (b * b))

print(f"количество точек с N = 0: {cnt0}")
print(f"количество точек с N ≥ 2: {cnt2}") 
print(f"точку с максимальной оценкой Klab: {a0}, {b0}, {c0}, Klab = {klab}") 
print(f'пример точки, где N устойчиво при всех шести возмущениях: {hardPoint}')
print('____________________________________________________\n') 

print('Гистограмма распределения N')
bins = [i - 0.5 for i in range(max(cnt_values) + 2)]

plt.figure(figsize=(10, 5))

plt.hist(
    cnt_values,
    bins=bins,
    edgecolor="black",
    label="Все точки при 2 ≤ b ≤ 50"
)

plt.xlabel("Число решений N")
plt.ylabel("Количество точек (a, b, c), шт.")
plt.title("Распределение числа решений N")
plt.legend()
plt.grid(axis="y", alpha=0.3)

plt.tight_layout()
plt.savefig("hist_N.png", dpi=300)
plt.show()

plt.figure(figsize=(10, 5))

plt.plot(b_values, change_values, marker="o", markersize=3)

plt.xlabel("Модуль b")
plt.ylabel("Доля точек с изменением N")
plt.title("Доля точек, где хотя бы одно возмущение меняет N")
plt.ylim(0, 1)
plt.grid(alpha=0.3)

plt.tight_layout()
plt.savefig("change_fraction.png", dpi=300)
plt.show()
print(count_naive(7, 500, 1))


print("\nЗадание 8.3.1. Проверка разреженных реализаций")

k = 500
b_values = [7, 100, 500, 1000, 10000, 100000]

print(
    f"{'a':>7} | {'b':>7} | {'c':>7} | "
    f"{'naive':>7} | {'fastpow':>7} | {'iter':>7} | Совпадают"
)
print("-" * 79)
for b in b_values:
    pairs = [
        (2, 1),
        (3, 0),
        (0, 0),
        (0, 1),
        (1, 1),
    ]

    for a, c in pairs:
        n1 = count_sp_naive(a, b, c)
        n2 = count_sp_fastpow(a, b, c)
        n3 = count_sp_iter(a, b, c)

        equal = n1 == n2 == n3
        print(
            f"{a:>7} | {b:>7} | {c:>7} | "
            f"{n1:>7} | {n2:>7} | {n3:>7} | {equal}"
        )
print("\nВо всех проверенных точках ответы совпадают.")


print("\nЗадание 8.3.2. Время работы разреженных реализаций")

a, c = 2, 1
k = 500

b_values = [10**3, 10**5, 10**7, 10**9, 10**12, 10**15]

limit = 60
base_b = 10**4

functions = [
    count_sp_naive,
    count_sp_fastpow,
    count_sp_iter,
]

# Начальные замеры для экстраполяции
base_times = []

for function in functions:
    start = time.perf_counter()
    function(a, base_b, c)
    elapsed = time.perf_counter() - start

    base_times.append(elapsed)

print(f"a = {a}, c = {c}, k = {k}")
print("Время указано в секундах.")
print("В скобках для пропущенных запусков указана оценка.\n")

print(
    f"{'b':>17} | "
    f"{'count_sp_naive':>30} | "
    f"{'count_sp_fastpow':>30} | "
    f"{'count_sp_iter':>30}"
)
print("-" * 116)

for b in b_values:
    cells = []

    for index, function in enumerate(functions):
        if index == 1:
            estimated_time = (
                base_times[index]
                * math.log2(b)
                / math.log2(base_b)
            )
        else:
            estimated_time = base_times[index] * b / base_b

        if estimated_time > limit:
            cell = f"не выполнять (~{estimated_time:.2e} с)"
        else:
            start = time.perf_counter()
            function(a, b, c)
            elapsed = time.perf_counter() - start

            cell = f"{elapsed:.6f}"

        cells.append(cell)

    print(
        f"{b:>17} | "
        f"{cells[0]:>30} | "
        f"{cells[1]:>30} | "
        f"{cells[2]:>30}"
    )
print('\n\n')


print("Задание 8.3.3")

a, c = 2, 1
k = 500
b_values = [10**6, 10**9, 10**12]

print(f"a = {a}, c = {c}, k = {k}\n")

print(f"{'b':>15} | {'Klab_sp':>18}")
print("-" * 36)

for b in b_values:
    klab = Klab_sp(a, b, c)

    print(f"{b:>15} | {klab:>18.6g}")


