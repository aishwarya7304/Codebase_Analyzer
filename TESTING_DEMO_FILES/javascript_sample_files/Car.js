import { Vehicle } from './Vehicle.js';

export class Car extends Vehicle {
    constructor(model) {
        super("Car");
        this.model = model;
    }

    honk() {
        console.log("Beep!");
    }
}
