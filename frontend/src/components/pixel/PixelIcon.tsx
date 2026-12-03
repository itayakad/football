import React from 'react';
import { Image, ImageStyle, StyleProp } from 'react-native';

import { uiGlyphAliases, uiGlyphs } from './uiGlyphs';

type Glyph = keyof typeof uiGlyphs;
type Alias = keyof typeof uiGlyphAliases;
/** Accepts the PixelIcon-style names the screens already use, including `-outline` variants. */
export type PixelIconName = Glyph | Alias | `${Glyph | Alias}-outline`;

interface Props {
  name: PixelIconName;
  size?: number;
  color?: string;
  style?: StyleProp<ImageStyle>;
}

function resolve(name: PixelIconName): Glyph {
  if (name in uiGlyphs) return name as Glyph;
  const base = name.replace(/-outline$/, '');
  if (base in uiGlyphAliases) return uiGlyphAliases[base as Alias];
  return base as Glyph;
}

/** Tinted pixel-art glyph; drop-in replacement for PixelIcon. */
export const PixelIcon: React.FC<Props> = ({ name, size = 16, color = '#FFFFFF', style }) => (
  <Image
    source={uiGlyphs[resolve(name)]}
    resizeMode="contain"
    style={[{ width: size, height: size, tintColor: color }, style]}
  />
);
