import math
import matplotlib.pyplot as plt
import time
import numpy as np

def counter(func):
    count = 0
    cache = {}

    def getCount():
        nonlocal count
        return count

    def reset():
        nonlocal count
        nonlocal cache
        count = 0
        cache = {}

    def wrapper(x):
        nonlocal count

        if x in cache:
            return cache[x]

        result = func(x)
        cache[x] = result
        count += 1

        return result

    wrapper.reset = reset
    wrapper.getCount = getCount

    return wrapper


@counter
def f1(x):
    return x


@counter
def f2(x):
    return -x


@counter
def f3(x, c=0.37):
    return (x - c) ** 2


@counter
def f4(x, c=0.37):
    return abs(x - c)


@counter
def f5(x, c=0.37):
    return (x - c) ** 4


@counter
def f6(x, c=0.37, r=0.4):
    return max(abs(x - c) - r, 0) ** 2

@counter
def f0(x):
    return 1

@counter
def h(x):
    return (x - 2) ** 2

@counter
def g(x):
    return min((x-1.2)**2, (x+0.8)**2+0.15)

def save_step(history, iteration, a, b, c, d, fc, fd, new_a, new_b):
    history.append({
        'iteration': iteration,
        'a': a,
        'b': b,
        'length': b - a,
        'c': c,
        'd': d,
        'fc': fc,
        'fd': fd,
        'new_a': new_a,
        'new_b': new_b,
        'new_length': new_b - new_a,
    })


def grid(func, a, b, eps = None, budget = None):
    if a >= b:
        raise ValueError(
            'Левая граница a должна быть меньше правой границы b'
        )

    if (eps is None) == (budget is None):
        raise ValueError('Нужно задать ровно один параметр: eps или budget')

    if eps is not None and eps <= 0:
        raise ValueError('Точность eps должна быть положительной')
    
    if budget is not None:
        if not isinstance(budget, int) or isinstance(budget, bool):
            raise ValueError('Бюджет должен быть целым числом')
        
        if budget < 3:
            raise ValueError('Нужен бюджет не менее 3 вычислений')
    
    func.reset()
    func(a)
    func(b)

    iterations = 0
    history = []

    m = math.ceil((b - a) / eps) if eps else budget - 2 
    if eps:
        if m > 99_998:
            return {
                'x': None,
                'fun': None,
                'region': [a, b],
                'iterations': 0,
                'counter': func.getCount(),
                'history': [],
                'stop_reason': 'limit_exceeded',
                'theoretical_nodes': m+1
            }  
    step = (b - a) / m

    nodes = []
    values = []

    for i in range(m + 1):
        xi = b if i == m else a + i * step
        nodes.append(xi)
        values.append(func(xi))

    minimum = min(values)
    j = values.index(minimum)

    if j == 0:
        region = [nodes[0], nodes[1]]
    elif j == m:
        region = [nodes[m - 1], nodes[m]]
    else:
        region = [nodes[j - 1], nodes[j + 1]]

    iterations += 1

    if eps and region[1] - region[0] <= 2 * eps:
        stop_reason = 'accuracy'
    elif budget:
        stop_reason = 'budget'
    else:
        stop_reason = 'accuracy_not_reached'

    history.append({
        'iteration': iterations,
        'a': a,
        'b': b,
        'length': b - a,
        'nodes': nodes.copy(),
        'values': values.copy(),
        'best_node_index': j,
        'new_a': region[0],
        'new_b': region[1],
        'new_length': region[1] - region[0],
    })

    x = (region[0] + region[1]) / 2
    fun = func(x)
    
    return {
        'x': x,
        'fun': fun,
        'region': region,
        'iterations': iterations,
        'counter': func.getCount(),
        'history': history,
        'stop_reason': stop_reason,
    }


def dichotomy(func, a, b, delta, eps = None, budget = None):
    if a >= b:
        raise ValueError(
            'Левая граница a должна быть меньше правой границы b'
        )

    if (eps is None) == (budget is None):
        raise ValueError('Нужно задать ровно один параметр: eps или budget')

    if eps is not None:
        if delta <= 0:
            raise ValueError('deltaa должна быть положительной')
        if eps <= 0:
            raise ValueError('eps долден больше нуля')
        if eps <= delta:
            raise ValueError('eps долден больше delta')
          
    
    if budget is not None:
        if not isinstance(budget, int) or isinstance(budget, bool):
            raise ValueError('Бюджет должен быть целым числом')
        
        if budget < 3:
            raise ValueError('Нужен бюджет не менее 3 вычислений')

        if delta <= 0:
            raise ValueError('delta должна быть больше нуля')

        if 2 * delta > b - a:
            raise ValueError('Дельтом слишком большая для такой длины отрезка') 


    func.reset()
    func(a)
    func(b)

    region = [a, b]
    iterations = 0
    history = []
    stop_reason = 'accuracy'
    if eps:
        while region[1] - region[0] > 2 * eps:
            old_a, old_b = region
            middle = old_a / 2 + old_b / 2

            c = middle - delta
            d = middle + delta

            if not old_a < c < d < old_b:
                stop_reason = 'rounding'
                break

            fc = func(c)
            fd = func(d)

            if fc <= fd:
                region = [old_a, d]
            else:
                region = [c, old_b]

            iterations += 1

            save_step(
                history, iterations,
                old_a, old_b, c, d, fc, fd,
                region[0], region[1],
            )
    else:
        stop_reason = 'budget'
        while func.getCount() + 2 + 1 <= budget:
            old_a, old_b = region
            middle = old_a / 2 + old_b / 2

            c = middle - delta
            d = middle + delta

            if not old_a < c < d < old_b:
                stop_reason = 'rounding'
                break

            fc = func(c)
            fd = func(d)

            if fc <= fd:
                region = [old_a, d]
            else:
                region = [c, old_b]

            iterations += 1

            save_step(
                history, iterations,
                old_a, old_b, c, d, fc, fd,
                region[0], region[1],
            )
    x = region[0] / 2 + region[1] / 2
    fun = func(x)

    return {
        'x': x,
        'fun': fun,
        'region': region,
        'iterations': iterations,
        'counter': func.getCount(),
        'history': history,
        'stop_reason': stop_reason,
    }


