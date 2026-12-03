// Retro pixel palette — matches the sprites in scripts/pixel/build_sprites.py.
// Night-stadium navy surfaces, chunky dark ink borders, one bright blue accent.

export const colors = {
  // Backgrounds (low → high elevation)
  bg: {
    base:     '#0E1A33',  // app background
    elevated: '#172B50',  // card surface
    surface:  '#21396A',  // pressed states / inner cards
    overlay:  'rgba(6,10,22,0.72)',
  },

  // Text
  text: {
    primary:   '#F6F6F0',
    secondary: '#A9BBDC',
    muted:     '#6C80A8',
    inverse:   '#0E1A33',
  },

  accent: {
    primary: '#2460D6',
    pressed: '#163A94',
  },
  success: '#5CD65C',
  danger:  '#FF5A52',
  warn:    '#FCC424',

  // Team identity tags (offense / defense)
  identity: {
    pass:   '#60A0FF',
    run:    '#F08A3C',
    bal:    '#A9BBDC',
    agg:    '#FF5A52',
    prv:    '#48C870',
    man:    '#2CC8B4',
    zone:   '#3C82F6',
  },

  divider: 'rgba(160,190,255,0.12)',
  border:  'rgba(160,190,255,0.22)',

  // Pixel frame tones: every panel gets a dark ink outline and a lit top edge.
  pixel: {
    ink:       '#060A16',
    highlight: '#3C64B4',
    shadow:    '#0A1226',
  },
};
