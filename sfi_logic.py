
GRID_SIZE = 1.0  # ~100 km (1 degree ≈ 111 km)

def calculate_sfi(N, P, K, M, pH):
    Nn = min(N / 280, 1)
    Pn = min(P / 22, 1)
    Kn = min(K / 140, 1)
    Mn = min(M / 25, 1)
    pHn = max(0, 1 - abs(pH - 6.5) / 6.5)

    sfi = (0.25*Nn + 0.25*Pn + 0.20*Kn + 0.15*Mn + 0.15*pHn)
    return round(sfi, 3)

def verdict(sfi):
    if sfi < 0.40:
        return "Infertile"
    elif sfi < 0.55:
        return "Poor Fertility"
    elif sfi < 0.70:
        return "Average Fertility"
    elif sfi < 0.85:
        return "Good Fertility"
    else:
        return "Very Fertile"

def get_grid_id(lat, lon):
    gx = int(lat // GRID_SIZE)
    gy = int(lon // GRID_SIZE)
    return f"{gx}_{gy}"

def mean_sfi(readings):
    if len(readings) < 5:
        return None
    total = sum(r.sfi for r in readings)
    return round(total / len(readings), 3)

def area_verdict(sfi):
    return verdict(sfi)

def color_from_verdict(v):
    colors = {
        "Infertile": "#dc2626",
        "Poor Fertility": "#f97316",
        "Average Fertility": "#facc15",
        "Good Fertility": "#4ade80",
        "Very Fertile": "#166534"
    }
    return colors[v]
