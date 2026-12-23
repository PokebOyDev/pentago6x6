import random
def dw(w):
    return 4*(w**3) - 12*(w**2) + 8*w - 0.2

def dw2(w2):
    return 2*w2

def fx(w, w2):
    return (w**2) * (w-2)**2 + w2**2 - 0.2*w


def find_min(eps, lr, epoch, start, start2):
    w = start
    w2 = start2
    for i in range(epoch):
        dw_value = dw(w)
        dw2_value = dw2(w2)

        if abs(dw_value) > eps:
            w = w - lr * dw(w)

        if abs(dw2_value) > eps:
            w2 = w2 - lr * dw2(w2)

    return w, w2


if __name__ == "__main__":
    RandomX = random.random()
    RandomY = random.random()

    print(find_min(0.00000001, 0.001, 100000, RandomX, RandomY))