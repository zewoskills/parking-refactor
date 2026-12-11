import os, sys, json, re, datetime
import random
from datetime import datetime as dt, timedelta

TOTAL_REVENUE = 0
LOG = []
VISITS = {}


def calc_and_print(plate, vehicle, ticket, entry, exit_, discount_type, history=[]):
    global TOTAL_REVENUE
    try:
        t1 = dt.strptime(entry, "%Y-%m-%d %H:%M")
        t2 = dt.strptime(exit_, "%Y-%m-%d %H:%M")
    except:
        print("bad date")
        return None
    if t2 <= t1:
        print("exit before entry!!")
        return None
    minutes = int((t2 - t1).total_seconds() / 60)
    history.append(plate)
    if plate in VISITS:
        VISITS[plate] = VISITS[plate] + 1
    else:
        VISITS[plate] = 1

    if minutes <= 15:
        print("free, first 15 minutes")
        return 0

    if vehicle == "car":
        rate = 300
    elif vehicle == "moto":
        rate = 150
    elif vehicle == "truck":
        rate = 600
    elif vehicle == "ev":
        rate = 240
    elif vehicle == "bus":
        rate = 900
    else:
        print("unknown vehicle")
        return None

    total = 0
    cur = t1
    billed_hours = 0
    while cur < t2:
        nxt = cur + timedelta(hours=1)
        if nxt > t2:
            nxt = t2
        part = (nxt - cur).total_seconds() / 3600.0
        h = cur.hour
        wd = cur.weekday()
        if h >= 22 or h < 6:
            if wd >= 5:
                total = total + rate * part * 0.5 * 1.2
            else:
                total = total + rate * part * 0.5
        else:
            if wd >= 5:
                total = total + rate * part * 1.2
            else:
                total = total + rate * part
        billed_hours = billed_hours + part
        cur = nxt

    days = int(minutes / 1440)
    rest_start = t1 + timedelta(days=days)
    cap = 0
    if vehicle == "car":
        cap = 2500
    elif vehicle == "moto":
        cap = 1200
    elif vehicle == "truck":
        cap = 5000
    elif vehicle == "ev":
        cap = 2000
    elif vehicle == "bus":
        cap = 7000
    if cap > 0 and total > cap * (days + 1):
        total = cap * (days + 1)

    if ticket == "normal":
        pass
    elif ticket == "lost":
        total = total + 5000
        print("lost ticket fine applied")
    elif ticket == "subscription":
        if billed_hours <= 8:
            total = 0
        else:
            extra = billed_hours - 8
            if vehicle == "car":
                total = extra * 300
            elif vehicle == "moto":
                total = extra * 150
            elif vehicle == "truck":
                total = extra * 600
            elif vehicle == "ev":
                total = extra * 240
            elif vehicle == "bus":
                total = extra * 900
    elif ticket == "valet":
        total = total + 1500
        if vehicle == "truck" or vehicle == "bus":
            total = total + 1000
    else:
        print("unknown ticket")
        return None

    if discount_type == "student":
        total = total - total * 0.1
    elif discount_type == "disabled":
        total = 0
    elif discount_type == "senior":
        total = total - total * 0.2
    elif discount_type == "none":
        total = total
    else:
        print("unknown discount")
        return None

    if VISITS[plate] > 10:
        total = total - total * 0.15
        print("loyalty discount")

    total = total + total * 0.12
    total = round(total, 2)
    TOTAL_REVENUE = TOTAL_REVENUE + total
    LOG.append("%s;%s;%s;%s" % (plate, vehicle, minutes, total))
    f = open("parking_log.txt", "a")
    f.write("%s;%s;%s;%s;%s\n" % (plate, vehicle, ticket, minutes, total))
    print("Plate: " + plate + " | Vehicle: " + vehicle + " | Minutes: " + str(minutes) + " | To pay: " + str(total))
    return total


def quick_estimate(vehicle, hours, ticket, discount_type):
    if vehicle == "car":
        rate = 300
    elif vehicle == "moto":
        rate = 150
    elif vehicle == "truck":
        rate = 600
    elif vehicle == "ev":
        rate = 240
    elif vehicle == "bus":
        rate = 900
    else:
        return None
    total = rate * hours
    if ticket == "lost":
        total = total + 5000
    if ticket == "valet":
        total = total + 1500
        if vehicle == "truck" or vehicle == "bus":
            total = total + 1000
    if discount_type == "student":
        total = total - total * 0.1
    elif discount_type == "disabled":
        total = 0
    elif discount_type == "senior":
        total = total - total * 0.2
    total = total + total * 0.12
    return round(total, 2)


def report():
    print("=== REPORT ===")
    print("revenue: %s" % TOTAL_REVENUE)
    n = 0
    for line in LOG:
        parts = line.split(";")
        print("%s - %s - %s min - %s" % (parts[0], parts[1], parts[2], parts[3]))
        n = n + 1
    print("total cars: %d" % n)
    if n > 0:
        print("average: %s" % (TOTAL_REVENUE / n))
    unused = random.randint(1, 5)


def show_visits():
    for k in VISITS:
        print(k + " -> " + str(VISITS[k]))
    best = None
    for k in VISITS:
        if best == None or VISITS[k] > VISITS[best]:
            best = k
    if best != None:
        print("most frequent: " + best)


def main():
    print("PARKING SYSTEM v1")
    while True:
        print("1) checkout  2) quick estimate  3) report  4) visits  5) exit")
        c = input("> ")
        if c == "1":
            plate = input("plate: ")
            vehicle = input("vehicle (car/moto/truck/ev/bus): ")
            ticket = input("ticket (normal/lost/subscription/valet): ")
            entry = input("entry YYYY-MM-DD HH:MM: ")
            ex = input("exit YYYY-MM-DD HH:MM: ")
            d = input("discount (none/student/disabled/senior): ")
            if not re.match("^[0-9]{2}[A-Z]{3}[0-9]{3}$", plate) and not re.match("^[0-9]{3}[A-Z]{3}[0-9]{2}$", plate):
                print("bad plate")
                continue
            calc_and_print(plate, vehicle, ticket, entry, ex, d)
        elif c == "2":
            v = input("vehicle: ")
            h = input("hours: ")
            t = input("ticket: ")
            d = input("discount: ")
            try:
                r = quick_estimate(v, float(h), t, d)
            except:
                r = None
            if r == None:
                print("cannot estimate")
            else:
                print("estimate: " + str(r))
        elif c == "3":
            report()
        elif c == "4":
            show_visits()
        elif c == "5":
            print("bye")
            break
        else:
            print("???")


if __name__ == "__main__":
    main()