def golden_section(func, a, b, eps = None, budget = None):
    if a >= b:
        raise ValueError(
            'Левая граница a должна быть меньше правой границы b'
        )

    if (eps is None) == (budget is None):
        raise ValueError('Нужно задать ровно один параметр: eps или budget')

    if eps is not None and eps <= 0:
        raise ValueError('Точность eps должна быть положительной')
    
    if budget is not None:
        if not isinstance(budget, int) or isinstance(budget, bool):
            raise ValueError('Бюджет должен быть целым числом')
        
        if budget < 3:
            raise ValueError('Нужен бюджет не менее 3 вычислений')

    func.reset()
    func(a)
    func(b)

    region = [a, b]
    iterations = 0
    history = []
    stop_reason = 'accuracy'
    q = (5 ** 0.5 - 1) / 2
    if eps:
        if region[1] - region[0] > 2 * eps:
            c = region[1] - q * (region[1] - region[0])
            d = region[0] + q * (region[1] - region[0])

            if not region[0] < c < d < region[1]:
                stop_reason = 'rounding'

            else:
                fc = func(c)
                fd = func(d)

                while region[1] - region[0] > 2 * eps:
                    old_a, old_b = region

                    if fc <= fd:
                        region[1] = d
                        iterations += 1

                        save_step(
                            history, iterations,
                            old_a, old_b, c, d, fc, fd,
                            region[0], region[1],
                        )

                        if region[1] - region[0] <= 2 * eps:
                            break

                        d, fd = c, fc
                        c = region[1] - q * (region[1] - region[0])

                        if not region[0] < c < d < region[1]:
                            stop_reason = 'rounding'
                            break

                        fc = func(c)

                    else:
                        region[0] = c
                        iterations += 1

                        save_step(
                            history, iterations,
                            old_a, old_b, c, d, fc, fd,
                            region[0], region[1],
                        )

                        if region[1] - region[0] <= 2 * eps:
                            break

                        c, fc = d, fd
                        d = region[0] + q * (region[1] - region[0])

                        if not region[0] < c < d < region[1]:
                            stop_reason = 'rounding'
                            break

                        fd = func(d)
    else:
        stop_reason = 'budget'
        if budget > 4:
            c = region[1] - q * (region[1] - region[0])
            d = region[0] + q * (region[1] - region[0])

            if not region[0] < c < d < region[1]:
                stop_reason = 'rounding'

            else:
                fc = func(c)
                fd = func(d)
                while True:
                    old_a, old_b = region

                    if fc <= fd:
                        region[1] = d
                        iterations += 1

                        save_step(
                            history, iterations,
                            old_a, old_b, c, d, fc, fd,
                            region[0], region[1],
                        )
                        if func.getCount() + 2 > budget:
                            break
                        d, fd = c, fc
                        c = region[1] - q * (region[1] - region[0])

                        if not region[0] < c < d < region[1]:
                            stop_reason = 'rounding'
                            break

                        fc = func(c)

                    else:
                        region[0] = c
                        iterations += 1

                        save_step(
                            history, iterations,
                            old_a, old_b, c, d, fc, fd,
                            region[0], region[1],
                        )
                        if func.getCount() + 2 > budget:
                            break
                        c, fc = d, fd
                        d = region[0] + q * (region[1] - region[0])

                        if not region[0] < c < d < region[1]:
                            stop_reason = 'rounding'
                            break

                        fd = func(d)
    x = region[0] / 2 + region[1] / 2
    fun = func(x)

    return {
            'x': x,
            'fun': fun,
            'region': region,
            'iterations': iterations,
            'counter': func.getCount(),
            'history': history,
            'stop_reason': stop_reason,
        }


