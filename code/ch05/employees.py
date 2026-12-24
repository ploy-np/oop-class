# Inheritance: a Manager is an Employee whose pay is computed differently.
class Employee:
    def __init__(self, name: str, rate_per_hour: float):
        self.name = name
        self.rate_per_hour = rate_per_hour

    def pay_per_year(self) -> float:
        return 52 * 40 * self.rate_per_hour            # 52 weeks of 40 hours

    def describe(self) -> str:
        return f"{self.name:<6}{type(self).__name__:<9}{self.pay_per_year():>8,.0f}"


class Manager(Employee):
    def __init__(self, name: str, salary: float, reports: list[Employee]):
        super().__init__(name, rate_per_hour=0)        # let Employee set up its part
        self.salary = salary
        self.reports = reports

    def pay_per_year(self) -> float:                   # override: replace
        return self.salary + 1_000 * len(self.reports)

    def describe(self) -> str:                         # extend: reuse, then add
        return super().describe() + f"  manages {len(self.reports)}"


joe, chris = Employee("Joe", 16), Employee("Chris", 14)
staff = [joe, chris, Manager("Sue", 55_000, [joe, chris])]
for person in staff:
    print(person.describe())
