import glob
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Assets", "_Project", "Data")


def fields(path):
    s = open(path).read()
    return {m.group(1): m.group(2).strip() for m in re.finditer(r"\n  (\w+): ([^\n{]*)", s)}, s


def num(d, k, default=0.0):
    try:
        return float(d.get(k, default))
    except ValueError:
        return default


def load():
    cfg, _ = fields(os.path.join(ROOT, "Config", "GameConfig.asset"))
    recipes = []
    for f in glob.glob(os.path.join(ROOT, "Recipes", "*.asset")):
        d, s = fields(f)
        comps = len(re.findall(r"\n  - \{fileID", s.split("components:")[1].split("basePrice")[0]))
        recipes.append(dict(id=d["id"], price=num(d, "basePrice"), xp=num(d, "xpReward"), level=num(d, "unlockLevel"),
                            arc=num(d, "unlockArc"), cost=num(d, "unlockCost"), parents=d.get("fromParents") == "1",
                            n=comps))
    days = []
    for f in sorted(glob.glob(os.path.join(ROOT, "Levels", "Day_A*.asset"))):
        d, _ = fields(f)
        a, i = re.search(r"Day_A(\d)_(\d)", f).groups()
        days.append(dict(arc=int(a), day=int(i), target=num(d, "targetRevenue"), customers=num(d, "totalCustomers"),
                         complexity=int(num(d, "maxRecipeComplexity")), rush=d.get("hasLunchRush") == "1",
                         length=num(d, "dayLengthSeconds")))
    arcs = {}
    for f in glob.glob(os.path.join(ROOT, "Levels", "Arc_*.asset")):
        d, _ = fields(f)
        arcs[int(re.search(r"Arc_(\d)", f).group(1))] = dict(target=num(d, "arcRevenueTarget"), sat=num(d, "minSatisfaction"),
                                                         rent=num(d, "dailyRent"))
    customers = []
    for f in glob.glob(os.path.join(ROOT, "Customers", "Customer_*.asset")):
        d, _ = fields(f)
        if d.get("isSpecialGuest") == "1":
            continue
        customers.append(dict(pay=num(d, "payMultiplier"), weight=num(d, "spawnWeight"), arc=num(d, "minArc")))
    upgrades = {}
    for f in glob.glob(os.path.join(ROOT, "Upgrades", "*.asset")):
        d, _ = fields(f)
        upgrades[d["id"]] = dict(base=num(d, "baseCost"), growth=num(d, "costGrowth"), value=num(d, "valuePerLevel"),
                                 max=int(num(d, "maxLevel")))
    return cfg, recipes, days, arcs, customers, upgrades


PROFILES = {
    "pemula": dict(dish=20.0, mix=(0.35, 0.45, 0.20), fry=0.5),
    "rata-rata": dict(dish=15.0, mix=(0.55, 0.35, 0.10), fry=0.7),
    "mahir": dict(dish=11.0, mix=(0.75, 0.22, 0.03), fry=0.9),
    "kesulitan": dict(dish=26.0, mix=(0.15, 0.45, 0.40), fry=0.35),
}
SITES = {1: 3, 2: 6, 3: 10}
UPGRADE_ORDER = ["sepatu", "kompor", "penggorengan2", "kursi", "ulekan", "kompor", "kursi", "branding", "sepatu",
                 "kipas", "ulekan", "branding", "kompor", "sepatu", "kipas", "branding", "ulekan", "kipas"]


def scaled(base, growth, steps):
    return round(base * growth ** steps / 5000) * 5000