def fibonacci(func, a, b, eps=None, budget=None):

    if a >= b:
        raise ValueError(
            'Левая граница a должна быть меньше правой границы b'
        )

    if (eps is None) == (budget is None):
        raise ValueError(
            'Нужно задать ровно один параметр: eps или budget'
        )

    if eps is not None and eps <= 0:
        raise ValueError('Точность eps должна быть положительной')

    if budget is not None:
        if not isinstance(budget, int) or isinstance(budget, bool):
            raise ValueError('Бюджет должен быть целым числом')

        if budget < 3:
            raise ValueError('Нужен бюджет не менее 3 вычислений')

    func.reset()
    func(a)
    func(b)

    iterations = 0
    history = []

    if eps is not None:
        
        stop_reason = 'accuracy'
        if b - a <= 2 * eps:
            x = (a + b) / 2
            fun = func(x)

            return {
                'x': x,
                'fun': fun,
                'region': [a, b],
                'iterations': iterations,
                'counter': func.getCount(),
                'history': history,
                'stop_reason': stop_reason,
            }

        delta = eps / 10
        goal = (b - a) / (2 * eps - delta)

        fib = [0, 1, 1, 2, 3]

        while goal > fib[-1]:
            fib.append(fib[-1] + fib[-2])

        n = len(fib) - 1

        c = a + fib[n - 2] / fib[n] * (b - a)
        d = a + fib[n - 1] / fib[n] * (b - a)

        fc = func(c)
        fd = func(d)

        while b - a > 2 * eps:
            if not a < c < d < b:
                stop_reason = 'rounding'
                break
            old_a, old_b = a, b

            if fc <= fd:
                b = d
                n -= 1
                iterations += 1

                save_step(
                    history, iterations,
                    old_a, old_b, c, d, fc, fd,
                    a, b,
                )

                if b - a <= 2 * eps:
                    break

                d, fd = c, fc

                if n == 3:
                    c = d - delta
                else:
                    c = a + fib[n - 2] / fib[n] * (b - a)

                fc = func(c)

            else:
                a = c
                n -= 1
                iterations += 1

                save_step(
                    history, iterations,
                    old_a, old_b, c, d, fc, fd,
                    a, b,
                )

                if b - a <= 2 * eps:
                    break

                c, fc = d, fd

                if n == 3:
                    d = c + delta
                else:
                    d = a + fib[n - 1] / fib[n] * (b - a)

                fd = func(d)

            if n == 3:
                break

        if (
            stop_reason != 'rounding'
            and n == 3
            and b - a > 2 * eps
        ):
            old_a, old_b = a, b

            if fc <= fd:
                b = d
            else:
                a = c

            iterations += 1

            save_step(
                history, iterations,
                old_a, old_b, c, d, fc, fd,
                a, b,
            )

    else:                    
        stop_reason = 'budget'
        if budget < 5:
            x = (a + b) / 2
            fun = func(x)

            return {
                'x': x,
                'fun': fun,
                'region': [a, b],
                'iterations': iterations,
                'counter': func.getCount(),
                'history': history,
                'stop_reason': stop_reason,
            }

        n = budget - 2
        fib = [0, 1, 1, 2, 3]

        while len(fib) <= n:
            fib.append(fib[-1] + fib[-2])

        delta = ((b - a) / fib[n]) / 100

        c = a + fib[n - 2] / fib[n] * (b - a)
        d = a + fib[n - 1] / fib[n] * (b - a)

        if n == 3:
            d = c + delta

        fc = func(c)
        fd = func(d)

        while n > 3:
            if not a < c < d < b:
                stop_reason = 'rounding'
                break
            old_a, old_b = a, b

            if fc <= fd:
                b = d
                n -= 1
                iterations += 1

                save_step(
                    history, iterations,
                    old_a, old_b, c, d, fc, fd,
                    a, b,
                )

                d, fd = c, fc

                if n == 3:
                    c = d - delta
                else:
                    c = a + fib[n - 2] / fib[n] * (b - a)
                if not a < c < d < b:
                    stop_reason = 'rounding'
                    break
                fc = func(c)

            else:
                a = c
                n -= 1
                iterations += 1

                save_step(
                    history, iterations,
                    old_a, old_b, c, d, fc, fd,
                    a, b,
                )

                c, fc = d, fd

                if n == 3:
                    d = c + delta
                else:
                    d = a + fib[n - 1] / fib[n] * (b - a)
                if not a < c < d < b:
                    stop_reason = 'rounding'
                    break
                fd = func(d)

        
        if stop_reason != 'rounding':
            old_a, old_b = a, b

            if fc <= fd:
                b = d
            else:
                a = c

        iterations += 1 

        save_step(
            history, iterations,
            old_a, old_b, c, d, fc, fd,
            a, b,
        )

    x = (a + b) / 2
    fun = func(x)

    return {
        'x': x,
        'fun': fun,
        'region': [a, b],
        'iterations': iterations,
        'counter': func.getCount(),
        'history': history,
        'stop_reason': stop_reason,
    }

