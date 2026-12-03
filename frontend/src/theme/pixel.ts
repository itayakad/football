import { ViewStyle } from 'react-native';
import { colors } from './colors';

/** Bevelled pixel panel: dark ink outline, lit top/left edge, hard drop shadow. */
export const pixelFrame: ViewStyle = {
  borderWidth: 2,
  borderColor: colors.pixel.ink,
  borderTopColor: colors.pixel.highlight,
  borderLeftColor: colors.pixel.highlight,
  shadowColor: colors.pixel.ink,
  shadowOpacity: 1,
  shadowRadius: 0,
  shadowOffset: { width: 3, height: 3 },
  elevation: 3,
};

/** Flat pixel outline for small chips and inset elements. */
export const pixelOutline: ViewStyle = {
  borderWidth: 2,
  borderColor: colors.pixel.ink,
};
