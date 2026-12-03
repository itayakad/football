import { TextStyle } from 'react-native';
import { colors } from './colors';

// Type scale — large, confident headings. Body is 15 for mobile readability.
// Labels are uppercase tracking — used sparingly for category tags.
// Every text style uses the bundled pixel font. Press Start 2P is very wide and
// has a single weight, so sizes are small and no style sets fontWeight.
const PIXEL = 'PressStart2P';

export const typography = {
  display: {
    fontFamily: PIXEL,
    fontSize:   20,
    lineHeight: 28,
    color:      colors.text.primary,
  } as TextStyle,

  title: {
    fontFamily: PIXEL,
    fontSize:   15,
    lineHeight: 22,
    color:      colors.text.primary,
  } as TextStyle,

  heading: {
    fontFamily: PIXEL,
    fontSize:   11,
    lineHeight: 17,
    color:      colors.text.primary,
  } as TextStyle,

  body: {
    fontFamily: PIXEL,
    fontSize:   9,
    lineHeight: 15,
    color:      colors.text.primary,
  } as TextStyle,

  caption: {
    fontFamily: PIXEL,
    fontSize:   8,
    lineHeight: 13,
    color:      colors.text.secondary,
  } as TextStyle,

  label: {
    fontFamily: PIXEL,
    fontSize:   7,
    lineHeight: 11,
    color:      colors.text.muted,
    letterSpacing: 0.5,
    textTransform: 'uppercase',
  } as TextStyle,

  // Score display — chunky, dominant numbers
  score: {
    fontFamily: PIXEL,
    fontSize:   32,
    lineHeight: 40,
    color:      colors.text.primary,
  } as TextStyle,
};

// Shared game typography. Keep this in the theme so every future pixel screen
// uses the same bundled font and spacing rules.
export const pixelTypography = {
  display: {
    fontFamily: 'PressStart2P',
    fontSize: 24,
    color: '#F5F5F7',
    letterSpacing: 0,
  } as TextStyle,
  heading: {
    fontFamily: 'PressStart2P',
    fontSize: 13,
    color: '#F5F5F7',
    letterSpacing: 0,
  } as TextStyle,
  body: {
    fontFamily: 'PressStart2P',
    fontSize: 10,
    color: '#F5F5F7',
    letterSpacing: 0,
  } as TextStyle,
  caption: {
    fontFamily: 'PressStart2P',
    fontSize: 8,
    color: '#9BA7BC',
    letterSpacing: 0,
  } as TextStyle,
};