def errors(result, reference):
    x = result['x']
    fun = result['fun']

    if x is None or fun is None:
        return None, None

    l, r = reference['x_min']

    error_x = max(l - x, 0.0, x - r)
    error_f = fun - reference['f_min']

    return error_x, error_f
#№ 3.1

list1 = [4]
list2 = [4]
list3 = [4]
dih_res = dichotomy(f3, -2, 2, delta=1e-5, eps=1e-4)
gold_res = golden_section(f3, -2, 2, eps=1e-4)
fib_res = fibonacci(f3, -2, 2, eps=1e-4)
for i in dih_res['history']:
    list1.append(i['new_length'])
for i in gold_res['history']:
    list2.append(i['new_length'])
for i in fib_res['history']:
    list3.append(i['new_length'])

x = [x for x in range(len(list1)-1)]
plt.plot(range(len(list1)), list1, label='Дихотомия')
plt.plot(range(len(list2)), list2, label='Золотое сечение')
plt.plot(range(len(list3)), list3, label='Фиибоначи', linestyle='--')
plt.xlabel('Номер итерации')
plt.ylabel('Длина интервала')
plt.title('Зависимость инетрваалов от номнера итерации')
plt.legend()
plt.grid(True)
plt.savefig("Длина интервала по итерациям.png", dpi=300)
plt.show()

list1 = []
list2 = []
list3 = []
for i in dih_res['history']:
    list1.append(i['new_length']/i['length'])
for i in gold_res['history']:
    list2.append(i['new_length']/i['length'])
for i in fib_res['history']:
    list3.append(i['new_length']/i['length'])

plt.plot(range(len(list1)), list1, label='Дихотомия')
plt.plot(range(len(list2)), list2, label='Золотое сечение')
plt.plot(range(len(list3)), list3, label='Фиибоначи')
plt.xlabel('Номер итерации')
plt.ylabel('Отношение длин интервалов')
plt.title('Отношение соседних длин интервалов по шагам')
plt.legend()
plt.grid(True)
plt.savefig("Отношение соседних длин интервалов.png", dpi=300)
plt.show()
#ПУНКТ 4.1
references = {
    'f1': {'f_min': -2, 'x_min': (-2, -2)},
    'f2': {'f_min': -2, 'x_min': (2, 2)},
    'f3': {'f_min': 0, 'x_min': (0.37, 0.37)},
    'f4': {'f_min': 0, 'x_min': (0.37, 0.37)},
    'f5': {'f_min': 0, 'x_min': (0.37, 0.37)},
    'f6': {'f_min': 0, 'x_min': (0.37 - 0.4, 0.37 + 0.4)},
    'f0': {'f_min': 1, 'x_min': (-2, 2)},
    'h':  {'f_min': 0, 'x_min': (2, 2)},
    'g':  {'f_min': 0, 'x_min': (1.2, 1.2)}
}

eps = 1e-4

header = (
    f"{'Функция':<8} "
    f"{'Метод':<18} "
    f"{'eps':>10} "
    f"{'Nf':>7} "
    f"{'L':>12} "
    f"{'x_hat':>14} "
    f"{'Ex':>12} "
    f"{'Ef':>12} "
    f"{'Остановка':<22}"
)

print(header)
print('-' * len(header))

for name, func in [('f0', f0), ('h', h)]:
    results = {
        'Сетка': grid(func, -2, 2, eps=eps),
        'Дихотомия': dichotomy(
            func, -2, 2, delta=eps / 10, eps=eps
        ),
        'Золотое сечение': golden_section(
            func, -2, 2, eps=eps
        ),
        'Фибоначчи': fibonacci(
            func, -2, 2, eps=eps
        ),
    }

    for method, result in results.items():
        error_x, error_f = errors(
            result, references[name]
        )

        a_final, b_final = result['region']
        length = b_final - a_final

        print(
            f"{name:<8} "
            f"{method:<18} "
            f"{eps:>10.1e} "
            f"{result['counter']:>7} "
            f"{length:>12.4e} "
            f"{result['x']:>14.9f} "
            f"{error_x:>12.4e} "
            f"{error_f:>12.4e} "
            f"{result['stop_reason']:<22}"
        )

    print('-' * len(header))

# #ПУНКТ 4.2
print('\nПУНКТ 4.2\n')

func = [
    ('f1', f1),
    ('f2', f2),
    ('f3', f3),
    ('f4', f4),
    ('f5', f5),
    ('f6', f6)
]
eps_val = [1e-2, 1e-4, 1e-6]

accuracy_results = []

header = (
    f"{'Функция':<8}"
    f"{'Метод':<18}"
    f"{'eps':>10}"
    f"{'Nf':>7}"
    f"{'L':>12}"
    f"{'argmin':>14}"
    f"{'Ex':>12}"
    f"{'Ex':>12}"
    f"{'Остановка':<24}"
)

