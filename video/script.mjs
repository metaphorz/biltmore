// script.mjs : what the narrator of the night film says. Built on film/script.mjs (its facts and their sources: docs/FILM.md); Christmas facts: video/README.md. title: caption, gap: pause after the line, sub: subtitle where it differs from what is spoken
import { lines as day } from '../film/script.mjs'
const N = {
  open: { say: 'On Christmas Eve, eighteen ninety-five, in the mountains of western North Carolina, George Vanderbilt opened the doors of Biltmore House to family and friends for the first time. It was, and still is, the largest private home in America.', sub: 'On Christmas Eve, 1895, in the mountains of western North Carolina, George Vanderbilt opened the doors of Biltmore House to family and friends for the first time. It was, and still is, the largest private home in America.', gap: 1.2 },
  copy: { say: 'What you see is a digital model of that house, an unofficial one, made entirely in code. It is a winter night, the lamps are lit, and the door is open.', gap: 1.0 },
  hall: { title: 'Entrance Hall', say: 'The architect, Richard Morris Hunt, gave it the steep roofs and the stone lacework of a French château. The Entrance Hall is limestone, under a ceiling of dark oak beams, with arches opening in every direction, and a fir tree for the season.' },
  garden: { title: 'Winter Garden', say: 'A few steps down is the Winter Garden: a glass roof on arches of oak, with the night sky above it, palms all around, and at the center a fountain by the sculptor Karl Bitter, of a boy stealing geese.' },
  vault: day.vault, billiard: day.billiard, smoking: day.smoking,
  banquet: { title: 'Banquet Hall', say: 'Then the ceiling lifts away. The Banquet Hall is seventy-two feet long, and its vault is seventy feet above the floor. And here is the tree. For the first Christmas, George Vanderbilt asked for one thirty-five feet tall, and a fir of that height is still raised here every year.', gap: .9 },
  gifts: { say: 'That first tree was heavy with presents, and the children of the people who worked on the estate gathered around it to receive them.', gap: .9 },
  table: { say: 'The oak table could be drawn out to seat sixty-four. The Flemish tapestries were woven nearly five hundred years ago.', gap: .7 },
  organ: { say: 'At one end, three fireplaces burn side by side, beneath a carved procession coming home from the hunt. Under the high windows runs a prayer in Latin: Give peace, O Lord, in our time. And at the far end, behind the tree, above a carved contest of minstrels, sits the organ.' },
  breakfast: day.breakfast, salon: day.salon, music: day.music, gallery: day.gallery, library: day.library, secret: day.secret, landing: day.landing, living2: { ...day.living2, gap: 2.4 },
  mrv: { title: 'Mr. Vanderbilt\'s Bedroom', say: 'George Vanderbilt\'s bedroom looks west. By day, one sees Mount Pisgah from here. It is a room of crimson and gold, with heavy carved walnut and rows of prints.' },
  oak: day.oak, mrsv: day.mrsv, guests: day.guests, claude: day.claude, tyrol: day.tyrol, louis: day.louis, stair: day.stair, living3: day.living3, model: day.model,
  observ: { title: 'Observatory', say: 'And at the very top, above the front door, is the Observatory, with a telescope, and tonight, a view of the lights along the lawn.' },
  roof: { say: 'From up here, the house is a small mountain range of its own, in slate and copper. Sixty-five fireplaces need a lot of chimneys.' },
  loggia: { title: 'The West Front', say: 'Behind the house the ground falls away, and beyond it there is only the dark forest. The row of open arches is the loggia, a long porch facing the mountains.' },
  hallow: day.hallow, bowling: day.bowling, pool: day.pool, gym: day.gym, kmain: day.kmain, krot: day.krot, kpas: day.kpas, klau: day.klau,
  close: { say: 'Cornelia and her husband opened the house to visitors in nineteen thirty, and it still belongs to the family. Every winter, the tree goes up again. This copy, room by room, is made of code. Its doors are always open.', sub: 'Cornelia and her husband opened the house to visitors in 1930, and it still belongs to the family. Every winter, the tree goes up again. This copy, room by room, is made of code. Its doors are always open.', gap: 1.9 },
  merry: { say: 'Merry Christmas.', gap: 5 } // a line of its own, after a pause
}
export const lines = N
