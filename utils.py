import time
import random

def formata_num(num):
    num = round(num, 2)
    if num == int(num):
        return f"{int(num):,}".replace(",", ".")
    else:
        return f"{num:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

def formata_pct(num):
    novo = str(num) + "%"
    return novo

if __name__ == "__main__":
    tam = 1000000

    start = time.time()
    for i in range(tam):
        x = random.random() * 100_000
        x1 = formata_num(x)
    print(f"Levou {time.time() - start} segundos (1)")