print(header)
print('-'*len(header))
for name, func in func:
    for eps in eps_val:
        results = {
            'Сетка': grid(func, -2, 2, eps=eps),
            'Дихотомия': dichotomy(
                func, -2, 2, delta=eps / 10, eps=eps
            ),
            'Золотое сечение': golden_section(
                func, -2, 2, eps=eps
            ),
            'Фибоначчи': fibonacci(
                func, -2, 2, eps=eps
            ),
        }
        for method, result in results.items():
            error_x, error_f = errors(
                result, references[name]
            )

            a_final, b_final = result['region']
            length = b_final - a_final

            row = {
                'function': name,
                'method': method,
                'eps': eps,
                'Nf': result['counter'],
                'length': length,
                'x': result['x'],
                'Ex': error_x,
                'Ef': error_f,
                'stop_reason': result['stop_reason'],
                'theoretical_nodes': result.get(
                    'theoretical_nodes'
                ),
            }

            accuracy_results.append(row)

            if result['x'] is None:
                print(
                    f"{name:<8} "
                    f"{method:<18} "
                    f"{eps:>10.1e} "
                    f"{result['counter']:>7} "
                    f"{'—':>12} "
                    f"{'—':>14} "
                    f"{'—':>12} "
                    f"{'—':>12} "
                    f"{'Превышен лимит':<24}"
                )

                print(
                    ' ' * 8
                    + 'Теоретическое число узлов: '
                    + str(result['theoretical_nodes'])
                )

            else:
                print(
                    f"{name:<8} "
                    f"{method:<18} "
                    f"{eps:>10.1e} "
                    f"{result['counter']:>7} "
                    f"{length:>12.4e} "
                    f"{result['x']:>14.9f} "
                    f"{error_x:>12.4e} "
                    f"{error_f:>12.4e} "
                    f"{result['stop_reason']:<24}"
                )

        print('-' * len(header))

# #ПУНКТ 4.3
print('\nПУНКТ 4.3\n')

budg_val = [10, 20, 40]
budget_functions = [
    ('f3', f3),
    ('f6', f6),
]
budg_accuracy_results = []

for name, func in budget_functions:
    for budg in budg_val:
        results = {
            'Сетка': grid(func, -2, 2, budget=budg),
            'Дихотомия': dichotomy(
                func, -2, 2, delta= 1e-8, budget=budg
            ),
            'Золотое сечение': golden_section(
                func, -2, 2, budget=budg
            ),
            'Фибоначчи': fibonacci(
                func, -2, 2, budget=budg
            ),
        }
        for method, result in results.items():
            error_x, error_f = errors(
                result, references[name]
            )

            a_final, b_final = result['region']
            length = b_final - a_final

            row = {
                'function': name,
                'method': method,
                'budget': budg,
                'Nf': result['counter'],
                'length': length,
                'x': result['x'],
                'Ex': error_x,
                'Ef': error_f,
                'stop_reason': result['stop_reason'],
                'theoretical_nodes': result.get(
                    'theoretical_nodes'
                ),
            }

            budg_accuracy_results.append(row)
            print(
                f"{name:<8} "
                f"{method:<18} "
                f"{budg:>4} "
                f"{result['counter']:>7} "
                f"{length:>12.4e} "
                f"{result['x']:>14.9f} "
                f"{error_x:>12.4e} "
                f"{error_f:>12.4e} "
                f"{result['stop_reason']:<24}"
            )
        print('-' * len(header))

#ПУНКТ 4.4
methods = [
    'Сетка',
    'Дихотомия',
    'Золотое сечение',
    'Фибоначчи',
]
func = ['f1', 'f2', 'f3', 'f4', 'f5', 'f6']

for function in func:
    plt.figure(figsize = (9, 6))
    for method in methods:
        points = [
            row for row in accuracy_results
            if row['function'] == function
            and row['method'] == method
            and row['x'] is not None
        ]
        points.sort(key=lambda row: row['eps'], reverse= True)

        eps_values = [row['eps'] for row in points]
        counts = [row['Nf'] for row in points]

        plt.plot(
            eps_values,
            counts,
            marker = 'o',
            label = method
        )
    plt.xscale('log')
    plt.yscale('log')
    plt.gca().invert_xaxis()

    plt.xlabel('Требуемая точность')
    plt.ylabel('Число вычислений')
    plt.title(f"Зависимость затрат от точности для {function}")

    plt.legend()
    plt.grid(True, which='both')
    plt.tight_layout()
    plt.savefig(f"Затраты от точности для {function}.png", dpi=300)
    plt.show()

#Графики бюджет 
budg_func = ['f3', 'f6']

for function in budg_func:
    plt.figure(figsize=(9, 6))
    for method in methods:
        points = [
            row for row in budg_accuracy_results
            if row['function'] == function
            and row['method'] == method
            and row['x'] is not None
        ]
        points.sort(key=lambda row: row['Nf'])

        length = [row['length'] for row in points]
        counts = [row['Nf'] for row in points]

        plt.plot(
            counts,
            length,
            marker = 'o',
            label = method
        )

    plt.xlabel('Число вычислений Nf')
    plt.ylabel('Длина интервала L')
    plt.title(f"Зависимость длины интервала от затрат для {function}")

    plt.legend()
    plt.grid(True, which='both')
    plt.tight_layout()
    plt.savefig(f"Длина интервала от затрат для {function}.png", dpi=300)
    plt.show()

