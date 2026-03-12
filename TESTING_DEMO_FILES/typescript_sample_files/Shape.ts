import { Drawable } from './interfaces';

export class Shape implements Drawable {
    constructor(public id: string) { }

    draw() {
        console.log("Drawing shape");
    }
}