def simulate(profile, data):
    cfg, recipes, days, arcs, customers, upgrades = data
    p = PROFILES[profile]
    grace = num(cfg, "closingGraceSeconds", 40) * 0.5
    max_level = int(num(cfg, "maxLevel", 12))

    def xp_need(lv):
        return sum(round(num(cfg, "xpForLevel2", 55) * num(cfg, "xpGrowth", 1.4) ** k) for k in range(lv - 1))

    st = dict(money=num(cfg, "startingMoney", 50000), rep=0.15, level=1, xp=0.0,
              unlocked={r["id"] for r in recipes if r["arc"] <= 1 and r["cost"] <= 0 and not r["parents"] and r["level"] <= 1},
              owned={k: 0 for k in upgrades}, staff=[], branches=[], gifts=set())
    perfect, good, late = p["mix"]
    p_left = perfect * 0.75 + good * 0.42 + late * 0.15
    time_bonus = perfect * num(cfg, "perfectPayBonus") + good * num(cfg, "goodPayBonus") + late * num(cfg, "latePayBonus")
    rows, attempts = [], {}
    i, arc_rev, arc_sat, arc_served, snapshot = 0, 0, 0.0, 0, None

    def copy(s):
        return dict(s, unlocked=set(s["unlocked"]), owned=dict(s["owned"]), staff=list(s["staff"]),
                    branches=list(s["branches"]), gifts=set(s["gifts"]))

    while i < len(days):
        d = days[i]
        arc = d["arc"]
        if d["day"] == 1:
            arc_rev, arc_sat, arc_served, snapshot = 0, 0.0, 0, copy(st)
        day_len = (d["length"] or num(cfg, "dayLengthSeconds", 200)) + grace
        menu = [r for r in recipes if r["id"] in st["unlocked"] and (d["complexity"] == 0 or r["n"] <= d["complexity"])]
        avg_price = sum(r["price"] for r in menu) / len(menu)
        avg_xp = sum(r["xp"] for r in menu) / len(menu)
        pool = [c for c in customers if c["arc"] <= arc]
        pay_mult = sum(c["pay"] * c["weight"] for c in pool) / sum(c["weight"] for c in pool)
        quality = (0.55 + 0.45 * (st["level"] - 1) / (max_level - 1)) * (p["fry"] + (1 - p["fry"]) * 0.82)
        owned, staff = st["owned"], st["staff"]
        price_bonus = owned["branding"] * upgrades["branding"]["value"] + 0.06 * staff.count("cashier")
        speed = (1 + owned["sepatu"] * upgrades["sepatu"]["value"] * 0.35
                 + owned["kompor"] * upgrades["kompor"]["value"] * 0.25
                 + owned["ulekan"] * upgrades["ulekan"]["value"] * 0.1
                 + (0.1 if arc == 1 and owned["penggorengan2"] else 0))
        rate = speed / p["dish"] + 0.6 * staff.count("cook") / 12 + 0.3 * staff.count("server") / 12
        if d["rush"]:
            rate *= 0.9
        seats = SITES[arc] + owned["kursi"]
        seat_cap = seats * day_len / (p["dish"] / speed * 1.3 + 6.5)
        demand = round(d["customers"] * (1 + st["rep"] * num(cfg, "reputationToCustomerBonus", 0.55)))
        served = int(min(demand, rate * day_len, seat_cap))
        lost = demand - served
        pay = round(avg_price * time_bonus * (0.75 + 0.35 * quality) * (1 + price_bonus) * pay_mult / 500) * 500
        branch_income = sum(round(num(cfg, "branchBaseIncome") * lv * (0.6 + 0.25 * n) * (0.7 + st["rep"] * 0.8) / 1000) * 1000
                            for lv, n in st["branches"])
        revenue = served * pay + branch_income
        expenses = (num(cfg, "dailyIngredientCost") + arcs[arc]["rent"]
                    + round(served * pay * num(cfg, "ingredientCostPerServing") / 500) * 500
                    + num(cfg, "staffSalary") * len(staff)
                    + sum(num(cfg, "branchCostPerLevel") * lv + num(cfg, "branchCostPerStaff") * n for lv, n in st["branches"]))
        st["money"] += revenue - expenses
        st["rep"] = min(1.0, max(0.0, st["rep"] + served * perfect * num(cfg, "reputationGainPerPerfect")
                                 - lost * num(cfg, "reputationLossPerAbandon")))
        st["xp"] += served * avg_xp
        while st["level"] < max_level and st["xp"] >= xp_need(st["level"] + 1):
            st["level"] += 1
        sat = p_left * 0.75 + quality * 0.25
        arc_rev += revenue
        arc_sat += sat * served
        arc_served += served
        stars = int(revenue >= d["target"]) + int(lost <= max(1, demand * 0.1)) + int(sat >= 0.8)
        if st["money"] < 0:
            rows.append((arc, d["day"], d["target"], demand, served, revenue, st["money"], stars, "BANGKRUT, ulang arc"))
            st = copy(snapshot)
            i = next(k for k, x in enumerate(days) if x["arc"] == arc and x["day"] == 1)
            continue
        bought = []
        buffer = 15000 + expenses
        if arc not in st["gifts"]:
            st["gifts"].add(arc)
            st["money"] += num(cfg, "fatherGift", 25000)
            bought.append("modal Ayah")
        for r in sorted(recipes, key=lambda r: r["price"]):
            if r["id"] in st["unlocked"] or r["arc"] > arc or r["level"] > st["level"]:
                continue
            if r["parents"]:
                st["unlocked"].add(r["id"]); bought.append(r["id"].replace("geprek_", "resep ") + " (Ibu)")
            elif st["money"] - r["cost"] >= buffer:
                st["money"] -= r["cost"]; st["unlocked"].add(r["id"]); bought.append(r["id"].replace("geprek_", "resep "))
        if arc >= 2:
            for role in ("cook", "server", "cashier"):
                hire = scaled(num(cfg, "staffHireBase"), num(cfg, "staffHireGrowth"), len(staff))
                if role not in staff and len(staff) < int(num(cfg, "staffMaxCount")) and st["money"] - hire >= buffer + 30000:
                    st["money"] -= hire; staff.append(role); bought.append("rekrut " + role)
                    break
        if arc >= 3 and d["day"] >= 2:
            cost = scaled(num(cfg, "branchOpenBase"), num(cfg, "branchOpenGrowth"), len(st["branches"]))
            if st["money"] - cost >= buffer + 60000:
                st["money"] -= cost; st["branches"].append((1, 1)); bought.append("buka cabang")
        for key in UPGRADE_ORDER:
            u = upgrades[key]
            if owned[key] >= u["max"] or (key == "penggorengan2" and arc > 1):
                continue
            cost = scaled(u["base"], u["growth"], owned[key])
            if st["money"] - cost >= buffer:
                st["money"] -= cost; owned[key] += 1; bought.append(f"{key} {owned[key]}")
                break
        rows.append((arc, d["day"], d["target"], demand, served, revenue, st["money"], stars, ", ".join(bought)))
        if d["day"] == max(x["day"] for x in days if x["arc"] == arc):
            tries = attempts.get(arc, 0)
            need = round(arcs[arc]["target"] * max(0.7, 1 - 0.1 * tries) / 5000) * 5000
            need_sat = max(0.3, arcs[arc]["sat"] - 0.05 * tries)
            passed = arc_rev >= need and arc_sat / max(1, arc_served) >= need_sat
            rows.append((arc, "lapor", need, "", "", arc_rev, st["money"], "",
                         f"LULUS (kepuasan {arc_sat / max(1, arc_served):.0%})" if passed
                         else f"GAGAL (kepuasan {arc_sat / max(1, arc_served):.0%} < {need_sat:.0%}), ulang arc dengan keringanan"))
            if not passed:
                attempts[arc] = attempts.get(arc, 0) + 1
                if attempts[arc] >= 6:
                    rows.append((arc, "-", "", "", "", "", "", "", "BUNTU: gagal 6 kali"))
                    break
                i = next(k for k, x in enumerate(days) if x["arc"] == arc and x["day"] == 1)
                continue
        i += 1
    return rows


def rupiah(v):
    return "" if v == "" else f"{int(v):,}".replace(",", ".")


if __name__ == "__main__":
    data = load()
    for prof in (sys.argv[1:] or PROFILES):
        print(f"\n### Pemain {prof}\n")
        print("| Arc | Hari | Target | Pelanggan | Dilayani | Omzet | Uang akhir | Bintang | Catatan malam |")
        print("|---|---|---:|---:|---:|---:|---:|---:|---|")
        for r in simulate(prof, data):
            print(f"| {r[0]} | {r[1]} | {rupiah(r[2])} | {r[3]} | {r[4]} | {rupiah(r[5])} | {rupiah(r[6])} | {r[7]} | {r[8]} |")