#Графики ошибки 
two_errors = ['Ex', 'Ef']
for error in two_errors:
    for function in budg_func:
        plt.figure(figsize=(9, 6))
        for method in methods:
            points = [
                row for row in budg_accuracy_results
                if row['function'] == function
                and row['method'] == method
                and row['x'] is not None
            ]
            errs = [row[error] for row in points]
            counts = [row['Nf'] for row in points]

            plt.plot(
                counts,
                errs,
                marker = 'o',
                label = method
            )

        plt.xlabel(f'Число вычислений Nf')
        plt.ylabel(f"Ошибка {error}")
        plt.title(f"Зависимость {error} от затрат для {function}")

        plt.legend()
        plt.grid(True, which='both')
        plt.tight_layout()
        plt.savefig(f"Ошибка {error} от затрат для {function}.png", dpi=300)
        plt.show()

#ПУНКТ 5
regions = (
    (-2, 2, 10),
    (0.5, 2, 10)
    )
for r in regions:
    x_val = np.linspace(r[0], r[1], r[2])
    first = (x_val - 1.2) ** 2
    second = (x_val + 0.8) ** 2 + 0.15
    y_val = np.minimum(first, second)

    plt.figure(figsize = (9, 6))
    plt.plot(
        x_val,
        y_val,
        marker = 'o',
        label = 'g(x)',
        )

    plt.xlabel('x')
    plt.ylabel('g(x)')
    plt.title(f"график g(x) на отрезке[{r[0]}, {r[1]}]")

    plt.grid(True)
    plt.tight_layout()
    plt.legend()
    plt.savefig(f"График функции g на отрезке от {r[0]} до {r[1]}.png", dpi=300)
    plt.show()

#ПУНКТ 5.2
methods = [
    ('Сетка', grid),
    ('Дихотомия', dichotomy),
    ('Золотое сечение', golden_section),
    ('Фибоначчи', fibonacci)
]

header = (
    f"{'Метод':<18} "
    f"{'Nf':>7} "
    f"{'L':>12} "
    f"{'x_hat':>14} "
    f"{'Ex':>12} "
    f"{'Ef':>12} "
    f"{'Остановка':<24}"
)
regions = [
    (-2, 2),
    (0.5, 2)
]

eps = 1e-4

g_results = {}
for a, b in regions:
    results = {
        'Сетка': grid(g, a, b, eps=eps),

        'Дихотомия': dichotomy(
            g, a, b,
            delta=eps / 10,
            eps=eps,
        ),

        'Золотое сечение': golden_section(
            g, a, b, eps=eps
        ),

        'Фибоначчи': fibonacci(
            g, a, b, eps=eps
        ),
    }

    g_results[(a, b)] = results

    print(f"\nОтрезок [{a}, {b}], eps = {eps}")
    print(header)
    print('-' * len(header))

    for method, result in results.items():
        error_x, error_f = errors(
            result, references['g']
        )

        a_final, b_final = result['region']
        length = b_final - a_final

        print(
            f"{method:<18} "
            f"{result['counter']:>7} "
            f"{length:>12.4e} "
            f"{result['x']:>14.9f} "
            f"{error_x:>12.4e} "
            f"{error_f:>12.4e} "
            f"{result['stop_reason']:<24}"
        )

for region, results in g_results.items():
    print(f"\nИсходный отрезок: {region}")
    for method, result in results.items():
        history = result['history']
        lost = False
        for step in history:
            a_k = step['new_a']
            b_k = step['new_b']
            if not(a_k <= 1.2 <= b_k):
                iteration = step['iteration']
                print(
                    f"{method}: точка 1.2 потеряна "
                    f"на итерации номер {iteration}")
                print(f"  До:    [{step['a']}, {step['b']}]")
                print(f"  После: [{a_k}, {b_k}]")
                if 'fc' in step:
                    c = step['c']
                    d = step['d']
                    fc = step['fc']
                    fd = step['fd']

                    print(f"  c = {c:.10f}, g(c) = {fc:.10f}")
                    print(f"  d = {d:.10f}, g(d) = {fd:.10f}")

                    if fc <= fd:
                        print('  g(c) <= g(d): оставили [a, d].')
                        print('  Правую часть (d, b] отбросили вместе с точкой 1.2.')
                    else:
                        print('  g(c) > g(d): оставили [c, b].')
                        print('  Левую часть [a, c) отбросили вместе с точкой 1.2.')
                lost = True
                break
        if not(lost):
            print(f"{method}: точка 1.2 не терялась")

