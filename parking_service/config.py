from parking_service.models import DiscountType, VehicleType

FREE_MINUTES = 15
MINUTES_PER_DAY = 1440

NIGHT_START_HOUR = 22
NIGHT_END_HOUR = 6
NIGHT_MULTIPLIER = 0.5

FIRST_WEEKEND_WEEKDAY = 5
WEEKEND_MULTIPLIER = 1.2

TAX_RATE = 0.12

LOYALTY_VISITS_THRESHOLD = 10
LOYALTY_DISCOUNT = 0.15

LOST_TICKET_FINE = 5000
VALET_FEE = 1500
VALET_HEAVY_SURCHARGE = 1000
SUBSCRIPTION_FREE_HOURS = 8

HEAVY_VEHICLES = frozenset({VehicleType.TRUCK, VehicleType.BUS})

HOURLY_RATES: dict[VehicleType, int] = {
    VehicleType.CAR: 300,
    VehicleType.MOTO: 150,
    VehicleType.TRUCK: 600,
    VehicleType.EV: 240,
    VehicleType.BUS: 900,
}

DAILY_CAPS: dict[VehicleType, int] = {
    VehicleType.CAR: 2500,
    VehicleType.MOTO: 1200,
    VehicleType.TRUCK: 5000,
    VehicleType.EV: 2000,
    VehicleType.BUS: 7000,
}

DISCOUNT_RATES: dict[DiscountType, float] = {
    DiscountType.NONE: 0.0,
    DiscountType.STUDENT: 0.1,
    DiscountType.DISABLED: 1.0,
    DiscountType.SENIOR: 0.2,
}
