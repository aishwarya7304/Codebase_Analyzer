import { Shape } from './Shape';
import { Config } from './interfaces';

export class Circle extends Shape {
    constructor(id: string, public radius: number, public config: Config) {
        super(id);
    }

    draw() {
        console.log(`Drawing circle ${this.radius} with color ${this.config.color}`);
    }
}
