# 1. Parent class Ride
class Ride:
    base = 0
    per_km = 0
    total_rides = 0

    def __init__(self, rider, km):
        self.rider = rider
        self.km = km
        # self-e na bariye shorasori class-e barano hocche
        Ride.total_rides += 1

    def fare(self):
        return self.base + self.per_km * self.km


# 2. Child classes: Bike, CNG, Car
class Bike(Ride):
    base = 20
    per_km = 12


class CNG(Ride):
    base = 30
    per_km = 18


# 3. Car class (AC option-soho)
class Car(Ride):
    base = 60
    per_km = 30

    def __init__(self, rider, km, ac=False):
        super().__init__(rider, km)
        self.ac = ac

    def fare(self):
        total = super().fare()
        if self.ac:
            total += 50
        return total


# 4. Driver class (private balance ebong @property)
class Driver:
    def __init__(self, name="Driver"):
        self.name = name
        self.__balance = 0

    @property
    def balance(self):
        return self.__balance

    def complete(self, ride):
        fare = ride.fare()
        driver_share = fare * 80 / 100
        self.__balance += driver_share
        return driver_share

    def withdraw(self, amount):
        if amount <= 0:
            print("Takar poriman 0-er beshi hote hobe")
        elif amount > self.__balance:
            print("Balance jotheshto nei")
        else:
            self.__balance -= amount
            print(f"Tk {amount:.2f} tola hoyeche. Baki balance: Tk {self.__balance:.2f}")


# --- 5. Polymorphism o program porikkha ---
rides = [
    Bike("Rafi", 5),
    CNG("Niloy", 4),
    Car("Sakib", 6),
    Car("Tania", 6, ac=True),
]

driver = Driver("Karim")

print("=== Ride-er talika o bhara (Polymorphism) ===")
for ride in rides:
    print(f"{ride.rider} ({type(ride).__name__}, {ride.km} km) -> Bhara: Tk {ride.fare():.2f}")
    earned = driver.complete(ride)
    print(f"  Driver-er ay (80%): Tk {earned:.2f}")

print(f"\nMot toiri hoya ride: {Ride.total_rides}")
print(f"Driver-er mot balance ({driver.name}): Tk {driver.balance:.2f}")

print("\n=== Taka tolar porikkha ===")
driver.withdraw(0)
driver.withdraw(-50)
driver.withdraw(1000)
driver.withdraw(200)

print("\n=== Baire theke balance bodlanor cheshta ===")
try:
    driver.balance = 5000
except AttributeError as e:
    print(f"Error (AttributeError): {e}")

print(f"Nirapod balance: Tk {driver.balance:.2f}")
