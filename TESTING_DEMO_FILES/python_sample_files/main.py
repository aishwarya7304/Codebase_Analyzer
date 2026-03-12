from models import Animal, LivingThing
import utils
from nested.logic import deep_process

# 1. INHERITANCE: Dog -> Animal
class Dog(Animal):
    def speak(self):
        print("Woof")

# 2. MULTIPLE INHERITANCE: Cyborg -> Animal, LivingThing
class Cyborg(Animal, LivingThing):
    pass

def main():
    # 3. CALLS (Local)
    d = Dog("Buddy")
    d.speak()

    # 4. CALLS (Imported Module)
    # utils -> calculate_age
    age = utils.calculate_age(2020)
    
    # utils -> log_message
    utils.log_message(f"Dog age is {age}")

    # 5. CALLS (Nested Import)
    deep_process()

if __name__ == "__main__":
    main()