# ПУНКТ 5.3
for region, results in g_results.items():
    print(f"\nИсходный отрезок: {region}")
    print(
        f"{'Метод':<18} "
        f"{'L':>14} "
        f"{'Ex':>14} "
        f"{'Ef':>14}"
    )

    for method, result in results.items():
        a_final, b_final = result['region']
        x_hat = result['x']

        length = b_final - a_final
        error_x = abs(x_hat - 1.2)
        error_f = result['fun']

        print(
            f"{method:<18} "
            f"{length:>14.6e} "
            f"{error_x:>14.6e} "
            f"{error_f:>14.6e}"
        )
#ПУНКТ 6
print('\nПУНКТ6.2\n')
functions = [
    ('f3', f3),
    ('f5', f5)
]

eps = 1e-6
B = [0, 10**16]
A = [1e-12, 1, 1e12]

def make_scaled(func, A, B):
    @counter
    def scaled(x):
        return A * func(x) + B

    return scaled

results = {} 
round_changes = {}

for func_name, func in functions:
    for a in A:
        for b in B:
            key = (func_name, a, b)
            result = golden_section(make_scaled(func, a, b), -2, 2, eps=eps)
            results[key] = result

            first_change = None

            for step in result['history']:
                c = step['c']
                d = step['d']
                
                original_fc = func(c)
                original_fd = func(d)

                scaled_decision = step['fc'] <= step['fd']

                original_decision = original_fc <= original_fd

                if scaled_decision != original_decision:
                    first_change = {
                        'iteration': step['iteration'],
                        'c': c,
                        'd': d,
                        'original_fc': original_fc,
                        'original_fd': original_fd,
                        'scaled_fc': step['fc'],
                        'scaled_fd': step['fd'],
                        'original_decision': original_decision,
                        'scaled_decision': scaled_decision,
                    }

                    break

            round_changes[key] = first_change



print(
    f"{'Функция':<10} "
    f"{'A':>12} "
    f"{'B':>12} "
    f"{'Nf':>6} "
    f"{'argmin':>15} "
    f"{'a_final':>15} "
    f"{'b_final':>15} "
    f"{'L':>12} "
    f"{'stop_reason':>16}"
)

for (func_name, a, b), result in results.items():
    left, right = result['region']
    length = right - left

    print(
        f"{func_name:<10} "
        f"{a:>12.2e} "
        f"{b:>12.2e} "
        f"{result['counter']:>6} "
        f"{result['x']:>15.9f} "
        f"{left:>15.9f} "
        f"{right:>15.9f} "
        f"{length:>12.4e} "
        f"{result['stop_reason']:>16}"
    )


for (func_name, a, b), change in round_changes.items():
    print(f"\n{func_name}, A={a:.2e}, B={b:.2e}")

    if change is None:
        print('Изменений выбора ветви не найдено.')
        continue

    print(f"Первое изменение: шаг {change['iteration']}")
    print(f"c = {change['c']:.17g}")
    print(f"d = {change['d']:.17g}")

    print(f"f(c) = {change['original_fc']:.17g}")
    print(f"f(d) = {change['original_fd']:.17g}")

    print(f"Af(c) + B = {change['scaled_fc']:.17g}")
    print(f"Af(d) + B = {change['scaled_fd']:.17g}")

    original_region = (
        '[a, d]' if change['original_decision'] else '[c, b]'
    )
    scaled_region = (
        '[a, d]' if change['scaled_decision'] else '[c, b]'
    )

    print(f"По исходной функции оставили бы: {original_region}")
    print(f"По преобразованной оставили:     {scaled_region}")

original_functions = dict(functions)

print(
    f"{'Функция':<10} "
    f"{'A':>12} "
    f"{'B':>12} "
    f"{'Nf':>6} "
    f"{'argmin':>15} "
    f"{'L':>12} "
    f"{'Ex':>12} "
    f"{'Ef_original':>14} "
    f"{'stop_reason':>16}"
)

#ПУНКТ 6.3
print('\nПУНКТ6.3\n')
for (func_name, a, b), result in results.items():
    left, right = result['region']
    length = right - left

    argmin = result['x']

    Ex = abs(argmin - 0.37)

    original_func = original_functions[func_name]
    Ef_original = original_func(argmin)

    result['Ex'] = Ex
    result['Ef_original'] = Ef_original

    print(
        f"{func_name:<10} "
        f"{a:>12.2e} "
        f"{b:>12.2e} "
        f"{result['counter']:>6} "
        f"{argmin:>15.9f} "
        f"{length:>12.4e} "
        f"{Ex:>12.4e} "
        f"{Ef_original:>14.4e} "
        f"{result['stop_reason']:>16}"
    )

#ПУНКТ ?
def top(x1, y1, x2, y2, x3, y3):
    if x1 == x2 or x1 == x3 or x2 == x3:
        return None
    go12 = (y2-y1)/(x2-x1)
    go23 = (y3-y2)/(x3-x2)
    a = (go23 - go12)/(x3-x1)
    if a < 0 or a == 0:
        return None
    b = go12 - a*(x1 + x2)
    t = -b/(2*a)
    return t

