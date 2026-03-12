import { Car } from './Car.js';
import { formatName, MAX_SPEED } from './helpers.js';

function main() {
    const myCar = new Car(formatName("tesla"));
    myCar.move(); // Inherited call
    myCar.honk(); // Own call
    console.log(MAX_SPEED);
}

main();