def save_brent_step(
    history, iteration,
    a, b, x, w, v, fx,
    u, fu, step_type,
    new_a, new_b
):
    history.append({
        'iteration': iteration,

        'a': a,
        'b': b,
        'length': b - a,

        'x': x,
        'w': w,
        'v': v,
        'fx': fx,

        'u': u,
        'fu': fu,
        'step_type': step_type,

        'new_a': new_a,
        'new_b': new_b,
        'new_length': new_b - new_a,
    })

def brent(func, a, b, eps, max_iter=10_000):
    if not math.isfinite(a) or not math.isfinite(b):
        raise ValueError('Границы должны быть конечными числами')

    if a >= b:
        raise ValueError(
            'Левая граница a должна быть меньше правой границы b'
        )

    if eps is None or not math.isfinite(eps) or eps <= 0:
        raise ValueError('Точность eps должна быть положительным конечным числом')

    if (
        not isinstance(max_iter, int)
        or isinstance(max_iter, bool)
        or max_iter <= 0
    ):
        raise ValueError('max_iter должен быть положительным целым числом')

    func.reset()
    func(a)
    func(b)

    q = (3 - 5 ** 0.5) / 2

    x = a + q * (b - a)
    fx = func(x)

    w = x
    v = x
    fw = fx
    fv = fx

    iterations = 0
    history = []

    d = 0.0
    e = 0.0

    stop_reason = 'accuracy'

    while b - a > 2 * eps:
        if iterations >= max_iter:
            stop_reason = 'max_iter'
            break

        old_a, old_b = a, b
        old_x, old_w, old_v = x, w, v
        old_fx = fx

        middle = a / 2 + b / 2

        min_step = max(
            eps / 10,
            4 * math.ulp(max(1.0, abs(a), abs(b)))
        )

        previous_e = e
        e = d

        step_type = None

        candidate = top(x, fx, w, fw, v, fv)

        if candidate is not None and math.isfinite(candidate):
            proposed_d = candidate - x
            inside = (
                a + min_step < candidate < b - min_step
            )

            short_enough = (
                abs(proposed_d) < abs(previous_e) / 2
            )

            separated = abs(proposed_d) >= min_step

            if inside and short_enough and separated:
                d = proposed_d
                step_type = 'parabolic'

        if step_type is None:
            if x < middle:
                e = b - x
            else:
                e = a - x

            d = q * e
            step_type = 'golden'

        u = x + d

        if not (a < u < b) or u == x:
            stop_reason = 'rounding'
            break

        new_f = func(u)

        if new_f <= fx:
            if u > x:
                a = x
            else:
                b = x

            v, fv = w, fw
            w, fw = x, fx
            x, fx = u, new_f

        else:
            if u > x:
                b = u
            else:
                a = u


            if new_f <= fw or w == x:
                v, fv = w, fw
                w, fw = u, new_f

            elif new_f <= fv or v == x or v == w:
                v, fv = u, new_f

        iterations += 1

        save_brent_step(
            history, iterations,
            old_a, old_b,
            old_x, old_w, old_v, old_fx,
            u, new_f, step_type,
            a, b
        )

    arrgmin = a / 2 + b / 2
    fun = func(arrgmin)

    return {
        'x': arrgmin,
        'fun': fun,
        'region': [a, b],
        'iterations': iterations,
        'counter': func.getCount(),
        'history': history,
        'stop_reason': stop_reason,

        'best_x': x,
        'best_fun': fx,
    }

functions = [
    ('f3', f3),
    ('f4', f4),
    ('f5', f5),
]

eps_values = [1e-4, 1e-6]

methods = [
    ('Золотое сечение', golden_section),
    ('Брент', brent),
]

brent_compare = []

for func_name, func in functions:
    for eps in eps_values:
        for method_name, method in methods:
            result = method(func, -2, 2, eps=eps)

            arrgmin = result['x']
            left, right = result['region']
            length = right - left

            Ex = abs(arrgmin - 0.37)
            Ef = result['fun']

            row = {
                'function': func_name,
                'method': method_name,
                'eps': eps,
                'arrgmin': arrgmin,
                'length': length,
                'Ex': Ex,
                'Ef': Ef,
                'Nf': result['counter'],
                'iterations': result['iterations'],
                'stop_reason': result['stop_reason'],
                'result': result,
            }

            brent_compare.append(row)
print('\nЗадание 7.3\n')
print(
    f"{'Функция':<8} "
    f"{'Метод':<18} "
    f"{'eps':>10} "
    f"{'Nf':>6} "
    f"{'arrgmin':>15} "
    f"{'L':>12} "
    f"{'Ex':>12} "
    f"{'Ef':>12} "
    f"{'Остановка':>12}"
)

for row in brent_compare:
    print(
        f"{row['function']:<8} "
        f"{row['method']:<18} "
        f"{row['eps']:>10.1e} "
        f"{row['Nf']:>6} "
        f"{row['arrgmin']:>15.9f} "
        f"{row['length']:>12.4e} "
        f"{row['Ex']:>12.4e} "
        f"{row['Ef']:>12.4e} "
        f"{row['stop_reason']:>12}"
    )